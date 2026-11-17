"""Provedor ChatGPT (codex app-server) contra um app-server falso por stdio."""

import asyncio
import json
import os
import sys
from dataclasses import replace
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from agent.chatgpt import ChatGptLlm, action_schema, transcript
from agent.config import AgentSettings
from agent.graph import TOOLS
from backend.badoo_api.codex_app import CodexAppServer, CodexError, strict_schema
from backend.badoo_api.config import Settings
from backend.badoo_api.main import create_app
from tests.backend_fixtures import TEST_SESSION, TEST_TOKEN, FakeBadoo

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def fake_codex(tmp_path, monkeypatch):
    """Coloca um ``codex`` falso no PATH; devolve o CODEX_HOME de teste."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    script = bin_dir / "codex"
    script.write_text(
        f'#!/bin/sh\nexec "{sys.executable}" "{ROOT / "tests" / "fake_codex.py"}" "$@"\n'
    )
    script.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    home = tmp_path / "codex-home"
    return home


def state(home: Path) -> dict:
    return json.loads((home / "fake-state.json").read_text())


def calls(home: Path, method: str) -> list[dict]:
    return [c["params"] for c in state(home)["calls"] if c["method"] == method]


def test_strict_schema_closes_objects_recursively():
    schema = {
        "type": "object",
        "properties": {
            "a": {"type": "string"},
            "b": {
                "type": "object",
                "properties": {"c": {"type": "integer"}},
                "required": [],
            },
        },
        "required": ["a"],
    }
    strict = strict_schema(schema)
    assert strict["additionalProperties"] is False and strict["required"] == ["a", "b"]
    inner = strict["properties"]["b"]
    assert inner["additionalProperties"] is False and inner["required"] == ["c"]
    assert schema["required"] == ["a"]  # o original não muda


def test_bridge_login_models_and_turn(fake_codex):
    async def run():
        async with CodexAppServer(fake_codex) as server:
            assert (await server.account())["logged_in"] is False
            started = await server.login_start()
            assert started["auth_url"].startswith("https://auth.example/")
            result = await server.wait_login(started["login_id"], timeout=5)
            assert result["success"] is True
        async with CodexAppServer(fake_codex) as server:
            account = await server.account()
            assert account == {
                "logged_in": True,
                "auth_type": "chatgpt",
                "plan": "plus",
                "email": "dono@example.com",
            }
            models = await server.models()
            assert [m["id"] for m in models] == [
                "gpt-teste",
                "gpt-texto",
            ]  # oculto fora
            assert models[0] == {
                "id": "gpt-teste",
                "label": "GPT Teste",
                "default": True,
                "vision": True,
                "efforts": ["low", "high"],
                "default_effort": "low",
            }
            out = await server.run_turn(
                model="gpt-teste",
                instructions="sistema",
                text="descreva",
                images=[b"\xff\xd8jpg"],
                output_schema={
                    "type": "object",
                    "properties": {"descricao": {"type": "string"}},
                },
                effort="high",
            )
            assert json.loads(out) == {"descricao": "1 imagem(ns)"}
            await server.logout()
            assert (await server.account())["logged_in"] is False

    asyncio.run(run())
    thread = calls(fake_codex, "thread/start")[0]
    assert thread["sandbox"] == "read-only" and thread["approvalPolicy"] == "never"
    assert thread["ephemeral"] is True and thread["developerInstructions"] == "sistema"
    turn = calls(fake_codex, "turn/start")[0]
    assert turn["effort"] == "high"
    assert turn["outputSchema"]["additionalProperties"] is False
    assert turn["input"][1]["type"] == "localImage"
    assert not Path(turn["input"][1]["path"]).exists()  # temporário apagado


def test_bridge_reports_failed_turn_and_missing_binary(fake_codex, monkeypatch):
    async def run():
        async with CodexAppServer(fake_codex) as server:
            with pytest.raises(CodexError) as failure:
                await server.run_turn(model="gpt-teste", instructions="", text="oi")
            assert failure.value.code == "CODEX_TURN_FAILED"

    asyncio.run(run())
    monkeypatch.setenv("PATH", "/nonexistent")

    async def missing():
        with pytest.raises(CodexError) as failure:
            await CodexAppServer(fake_codex).start()
        assert failure.value.code == "CODEX_NOT_INSTALLED"

    asyncio.run(missing())


def test_chatgpt_llm_structured_and_tool_loop(fake_codex, monkeypatch):
    monkeypatch.setenv("APP_ACCESS_TOKEN", "x" * 40)
    settings = replace(AgentSettings.from_env(), codex_home=str(fake_codex))
    tools_called = []

    async def hora_atual():
        tools_called.append("hora_atual")
        return "segunda, 20h"

    async def run():
        async with CodexAppServer(fake_codex) as server:
            await server.wait_login((await server.login_start())["login_id"], 5)
        llm = ChatGptLlm(settings)
        llm.model, llm.vision_model, llm.effort = "gpt-texto", "gpt-teste", "medium"
        try:
            data = await llm.structured(
                "sys",
                "analise",
                {"type": "object", "properties": {"x": {"type": "string"}}},
                [b"img"],
            )
            text = await llm.chat(
                [
                    {"role": "system", "content": "regras"},
                    {"role": "user", "content": "oi"},
                ],
                TOOLS,
                {"hora_atual": hora_atual},
            )
        finally:
            await llm.close()
        return data, text

    data, text = asyncio.run(run())
    assert data == {"x": "1 imagem(ns)"}
    assert text == "oi! tudo bem?" and tools_called == ["hora_atual"]
    threads = calls(fake_codex, "thread/start")
    assert threads[0]["model"] == "gpt-teste"  # imagem usa o modelo de visão
    assert threads[1]["model"] == "gpt-texto"
    assert "## Ferramentas" in threads[1]["developerInstructions"]
    turns = calls(fake_codex, "turn/start")
    assert all(t["effort"] == "medium" for t in turns)
    assert "[resultado de hora_atual] segunda, 20h" in turns[2]["input"][0]["text"]


def test_transcript_and_action_schema():
    system, text = transcript(
        [
            {"role": "system", "content": "A"},
            {"role": "user", "content": "oi"},
            {"role": "assistant", "content": "olá"},
        ]
    )
    assert system == "A" and text == "[MATCH] oi\n[VOCÊ] olá"
    assert action_schema(["x"])["properties"]["ferramenta"]["enum"] == ["x", ""]


@pytest.fixture
def api(fake_codex, redis_url):
    settings = Settings(
        access_token=TEST_TOKEN,
        session=TEST_SESSION,
        min_interval=0,
        redis_url=redis_url,
        codex_home=str(fake_codex),
    )
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        client.portal.call(client.app.state.drafts.redis.flushdb)
        yield client


def test_chatgpt_routes_login_models_settings_and_logout(api, fake_codex):
    status = api.get("/api/v1/agent/chatgpt").json()
    assert status["installed"] is True and status["logged_in"] is False
    providers = api.get("/api/v1/agent/settings").json()["providers"]
    assert {p["id"]: p["available"] for p in providers} == {
        "ollama": True,
        "chatgpt_browser": True,
    }
    refused = api.put("/api/v1/agent/settings", json={"provider": "chatgpt_browser"})
    assert refused.json()["error"]["code"] == "CHATGPT_LOGIN_REQUIRED"

    login = api.post("/api/v1/agent/chatgpt/login").json()
    assert login["state"] == "pending" and login["auth_url"].startswith(
        "https://auth.example/"
    )
    for _ in range(50):
        status = api.get("/api/v1/agent/chatgpt").json()
        if status["login"]["state"] != "pending":
            break
        api.portal.call(asyncio.sleep, 0.1)
    assert status["login"]["state"] == "success"
    assert (
        status["logged_in"]
        and status["plan"] == "plus"
        and status["email"] == "d***@example.com"
    )

    models = api.get("/api/v1/agent/chatgpt/models").json()
    assert [m["id"] for m in models] == ["gpt-teste", "gpt-texto"]
    updated = api.put(
        "/api/v1/agent/settings",
        json={
            "provider": "chatgpt_browser",
            "chatgpt_model": "gpt-teste",
            "chatgpt_vision_model": "gpt-teste",
            "chatgpt_effort": "high",
        },
    ).json()
    assert (
        updated["provider"] == "chatgpt_browser" and updated["chatgpt_effort"] == "high"
    )
    for bad in (
        {"chatgpt_model": "inexistente"},
        {"chatgpt_vision_model": "gpt-texto"},  # não aceita imagem
        {"chatgpt_model": "gpt-texto", "chatgpt_effort": "high"},  # só medium
        {"chatgpt_effort": "absurdo"},
    ):
        assert api.put("/api/v1/agent/settings", json=bad).status_code == 422, bad

    # Modelo por etapa: estratégia forte com mais raciocínio, rascunho leve.
    staged = api.put(
        "/api/v1/agent/settings",
        json={
            "stages": {
                "persona": {
                    "provider": "chatgpt_browser",
                    "model": "gpt-teste",
                    "effort": "high",
                },
                "draft": {"provider": "chatgpt_browser", "model": "gpt-texto"},
                "images": {"provider": "ollama", "model": "qwen"},
            }
        },
    ).json()
    assert staged["stages"]["persona"]["effort"] == "high"
    assert staged["stages"]["draft"]["model"] == "gpt-texto"
    for stage, bad in (
        ("analysis", {"model": "gpt-texto"}),  # recebe fotos, modelo sem visão
        ("persona", {"model": "gpt-texto", "effort": "high"}),  # só medium
        ("draft", {"model": "inexistente"}),
    ):
        refused = api.put(
            "/api/v1/agent/settings",
            json={"stages": {stage: {"provider": "chatgpt_browser", **bad}}},
        )
        assert refused.status_code == 422, (stage, bad)

    assert api.post("/api/v1/agent/chatgpt/logout").json() == {"ok": True}
    assert api.get("/api/v1/agent/chatgpt").json()["logged_in"] is False
    after = api.get("/api/v1/agent/settings").json()
    assert after["provider"] == "ollama"
    # Etapas no ChatGPT voltam ao padrão; a do Ollama fica.
    assert after["stages"] == {
        "images": {"provider": "ollama", "model": "qwen", "effort": None}
    }


def test_chatgpt_login_failure_and_cancel(api, fake_codex, monkeypatch):
    monkeypatch.setenv("FAKE_CODEX_LOGIN", "fail")
    api.post("/api/v1/agent/chatgpt/login")
    for _ in range(50):
        status = api.get("/api/v1/agent/chatgpt").json()
        if status["login"]["state"] != "pending":
            break
        api.portal.call(asyncio.sleep, 0.1)
    assert status["login"] == {
        "state": "failed",
        "auth_url": "https://auth.example/oauth?x=1",
        "error": "recusado",
    }

    monkeypatch.setenv("FAKE_CODEX_LOGIN", "hang")
    assert api.post("/api/v1/agent/chatgpt/login").json()["state"] == "pending"
    # Segundo pedido reaproveita o login pendente.
    assert api.post("/api/v1/agent/chatgpt/login").json()["state"] == "pending"
    assert len(calls(fake_codex, "account/login/start")) == 2
    assert api.delete("/api/v1/agent/chatgpt/login").json()["state"] == "cancelled"
    assert calls(fake_codex, "account/login/cancel")


def test_chatgpt_unavailable_without_codex(redis_url, monkeypatch, tmp_path):
    from backend.badoo_api.inbox import agent_routes

    monkeypatch.setattr(agent_routes, "codex_binary", lambda: None)
    settings = Settings(
        access_token=TEST_TOKEN,
        session=TEST_SESSION,
        min_interval=0,
        redis_url=redis_url,
        codex_home=str(tmp_path / "h"),
    )
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        assert client.get("/api/v1/agent/chatgpt").json()["installed"] is False
        refused = client.put(
            "/api/v1/agent/settings", json={"provider": "chatgpt_browser"}
        )
        assert refused.json()["error"]["code"] == "PROVIDER_UNAVAILABLE"


def test_worker_switches_provider_per_job():
    from types import SimpleNamespace

    from agent.worker import Worker

    class Store:
        def __init__(self, runtime):
            self.runtime = runtime

        async def settings(self):
            return self.runtime

        async def prompt_overrides(self):
            return {}

    ollama = SimpleNamespace(model=None, vision_model=None)
    chatgpt = SimpleNamespace(model=None, vision_model=None, effort=None)
    runtime = {
        "provider": "chatgpt_browser",
        "model": "qwen",
        "vision_model": None,
        "chatgpt_model": "gpt-texto",
        "chatgpt_vision_model": "gpt-teste",
        "chatgpt_effort": "high",
    }
    deps = SimpleNamespace(
        llm=ollama,
        llms={"ollama": ollama, "chatgpt_browser": chatgpt},
        profiler=SimpleNamespace(llm=ollama, overrides=None),
        agent_store=Store(runtime),
        settings=SimpleNamespace(model="padrao", vision_model="padrao"),
        runtime={},
    )
    worker = Worker(deps, graph=None)
    asyncio.run(worker.refresh())
    assert deps.llm is chatgpt and deps.profiler.llm is chatgpt
    assert (chatgpt.model, chatgpt.vision_model, chatgpt.effort) == (
        "gpt-texto",
        "gpt-teste",
        "high",
    )
    # Sem escolha por etapa: juiz/estratégia/leitor/rascunho no modelo da
    # conversa, análise/fotos no de visão, todos com o raciocínio padrão.
    stages = deps.stages
    assert deps.profiler.stages is stages
    assert {k: (v.provider, v.model, v.effort) for k, v in stages.items()} == {
        "analysis": ("chatgpt_browser", "gpt-teste", "high"),
        "judge": ("chatgpt_browser", "gpt-texto", "high"),
        "persona": ("chatgpt_browser", "gpt-texto", "high"),
        "reader": ("chatgpt_browser", "gpt-texto", "high"),
        "draft": ("chatgpt_browser", "gpt-texto", "high"),
        "images": ("chatgpt_browser", "gpt-teste", "high"),
    }
    runtime["provider"] = "ollama"
    asyncio.run(worker.refresh())
    assert deps.llm is ollama and deps.profiler.llm is ollama
    assert (ollama.model, ollama.vision_model) == ("qwen", "qwen")

    # Etapas misturando provedores; as cópias não mexem no provedor original.
    runtime["stages"] = {
        "persona": {"provider": "chatgpt_browser", "model": None, "effort": "high"},
        "draft": {"provider": "ollama", "model": "leve"},
    }
    asyncio.run(worker.refresh())
    persona, draft = deps.stages["persona"], deps.stages["draft"]
    assert (persona.provider, persona.model, persona.effort) == (
        "chatgpt_browser",
        None,
        "high",
    )
    assert (draft.provider, draft.model, draft.vision_model) == (
        "ollama",
        "leve",
        "leve",
    )
    assert deps.stages["analysis"].model == "qwen"
    assert (ollama.model, chatgpt.effort) == ("qwen", "high")
