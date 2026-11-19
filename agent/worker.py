"""Loop do agente: decisões do operador primeiro, depois um job da fila por vez."""

from __future__ import annotations

import asyncio
import logging

import httpx
from redis.exceptions import ConnectionError as RedisConnectionError

from langgraph.types import Command

from backend.badoo_api.inbox.lab import SCOPES
from backend.badoo_api.inbox.model_config import ModelConfigError

from .api import ApiError, setup_problems
from .prompts import PromptsMissing, defaults
from .graph import MAX_AVOID, Deps, generation_info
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
            defaults()
        except PromptsMissing as error:
            log.error("ATENÇÃO: %s", error)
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
            except (PromptsMissing, ModelConfigError) as error:
                # Sem os prompts não há rascunho: espera o arquivo voltar.
                log.error("configuração indisponível: %s", error)
                busy = False
                await asyncio.sleep(30)
            if not busy:
                await asyncio.sleep(self.deps.settings.idle_seconds)

    async def refresh(self) -> None:
        """Aplica a configuração do frontend: modo, modelo e prompts editados."""
        # Antes de pegar job: sem o arquivo de prompts, o job ficaria na fila.
        defaults()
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

    async def beat(self) -> None:
        if self.deps.activity is None:
            return
        draft = self.deps.llm_for("draft")
        await self.deps.activity.heartbeat(
            provider=getattr(draft, "provider", None)
            or self.deps.runtime.get("provider"),
            model=getattr(draft, "model", None),
            review_mode=self.deps.runtime.get("review_mode"),
        )

    async def begin(self, kind: str, person_id: str, name: str | None, **extra):
        if self.deps.activity is not None:
            await self.deps.activity.begin(kind, person_id, name, **extra)

    async def finish(self, outcome: str, detail: str | None = None) -> None:
        if self.deps.activity is not None:
            await self.deps.activity.finish(outcome, detail)

    async def draft_outcome(
        self, person_id: str, draft_id: str
    ) -> tuple[str, str | None]:
        """Resultado da tarefa pelo rascunho (pendente, ⚠, enviado...)."""
        draft = await self.deps.drafts.get(person_id) or {}
        if draft.get("draft_id") != draft_id:
            return "done", None
        status = draft.get("status")
        if status == "pending":
            flag = draft.get("flag")
            outcome = {"attention": "attention", "skip": "skip"}.get(flag, "draft")
            return outcome, draft.get("reason") or draft.get("mode")
        return status or "done", draft.get("detail")

    async def step(self) -> bool:
        await self.refresh()
        await self.beat()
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
        await self.begin(
            "job",
            person_id,
            job.get("name"),
            messages=len(job["messages"]),
            attempt=job.get("attempts"),
        )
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
        except Exception as error:
            log.exception("job %s falhou (tentativa %d)", claim_id, job["attempts"])
            retry = job["attempts"] < MAX_ATTEMPTS
            await self.finish(
                "failed",
                f"{type(error).__name__}"
                + (" · volta à fila" if retry else " · descartado"),
            )
            if not retry:
                await self.deps.api.ack(person_id, claim_id)
            else:
                await self.deps.api.release(person_id, claim_id, 60 * job["attempts"])
            return
        # Rascunho publicado e grafo pausado no review: o job sai da fila.
        await self.finish(*await self.draft_outcome(person_id, claim_id))
        await self.deps.api.ack(person_id, claim_id)

    async def regenerate(self, request: dict) -> None:
        """Regeração pedida no frontend, com o modelo atual, sobre as mensagens do
        último rascunho da pessoa (ou nenhuma: abre a conversa).

        ``scope`` (lab.SCOPES) diz o que refazer antes: só a resposta, a leitura
        da conversa, o juiz, a estratégia, a análise ou tudo. ``target``:
        ``preview`` só registra a versão; ``draft`` publica um novo rascunho
        pendente, que sempre espera aprovação (nunca vai no automático).
        """
        person_id, request_id = request["person_id"], request["request_id"]
        lab = self.deps.lab
        scope = request.get("scope") or ("all" if request.get("fresh") else None)
        target = request.get("target") or "preview"
        plan = SCOPES.get(scope or "", {})
        draft = await self.deps.drafts.get(person_id) or {}
        claim_id = f"regen-{request_id}"
        as_draft = target == "draft"
        await self.begin(
            "job" if as_draft else "preview",
            person_id,
            draft.get("name"),
            fresh=scope == "all",
            scope=scope,
            target=target,
        )
        outcome, detail = ("draft" if as_draft else "preview"), None
        try:
            if plan.get("forget") or plan.get("forget_conversation"):
                removed = await lab.forget(
                    person_id,
                    plan.get("forget", ()),
                    conversation=bool(plan.get("forget_conversation")),
                )
                log.info("regeração %s: %d chave(s) apagada(s)", request_id, removed)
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
            log.info(
                "regeração %s: %s, %s, %s (%d mensagem(ns))",
                request_id,
                person_id[:12],
                scope or "padrão",
                target,
                len(messages),
            )
            thread_id = f"{person_id}:{claim_id}" if as_draft else claim_id
            state = {
                "person_id": person_id,
                "name": draft.get("name"),
                "job": {
                    "person_id": person_id,
                    "claim_id": claim_id,
                    "messages": messages,
                },
                "draft_id": claim_id,
                "thread_id": thread_id,
                "created_at": self.deps.now_ms(),
                "request_id": request_id,
                "scope": scope,
                "target": target,
                "reuse_reading": bool(plan.get("reuse_reading")),
                "fresh_reading": bool(plan.get("fresh_reading")),
                "manual": True,
            }
            if as_draft and draft.get("status") == "pending":
                # Outra resposta para as mesmas mensagens: o redator vê o que
                # já foi sugerido e trocado, para não devolver uma paráfrase.
                seen = [*(draft.get("previous_texts") or []), draft.get("text")]
                state["avoid"] = [t for t in dict.fromkeys(seen) if t][-MAX_AVOID:]
            if as_draft:
                await self.graph.ainvoke(
                    state, {"configurable": {"thread_id": thread_id}}
                )
                outcome, detail = await self.draft_outcome(person_id, claim_id)
            else:
                await self.preview_graph.ainvoke(state)
        except Exception as error:  # noqa: BLE001 - registra a falha como versão
            log.exception("regeração %s falhou", request_id)
            outcome, detail = "failed", type(error).__name__
            await lab.add_version(
                person_id,
                {
                    "kind": "draft" if as_draft else "preview",
                    **generation_info(self.deps),
                    "text": None,
                    "error": getattr(error, "message", None) or type(error).__name__,
                    "created_at": self.deps.now_ms(),
                    "request_id": request_id,
                    "scope": scope,
                    "target": target,
                },
            )
        finally:
            await lab.finish(request_id)
            await self.finish(outcome, detail)

    async def resume(self, decision: dict) -> None:
        config = {"configurable": {"thread_id": decision["thread_id"]}}
        state = await self.graph.aget_state(config)
        if state.next != ("review",):
            log.warning("decisão sem execução pausada: %s", decision["draft_id"])
            return
        person_id = decision["person_id"]
        await self.begin(
            "decision",
            person_id,
            (state.values or {}).get("name"),
            action=decision["action"],
        )
        try:
            await self.graph.ainvoke(
                Command(
                    resume={
                        "action": decision["action"],
                        "text": decision.get("text"),
                        # Do rascunho decidido (pode ter vindo do laboratório).
                        **{
                            key: decision[key]
                            for key in ("photos", "answers_version")
                            if key in decision
                        },
                    }
                ),
                config,
            )
        except Exception as error:
            await self.finish("failed", type(error).__name__)
            raise
        await self.finish(*await self.draft_outcome(person_id, decision["draft_id"]))
