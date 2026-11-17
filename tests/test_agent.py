"""Agente: grafo completo com LLM e API falsos, Redis temporário."""

import asyncio
import json
import time
from dataclasses import replace

import httpx
import pytest
from fastapi.testclient import TestClient
from langgraph.checkpoint.memory import InMemorySaver
from redis import asyncio as aioredis

from agent import prompts
from agent.api import ApiError
from agent.config import AgentSettings
from zoneinfo import ZoneInfo

from agent.chatgpt import transcript
from agent.graph import Deps, build_graph, conversation, current_turn, parse_draft
from agent.persona import Profiler
from agent.worker import Worker
from backend.badoo_api.config import Settings
from backend.badoo_api.inbox.agent_store import AgentStore
from backend.badoo_api.inbox.drafts import DraftStore
from backend.badoo_api.main import create_app
from tests.backend_fixtures import TEST_SESSION, TEST_TOKEN, FakeBadoo

ME = {
    "id": "me",
    "name": "João",
    "age": 30,
    "city": "Niterói",
    "about": "Engenheiro, gosto de trilha e café.",
    "interests": ["Trilhas", "Café"],
    "details": [{"name": "Signo", "value": "Leão"}],
    "photos": [{"id": "me-1", "url": "https://x.badoocdn.com/me-1.jpg"}],
}
ANA = {
    "id": "ana",
    "name": "Ana",
    "age": 27,
    "city": "Rio de Janeiro",
    "distance": "~12 km",
    "about": "Fotografia e praia.",
    "interests": ["Fotografia", "Trilhas"],
    "details": [{"name": "Signo", "value": "Peixes"}],
    "photos": [
        {"id": "ana-1", "url": "https://x.badoocdn.com/ana-1.jpg"},
        {"id": "ana-2", "url": "https://x.badoocdn.com/ana-2.jpg"},
    ],
}


def history(*extra):
    return [
        {
            "id": "1",
            "text": "Oi! Vi que você curte trilha",
            "own": False,
            "created_at": 1,
        },
        {"id": "2", "text": "Curto sim, e você?", "own": True, "created_at": 2},
        *extra,
    ]


class FakeApi:
    def __init__(self):
        self.history = {
            "ana": history(
                {
                    "id": "3",
                    "text": "Olha onde eu tava",
                    "own": False,
                    "created_at": 3,
                    "image_url": "https://x.badoocdn.com/chat-3.jpg",
                },
            )
        }
        self.sent = []
        self.acks = []
        self.releases = []
        self.jobs = []
        self.calls = []
        self.fail_profile = False

    async def me(self):
        self.calls.append("me")
        return ME

    async def profile(self, person_id):
        self.calls.append("profile")
        if self.fail_profile:
            raise RuntimeError("backend caiu")
        return ANA

    async def messages(self, person_id, limit):
        return self.history[person_id]

    async def send(self, person_id, text):
        self.sent.append((person_id, text))
        self.history[person_id].append(
            {"id": "9", "text": text, "own": True, "created_at": int(time.time())}
        )
        return {}

    async def claim(self):
        return self.jobs.pop(0) if self.jobs else None

    async def ack(self, person_id, claim_id):
        self.acks.append(claim_id)

    async def release(self, person_id, claim_id, retry_in):
        self.releases.append((claim_id, retry_in))


class FakeLlm:
    def __init__(self, reply="Que lugar lindo! Foi numa trilha?"):
        self.reply = reply
        self.structured_calls = []
        self.chats = []
        self.fetched = []
        # Mutável e criado aqui: as etapas usam cópias rasas do provedor.
        self.tool_results = {}
        # (etapa da chamada, modelo usado): compartilhado entre as cópias.
        self.used = []

    async def fetch_image(self, url):
        self.fetched.append(url)
        return b"jpeg:" + url.encode()

    async def structured(self, system, prompt, schema, images=None, think=False, **_):
        self.structured_calls.append((system, len(images or []), think))
        self.used.append((system, self.vision_model if images else self.model))
        if schema is prompts.IMAGE_SCHEMA:
            return {"descricao": "Mirante com vista para o mar, fim de tarde."}
        if schema is prompts.OWNER_SCHEMA:
            return {
                "resumo": "Engenheiro de Niterói",
                "fatos": ["30 anos"],
                "interesses": ["Trilhas", "Café"],
                "fotos": [],
                "estilo": "direto",
            }
        if schema is prompts.PERSON_SCHEMA:
            return {
                "resumo": "Fotógrafa carioca",
                "interesses": ["Fotografia"],
                "estilo_de_vida": ["praia"],
                "fotos": ["praia"],
                "signo": "Peixes",
                "intencao": None,
                "tom": "leve",
                "ganchos": ["fotos de trilha"],
                "evitar": [],
                "padroes_das_fotos": [
                    {
                        "padrao": "3 fotos em blocos de carnaval",
                        "leitura": "festeira, curte sair e beber",
                        "confianca": "alta",
                    },
                    {
                        "padrao": "1 foto com gato",
                        "leitura": "ama gatos",
                        "confianca": "baixa",
                    },
                ],
                "tracos": [
                    {
                        "traco": "criativa",
                        "evidencia": "bio cita fotografia",
                        "confianca": "alta",
                    },
                    {"traco": "tímida", "evidencia": "palpite", "confianca": "baixa"},
                ],
                "valores": ["liberdade"],
                "humor": "leve",
                "como_se_apresenta": "artística",
                "o_que_engaja": ["perguntas sobre fotos"],
                "o_que_afasta": ["papo genérico"],
            }
        return {
            "resumo": "Leve, curioso sobre fotografia",
            "voz": "curta",
            "pontos_em_comum": ["Trilhas"],
            "assuntos": ["fotografia"],
            "abordagem": "perguntar das fotos",
            "limites": ["não fingir gostar de praia"],
        }

    async def chat(self, messages, tools, handlers, **_):
        self.chats.append(messages)
        self.used.append(("chat", self.model))
        # Simula o modelo consultando ferramentas antes de responder.
        self.tool_results.update({
            "hora_atual": await handlers["hora_atual"](),
            "localizacao": await handlers["localizacao"](),
            "foto": await handlers["ver_foto_da_pessoa"](numero=2),
            "foto_fora": await handlers["ver_foto_da_pessoa"](numero=9),
        })
        return self.reply


def job(claim_id="c1", attempts=1):
    return {
        "person_id": "ana",
        "name": "Ana",
        "claim_id": claim_id,
        "attempts": attempts,
        "messages": [
            {
                "id": "3",
                "text": "Olha onde eu tava",
                "image_url": "https://x.badoocdn.com/chat-3.jpg",
            }
        ],
    }


@pytest.fixture
def env(redis_url):
    async def make(reply=None):
        sleeps = []

        async def fake_sleep(seconds):
            sleeps.append(seconds)

        redis = aioredis.from_url(redis_url, decode_responses=True)
        prefix = f"test-agent:{time.time_ns()}:"
        settings = replace(AgentSettings(access_token="x"), max_photos=4)
        api, llm = FakeApi(), FakeLlm(*(reply,) if reply else ())
        drafts = DraftStore(redis, prefix=prefix)
        deps = Deps(
            api=api,
            llm=llm,
            profiler=Profiler(llm, redis, settings, prefix=prefix),
            drafts=drafts,
            redis=redis,
            settings=settings,
            now_ms=lambda: int(time.time() * 1000),
            agent_store=AgentStore(redis, prefix=prefix),
            sleep=fake_sleep,
        )
        worker = Worker(deps, build_graph(deps, InMemorySaver()))
        worker.sleeps = sleeps
        return worker, api, llm, drafts, redis

    return make


def test_full_flow_persona_images_tools_approval_and_send(env):
    async def scenario():
        worker, api, llm, drafts, redis = await env()
        api.jobs.append(job())
        assert await worker.step()
        assert api.acks == ["c1"] and api.sent == []

        [draft] = await drafts.pending()
        assert draft["text"] == "Que lugar lindo! Foi numa trilha?"
        assert draft["flag"] == "ok"
        assert draft["persona"] == "Leve, curioso sobre fotografia"
        assert draft["incoming"][0]["image_description"].startswith("Mirante")

        # Dono e match analisados com fotos; persona sem raciocínio (padrão).
        systems = [(s, n, t) for s, n, t in llm.structured_calls]
        assert (prompts.OWNER_SYSTEM, 1, False) in systems
        assert (prompts.PERSON_SYSTEM, 2, False) in systems
        assert (prompts.PERSONA_SYSTEM, 0, False) in systems

        # Prompt: persona e fatos no sistema, foto descrita na conversa.
        messages = llm.chats[0]
        assert "não fingir gostar de praia" in messages[0]["content"]
        # Leituras de estilo de vida e traços: só confiança média/alta entram.
        system = messages[0]["content"]
        assert (
            "festeira, curte sair e beber (alta): 3 fotos em blocos de carnaval"
            in system
        )
        assert "ama gatos" not in system
        assert "criativa (alta): bio cita fotografia" in system
        assert "tímida" not in system
        assert "perguntas sobre fotos" in system
        assert "João" in messages[0]["content"]
        assert messages[-1]["role"] == "user"
        assert "[foto enviada: Mirante" in messages[-1]["content"]
        assert [m["role"] for m in messages[1:]] == [
            "system",
            "user",
            "assistant",
            "user",
        ][1:]
        assert "Niterói" in llm.tool_results["localizacao"]
        assert "~12 km" in llm.tool_results["localizacao"]
        assert llm.tool_results["foto"].startswith("Mirante")
        assert "2 foto(s)" in llm.tool_results["foto_fora"]
        assert "https://x.badoocdn.com/ana-2.jpg" in llm.fetched

        assert await drafts.decide("ana", "c1", "approve", None, 1)
        assert await worker.step()
        assert api.sent == [("ana", "Que lugar lindo! Foi numa trilha?")]
        assert (await drafts.get("ana"))["status"] == "sent"
        assert not await worker.step()

        # Segundo job da mesma pessoa: análises e persona vêm do cache.
        calls = len(llm.structured_calls)
        api.jobs.append(job("c2"))
        await worker.step()
        assert len(llm.structured_calls) == calls
        assert api.calls.count("me") == 1
        await redis.aclose()

    asyncio.run(scenario())


def test_edit_reject_and_already_answered(env):
    async def scenario():
        worker, api, llm, drafts, redis = await env()
        api.jobs.append(job("c1"))
        await worker.step()
        assert await drafts.decide("ana", "c1", "edit", "Que vista! Onde é?", 1)
        assert not await drafts.decide("ana", "c1", "reject", None, 1)
        await worker.step()
        assert api.sent == [("ana", "Que vista! Onde é?")]

        api.jobs.append(job("c2"))
        await worker.step()
        assert await drafts.decide("ana", "c2", "reject", None, 1)
        await worker.step()
        assert len(api.sent) == 1
        assert (await drafts.get("ana"))["status"] == "rejected"

        api.jobs.append(job("c3"))
        await worker.step()
        assert await drafts.decide("ana", "c3", "approve", None, 1)
        # O dono respondeu pelo celular antes do envio.
        api.history["ana"].append(
            {
                "id": "10",
                "text": "já respondi",
                "own": True,
                "created_at": int(time.time()) + 5,
            }
        )
        await worker.step()
        assert len(api.sent) == 1
        draft = await drafts.get("ana")
        assert draft["status"] == "superseded"
        await redis.aclose()

    asyncio.run(scenario())


def test_newer_draft_replaces_pending_one(env):
    async def scenario():
        worker, api, llm, drafts, redis = await env()
        api.jobs += [job("c1"), job("c2")]
        await worker.step()
        await worker.step()
        [draft] = await drafts.pending()
        assert draft["draft_id"] == "c2"
        assert not await drafts.decide("ana", "c1", "approve", None, 1)
        await redis.aclose()

    asyncio.run(scenario())


def test_attention_flag_and_failures(env):
    async def scenario():
        worker, api, llm, drafts, redis = await env(
            reply="[ATENCAO: ela perguntou se é bot] Haha, por quê?"
        )
        api.jobs.append(job())
        await worker.step()
        [draft] = await drafts.pending()
        assert draft["flag"] == "attention"
        assert draft["reason"] == "ela perguntou se é bot"
        assert draft["text"] == "Haha, por quê?"

        api.fail_profile = True
        api.jobs += [job("c2", attempts=1), job("c3", attempts=3)]
        await worker.step()
        assert api.releases == [("c2", 60)]
        await worker.step()
        assert "c3" in api.acks
        await redis.aclose()

    asyncio.run(scenario())


def test_parse_draft_and_conversation_merging():
    assert parse_draft("[SEM_RESPOSTA: despedida] tchau") == ("", "skip", "despedida")
    assert parse_draft('[ATENÇÃO] "Oi"') == ("Oi", "attention", None)
    assert parse_draft("  Oi tudo bem?  ") == ("Oi tudo bem?", "ok", None)
    state = {
        "history": [
            {"id": "1", "text": "oi", "own": False},
            {"id": "2", "text": "tudo?", "own": False},
            {"id": "3", "text": "match", "own": False, "system": True},
            {"id": "4", "text": None, "own": False, "image_url": "u"},
        ],
        "images": {},
    }
    assert conversation(state) == [
        {"role": "user", "content": "oi\ntudo?\n[foto que não abriu]"}
    ]


def test_current_turn_anchors_who_said_what():
    """Regressão: o dono contou "Nunca namorei" e o rascunho respondeu "também
    nunca namorei", como se a frase fosse do match."""
    history = [
        {"id": "1", "text": "Oi, tudo bem?", "own": True, "created_at": 1794605706},
        {"id": "2", "text": "Tudo e vc", "own": False, "created_at": 1794606361},
        {"id": "3", "text": "Eita kkkk eu também", "own": True, "created_at": 1794678187},
        {"id": "4", "text": "Nunca namorei", "own": True, "created_at": 1794678195},
        {"id": "5", "text": "Passada kk", "own": False, "created_at": 1794678441},
        {"id": "6", "text": "E vc o da foto?", "own": False, "created_at": 1794678450},
    ]
    turn = current_turn({"history": history}, "João", "Bia")
    mine, theirs = turn.split("Depois disso")
    assert '"Eita kkkk eu também"' in mine and '"Nunca namorei"' in mine
    assert "Oi, tudo bem?" not in turn and "Tudo e vc" not in turn
    assert '"Passada kk"' in theirs and '"E vc o da foto?"' in theirs
    assert "não por Bia" in turn

    # Sem fala nova do match: avisa para não repetir.
    waiting = current_turn({"history": history[:4]}, "João", "Bia")
    assert "ainda não respondeu" in waiting and "Depois disso" not in waiting

    # Horário nas falas e rótulos explícitos no transcript do ChatGPT.
    messages = conversation({"history": history}, ZoneInfo("America/Sao_Paulo"))
    assert messages[-1] == {
        "role": "user",
        "content": "[14/11 14:47] Passada kk\n[14/11 14:47] E vc o da foto?",
    }
    _, text = transcript(messages)
    assert "[VOCÊ] [14/11 14:43] Eita kkkk eu também\n[14/11 14:43] Nunca namorei" in text
    assert "[MATCH] [14/11 14:47] Passada kk" in text

    # O modelo às vezes imita o horário: sai do rascunho.
    assert parse_draft("[14/11 14:50] Sou eu sim kkk") == ("Sou eu sim kkk", "ok", None)
    assert parse_draft("[14/11 14:50] [ATENCAO: x] Oi")[1] == "attention"
    assert "bengala" not in prompts.DRAFT_RULES


def test_drafts_routes(redis_url):
    settings = Settings(
        access_token=TEST_TOKEN,
        session=TEST_SESSION,
        min_interval=0,
        redis_url=redis_url,
    )
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        store = client.app.state.drafts

        async def seed():
            await store.redis.delete(store.prefix + "drafts")
            await store.publish(
                {
                    "draft_id": "d1",
                    "thread_id": "t",
                    "person_id": "ana",
                    "name": "Ana",
                    "text": "Oi!",
                    "flag": "ok",
                    "incoming": [],
                    "created_at": 1,
                }
            )

        client.portal.call(seed)
        [draft] = client.get("/api/v1/drafts").json()
        assert draft["text"] == "Oi!" and draft["status"] == "pending"
        bad = client.post(
            "/api/v1/drafts/decide",
            json={"person_id": "ana", "draft_id": "d1", "action": "edit"},
        )
        assert bad.status_code == 422
        ok = client.post(
            "/api/v1/drafts/decide",
            json={
                "person_id": "ana",
                "draft_id": "d1",
                "action": "edit",
                "text": "Olá!",
            },
        )
        assert ok.json()["status"] == "approved"
        assert ok.json()["text"] == "Oi!"
        again = client.post(
            "/api/v1/drafts/decide",
            json={"person_id": "ana", "draft_id": "d1", "action": "approve"},
        )
        assert again.status_code == 409
        assert client.get("/api/v1/drafts").json() == []
        decision = client.portal.call(store.next_decision)
        assert decision["text"] == "Olá!" and decision["thread_id"] == "t"


def test_drafts_routes_require_redis():
    settings = Settings(access_token=TEST_TOKEN, session=TEST_SESSION, min_interval=0)
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        response = client.get("/api/v1/drafts")
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "AGENT_REQUIRES_REDIS"


def test_api_reloads_connections_after_backend_restart():
    from agent.api import LocalApi

    calls = []

    def handler(request):
        calls.append(request.url.path)
        if (
            request.url.path.endswith("/messages")
            and calls.count(request.url.path) == 1
        ):
            return httpx.Response(
                404, json={"error": {"code": "CONNECTION_NOT_LOADED", "message": "x"}}
            )
        if request.url.path.endswith("/connections"):
            return httpx.Response(200, json={"items": []})
        return httpx.Response(200, json={"items": [{"id": "1"}]})

    async def scenario():
        api = LocalApi("http://test", "t", transport=httpx.MockTransport(handler))
        assert await api.messages("ana", 10) == [{"id": "1"}]
        with pytest.raises(ApiError):
            await LocalApi(
                "http://test",
                "t",
                transport=httpx.MockTransport(
                    lambda r: httpx.Response(
                        409,
                        json={"error": {"code": "MESSAGE_NOT_SENT", "message": "x"}},
                    )
                ),
            ).send("ana", "oi")
        await api.close()

    asyncio.run(scenario())
    assert calls == ["/api/v1/messages", "/api/v1/connections", "/api/v1/messages"]


def test_setup_problems_explain_missing_configuration():
    from agent.api import setup_problems

    disabled = {"backend": "memory", "watcher": {"state": "disabled"}}
    problems = setup_problems(disabled)
    assert any("WATCHER_ENABLED=1" in p for p in problems)
    assert any("REDIS_URL" in p for p in problems)
    healthy = {"backend": "redis", "watcher": {"state": "running", "last_error": None}}
    assert setup_problems(healthy) == []


def test_requeue_skips_sent_and_can_drop_caches(redis_url):
    from agent.requeue import requeue
    from backend.badoo_api.inbox.queue import RedisInbox

    async def scenario():
        redis = aioredis.from_url(redis_url, decode_responses=True)
        await redis.flushdb()
        store = DraftStore(redis)
        incoming = [{"id": "1", "text": "oi", "image_url": None}]
        for person, status in (
            ("ana", "pending"),
            ("bia", "sent"),
            ("caio", "rejected"),
        ):
            await store.publish(
                {
                    "draft_id": person,
                    "thread_id": person,
                    "person_id": person,
                    "name": person,
                    "text": "x",
                    "incoming": incoming,
                    "created_at": 1,
                }
            )
            if status != "pending":
                await store.finish(person, person, status, None, 2)
        await redis.set("badoo:agent:persona:v3:ana:a:b", "{}")
        await redis.set("badoo:agent:me", "{}")
        await requeue(redis, redis_url, fresh=True)
        assert not await redis.exists(
            "badoo:agent:persona:v3:ana:a:b", "badoo:agent:me"
        )
        inbox = RedisInbox(redis_url, 0, 0, 600)
        claimed = {(await inbox.claim(now_ms()))["person_id"] for _ in range(2)}
        assert claimed == {"ana", "caio"}
        assert await inbox.claim(now_ms()) is None
        assert await store.pending() == []
        assert (await store.get("ana"))["status"] == "superseded"
        await inbox.close()
        await redis.flushdb()
        await redis.aclose()

    from backend.badoo_api.inbox.queue import now_ms

    asyncio.run(scenario())


def test_auto_mode_sends_with_delay_and_respects_limits(env):
    async def scenario():
        worker, api, llm, drafts, redis = await env()
        store = worker.deps.agent_store
        await store.update(
            {
                "review_mode": "auto",
                "auto_delay_min": 5,
                "auto_delay_max": 6,
                "auto_max_per_hour": 1,
            }
        )
        api.jobs.append(job("c1"))
        await worker.step()
        # Enviado sem aprovação, depois da espera aleatória.
        assert api.sent == [("ana", "Que lugar lindo! Foi numa trilha?")]
        assert 5 <= worker.sleeps[0] <= 6
        draft = await drafts.get("ana")
        assert draft["status"] == "sent" and draft["detail"] == "automático"
        assert await drafts.pending() == []
        assert [d["draft_id"] for d in await drafts.recent()] == ["c1"]

        # Limite por hora atingido: o próximo fica para revisão manual.
        api.jobs.append(job("c2"))
        await worker.step()
        assert len(api.sent) == 1
        [pending] = await drafts.pending()
        assert pending["flag"] == "attention"
        assert "limite" in pending["reason"]
        await redis.aclose()

    asyncio.run(scenario())


def test_auto_mode_keeps_flagged_drafts_for_review(env):
    async def scenario():
        worker, api, llm, drafts, redis = await env(
            reply="[ATENCAO: pediu telefone] Passo sim"
        )
        await worker.deps.agent_store.update({"review_mode": "auto"})
        api.jobs.append(job())
        await worker.step()
        assert api.sent == [] and worker.sleeps == []
        assert (await drafts.pending())[0]["flag"] == "attention"
        await redis.aclose()

    asyncio.run(scenario())


def test_edited_prompt_and_model_refresh_caches_and_index(env):
    async def scenario():
        worker, api, llm, drafts, redis = await env()
        store = worker.deps.agent_store
        api.jobs.append(job("c1"))
        await worker.step()
        [person] = await store.people()
        assert person["person_id"] == "ana" and person["name"] == "Ana"
        assert person["photo_url"] == "https://x.badoocdn.com/ana-1.jpg"
        detail = await store.person("ana")
        assert detail["analysis"]["resumo"] == "Fotógrafa carioca"
        assert detail["persona"]["resumo"] == "Leve, curioso sobre fotografia"
        calls = len(llm.structured_calls)

        # Regras da resposta editadas: vale no rascunho, sem refazer análises.
        await store.set_prompt("DRAFT_RULES", "REGRA NOVA: seja breve.")
        api.jobs.append(job("c2"))
        await worker.step()
        assert len(llm.structured_calls) == calls
        assert "\n\nREGRA NOVA: seja breve.\n\nPONTO ATUAL DA CONVERSA" in llm.chats[-1][0]["content"]

        # Prompt da análise editado: refaz a análise do match e a persona.
        await store.set_prompt("PERSON_SYSTEM", "ANÁLISE NOVA do match, bem curta.")
        api.jobs.append(job("c3"))
        await worker.step()
        systems = [s for s, _, _ in llm.structured_calls[calls:]]
        assert "ANÁLISE NOVA do match, bem curta." in systems
        assert prompts.PERSONA_SYSTEM in systems
        assert prompts.OWNER_SYSTEM not in systems
        calls = len(llm.structured_calls)

        # Trocar de modelo refaz as análises com o modelo novo.
        await store.update({"model": "outro:7b"})
        api.jobs.append(job("c4"))
        await worker.step()
        assert llm.model == "outro:7b" and llm.vision_model == "outro:7b"
        assert len(llm.structured_calls) > calls
        assert (await store.people())[0]["model"] == "outro:7b"

        assert await store.forget_person("ana")
        assert await store.people() == []
        assert not await redis.exists(detail["analysis_key"], detail["persona_key"])
        await redis.aclose()

    asyncio.run(scenario())


def test_model_per_stage(env):
    """Estratégia num modelo forte, rascunho num leve; o resto herda o padrão."""

    async def scenario():
        worker, api, llm, drafts, redis = await env()
        store = worker.deps.agent_store
        await store.update(
            {
                "model": "padrao:9b",
                "stages": {
                    "persona": {"provider": "ollama", "model": "forte:32b"},
                    "draft": {"provider": "ollama", "model": "leve:4b"},
                },
            }
        )
        api.jobs.append(job("c1"))
        await worker.step()
        used = dict(llm.used)
        assert used[prompts.PERSONA_SYSTEM] == "forte:32b"
        assert used["chat"] == "leve:4b"
        assert used[prompts.OWNER_SYSTEM] == used[prompts.PERSON_SYSTEM] == "padrao:9b"
        assert used[prompts.IMAGE_SYSTEM] == "padrao:9b"
        assert (await store.people())[0]["model"] == "forte:32b"

        # Trocar só o modelo do rascunho não refaz análises nem a estratégia.
        calls = len(llm.structured_calls)
        await store.update(
            {"stages": {"persona": {"provider": "ollama", "model": "forte:32b"}}}
        )
        api.jobs.append(job("c2"))
        await worker.step()
        assert len(llm.structured_calls) == calls
        assert llm.used[-1] == ("chat", "padrao:9b")

        # Trocar o da estratégia refaz só a estratégia.
        await store.update(
            {"stages": {"persona": {"provider": "ollama", "model": "outro:70b"}}}
        )
        api.jobs.append(job("c3"))
        await worker.step()
        assert [s for s, _, _ in llm.structured_calls[calls:]] == [
            prompts.PERSONA_SYSTEM
        ]
        await redis.aclose()

    asyncio.run(scenario())


def test_agent_routes(redis_url, monkeypatch):
    from backend.badoo_api.inbox import agent_routes

    def ollama(request):
        if request.url.path == "/api/tags":
            return httpx.Response(
                200,
                json={
                    "models": [
                        {
                            "name": "qwen3.5:9b",
                            "size": 6_600_000_000,
                            "details": {"parameter_size": "9.0B"},
                        },
                        {"name": "texto:8b", "size": 5_200_000_000, "details": {}},
                    ]
                },
            )
        name = json.loads(request.content)["model"]
        caps = (
            ["completion", "vision", "tools"]
            if name.startswith("qwen")
            else ["completion"]
        )
        return httpx.Response(200, json={"capabilities": caps})

    # Sem o Codex CLI, o provedor ChatGPT fica indisponível.
    monkeypatch.setattr(agent_routes, "codex_binary", lambda: None)
    monkeypatch.setattr(
        agent_routes,
        "ollama_client",
        lambda host: httpx.AsyncClient(
            base_url=host, transport=httpx.MockTransport(ollama)
        ),
    )
    settings = Settings(
        access_token=TEST_TOKEN,
        session=TEST_SESSION,
        min_interval=0,
        redis_url=redis_url,
    )
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        client.portal.call(client.app.state.drafts.redis.flushdb)

        current = client.get("/api/v1/agent/settings").json()
        assert current["review_mode"] == "manual"
        assert current["model"] == "qwen3.5:9b" == current["vision_model"]
        assert [p["available"] for p in current["providers"]] == [True, False]
        updated = client.put(
            "/api/v1/agent/settings", json={"review_mode": "auto", "model": "texto:8b"}
        ).json()
        assert (
            updated["review_mode"] == "auto" and updated["vision_model"] == "texto:8b"
        )
        bad = client.put("/api/v1/agent/settings", json={"provider": "chatgpt_browser"})
        assert bad.json()["error"]["code"] == "PROVIDER_UNAVAILABLE"

        # Modelo por etapa: escolha própria, effort ignorado no Ollama, null volta
        # ao padrão.
        staged = client.put(
            "/api/v1/agent/settings",
            json={
                "stages": {
                    "persona": {"provider": "ollama", "model": "qwen3.5:9b", "effort": "high"},
                    "draft": {"provider": "ollama", "model": "texto:8b"},
                }
            },
        ).json()
        assert staged["stages"] == {
            "persona": {"provider": "ollama", "model": "qwen3.5:9b", "effort": None},
            "draft": {"provider": "ollama", "model": "texto:8b", "effort": None},
        }
        staged = client.put(
            "/api/v1/agent/settings", json={"stages": {"draft": None}}
        ).json()
        assert list(staged["stages"]) == ["persona"]
        bad = client.put(
            "/api/v1/agent/settings",
            json={"stages": {"draft": {"provider": "chatgpt_browser"}}},
        )
        assert bad.json()["error"]["code"] == "PROVIDER_UNAVAILABLE"
        bad = client.put(
            "/api/v1/agent/settings",
            json={"stages": {"desconhecida": {"provider": "ollama"}}},
        )
        assert bad.status_code == 422
        bad = client.put(
            "/api/v1/agent/settings", json={"auto_delay_min": 100, "auto_delay_max": 10}
        )
        assert bad.status_code == 422

        models = client.get("/api/v1/agent/models").json()
        assert models[0] == {
            "name": "qwen3.5:9b",
            "size_gb": 6.6,
            "parameters": "9.0B",
            "vision": True,
            "tools": True,
        }
        assert models[1]["vision"] is False

        items = client.get("/api/v1/agent/prompts").json()
        assert items[0]["key"] == "DRAFT_RULES" and not items[0]["edited"]
        assert items[0]["text"] == prompts.DRAFT_RULES
        text = "Regras editadas pelo operador para testar."
        edit = client.put("/api/v1/agent/prompts/DRAFT_RULES", json={"text": text})
        assert edit.is_success
        item = client.get("/api/v1/agent/prompts").json()[0]
        assert (
            item["edited"]
            and item["text"] == text
            and item["default"] == prompts.DRAFT_RULES
        )
        assert client.delete("/api/v1/agent/prompts/DRAFT_RULES").is_success
        assert not client.get("/api/v1/agent/prompts").json()[0]["edited"]
        assert (
            client.put("/api/v1/agent/prompts/NOPE", json={"text": text}).status_code
            == 404
        )

        store = AgentStore(client.app.state.drafts.redis)

        async def seed():
            await client.app.state.drafts.redis.set(
                "badoo:agent:person:v5:ana:x", json.dumps({"resumo": "r"})
            )
            await store.index_person(
                "ana",
                {
                    "name": "Ana",
                    "analysis_key": "badoo:agent:person:v5:ana:x",
                    "persona_key": "badoo:agent:persona:v5:ana:x",
                    "updated_at": 5,
                },
            )

        client.portal.call(seed)
        assert client.get("/api/v1/agent/people").json()[0]["name"] == "Ana"
        detail = client.get("/api/v1/agent/people/ana").json()
        assert detail["analysis"] == {"resumo": "r"} and detail["persona"] is None
        assert client.delete("/api/v1/agent/people/ana").is_success
        assert client.get("/api/v1/agent/people/ana").status_code == 404
