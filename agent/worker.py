"""Loop do agente: decisões do operador primeiro, depois um job da fila por vez."""

from __future__ import annotations

import asyncio
import logging

import httpx
from redis.exceptions import ConnectionError as RedisConnectionError

from langgraph.types import Command

from .api import ApiError, setup_problems
from .graph import Deps, generation_info
from .stages import STAGES, choice, view

log = logging.getLogger("agent.worker")
MAX_ATTEMPTS = 3


class Worker:
    def __init__(self, deps: Deps, graph, preview_graph=None):
        self.deps = deps
        self.graph = graph
        # Grafo sem publicação/revisão/envio, para as prévias do laboratório.
        self.preview_graph = preview_graph

    async def run_forever(self) -> None:
        log.info("agente pronto (modelo %s)", self.deps.settings.model)
        try:
            for problem in setup_problems(await self.deps.api.inbox_status()):
                log.warning("ATENÇÃO: %s", problem)
        except (ApiError, httpx.HTTPError) as error:
            log.warning("backend indisponível: %s", type(error).__name__)
        while True:
            try:
                busy = await self.step()
            except (ApiError, httpx.HTTPError, RedisConnectionError, OSError) as error:
                # Backend/Redis fora do ar ou pausado: espera e tenta de novo.
                log.warning("aguardando backend: %s", type(error).__name__)
                busy = False
                await asyncio.sleep(30)
            if not busy:
                await asyncio.sleep(self.deps.settings.idle_seconds)

    async def refresh(self) -> None:
        """Aplica a configuração do frontend: modo, modelo e prompts editados."""
        store = self.deps.agent_store
        if store is None:
            return
        runtime = await store.settings()
        self.deps.runtime = runtime
        self.deps.profiler.overrides = await store.prompt_overrides()
        settings = self.deps.settings
        provider = runtime.get("provider") or "ollama"
        llm = self.deps.llms.get(provider) or self.deps.llm
        self.deps.llm = llm
        self.deps.profiler.llm = llm
        if provider == "chatgpt_browser":
            # None = modelo padrão do plano (o Codex escolhe).
            llm.model = runtime.get("chatgpt_model")
            llm.vision_model = runtime.get("chatgpt_vision_model") or llm.model
            llm.effort = runtime.get("chatgpt_effort")
        else:
            llm.model = runtime["model"] or settings.model
            llm.vision_model = (
                runtime["vision_model"] or runtime["model"] or settings.vision_model
            )
        # Um modelo por etapa (análise, estratégia, rascunho, fotos).
        stage_llms = {}
        for stage in STAGES:
            selected = choice(runtime, settings, stage)
            base = self.deps.llms.get(selected["provider"]) or llm
            stage_llms[stage] = view(base, selected)
        self.deps.stages = stage_llms
        self.deps.profiler.stages = stage_llms

    async def step(self) -> bool:
        await self.refresh()
        decision = await self.deps.drafts.next_decision()
        if decision:
            await self.resume(decision)
            return True
        if self.deps.lab is not None and self.preview_graph is not None:
            request = await self.deps.lab.next_request()
            if request:
                await self.regenerate(request)
                return True
        job = await self.deps.api.claim()
        if job:
            await self.process(job)
            return True
        return False

    async def process(self, job: dict) -> None:
        person_id, claim_id = job["person_id"], job["claim_id"]
        thread_id = f"{person_id}:{claim_id}"
        config = {"configurable": {"thread_id": thread_id}}
        log.info("job %s: %d mensagem(ns)", claim_id, len(job["messages"]))
        try:
            await self.graph.ainvoke(
                {
                    "person_id": person_id,
                    "name": job.get("name"),
                    "job": job,
                    "draft_id": claim_id,
                    "thread_id": thread_id,
                    "created_at": self.deps.now_ms(),
                },
                config,
            )
        except Exception:
            log.exception("job %s falhou (tentativa %d)", claim_id, job["attempts"])
            if job["attempts"] >= MAX_ATTEMPTS:
                await self.deps.api.ack(person_id, claim_id)
            else:
                await self.deps.api.release(person_id, claim_id, 60 * job["attempts"])
            return
        # Rascunho publicado e grafo pausado no review: o job sai da fila.
        await self.deps.api.ack(person_id, claim_id)

    async def regenerate(self, request: dict) -> None:
        """Prévia com o modelo atual: as mensagens do último rascunho da pessoa
        (ou nenhuma, puxando assunto). Não publica, não revisa, não envia."""
        person_id, request_id = request["person_id"], request["request_id"]
        lab = self.deps.lab
        try:
            if request.get("fresh"):
                removed = await lab.forget_cache(person_id)
                log.info(
                    "prévia %s: cache da pessoa apagado (%d chaves)",
                    request_id,
                    removed,
                )
            draft = await self.deps.drafts.get(person_id) or {}
            messages = [
                {
                    "id": m["id"],
                    "text": m.get("text"),
                    "created_at": None,
                    "kind": 1,
                    "image_url": m.get("image_url"),
                }
                for m in draft.get("incoming") or []
            ]
            claim_id = f"regen-{request_id}"
            log.info(
                "prévia %s: %s (%d mensagem(ns))",
                request_id,
                person_id[:12],
                len(messages),
            )
            await self.preview_graph.ainvoke(
                {
                    "person_id": person_id,
                    "name": draft.get("name"),
                    "job": {
                        "person_id": person_id,
                        "claim_id": claim_id,
                        "messages": messages,
                    },
                    "draft_id": claim_id,
                    "thread_id": claim_id,
                    "created_at": self.deps.now_ms(),
                    "request_id": request_id,
                }
            )
        except Exception as error:  # noqa: BLE001 - registra a falha como versão
            log.exception("prévia %s falhou", request_id)
            await lab.add_version(
                person_id,
                {
                    "kind": "preview",
                    **generation_info(self.deps),
                    "text": None,
                    "error": getattr(error, "message", None) or type(error).__name__,
                    "created_at": self.deps.now_ms(),
                    "request_id": request_id,
                },
            )
        finally:
            await lab.finish(request_id)

    async def resume(self, decision: dict) -> None:
        config = {"configurable": {"thread_id": decision["thread_id"]}}
        state = await self.graph.aget_state(config)
        if state.next != ("review",):
            log.warning("decisão sem execução pausada: %s", decision["draft_id"])
            return
        await self.graph.ainvoke(
            Command(
                resume={"action": decision["action"], "text": decision.get("text")}
            ),
            config,
        )
