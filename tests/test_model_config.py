"""Configuração local efetiva, recarga e precedência sem Redis externo."""

import asyncio
import json
from types import SimpleNamespace

import pytest

from agent.config import AgentSettings
from agent.stages import choice
from agent.worker import Worker
from backend.badoo_api.inbox import agent_routes, model_config
from backend.badoo_api.inbox.agent_store import AgentStore


class MemoryRedis:
    def __init__(self):
        self.values = {}

    async def get(self, key):
        return self.values.get(key)

    async def set(self, key, value):
        self.values[key] = value

    async def hgetall(self, key):
        return {}


@pytest.fixture
def config_file(tmp_path, monkeypatch):
    path = tmp_path / "models.json"
    path.write_text('{"stages": {}}')
    monkeypatch.setenv("AGENT_MODELS_FILE", str(path))
    return path


def write_config(path, stage="draft", model="modelo-configurado", effort="low"):
    path.write_text(json.dumps({"stages": {stage: {"model": model, "effort": effort}}}))


def test_optional_file_and_explicit_missing_file(tmp_path, monkeypatch):
    path = tmp_path / "missing.json"
    monkeypatch.delenv("AGENT_MODELS_FILE", raising=False)
    monkeypatch.setattr(model_config, "DEFAULT_FILE", path)
    assert model_config.file_stages() == {}
    monkeypatch.setenv("AGENT_MODELS_FILE", str(path))
    with pytest.raises(model_config.ModelConfigError, match="não encontrado"):
        model_config.file_stages()


@pytest.mark.parametrize(
    "raw",
    [
        "{",
        "[]",
        '{"stage": {}}',
        '{"stages": []}',
        '{"stages": {"typo": {}}}',
        '{"stages": {"draft": null}}',
        '{"stages": {"draft": {"thinking": "low"}}}',
        '{"stages": {"draft": {"provider": "typo"}}}',
        '{"stages": {"draft": {"model": 123}}}',
        '{"stages": {"draft": {"effort": "typo"}}}',
        '{"stages": {"draft": {"provider": "ollama", "effort": "high"}}}',
    ],
)
def test_invalid_config_fails_explicitly(config_file, raw):
    config_file.write_text(raw)
    with pytest.raises(model_config.ModelConfigError) as error:
        model_config.file_stages()
    assert error.value.status == 503
    assert error.value.code == "AGENT_MODEL_CONFIG_INVALID"


def test_file_priority_reload_and_removal_restore_ui_choice(config_file):
    async def scenario():
        redis = MemoryRedis()
        store = AgentStore(redis)
        previous = {"provider": "ollama", "model": "modelo-da-interface"}
        await store.update({"stages": {"draft": previous}})
        write_config(config_file)
        settings = await store.settings()
        assert choice(settings, AgentSettings(), "draft") == {
            "provider": "chatgpt_browser",
            "model": "modelo-configurado",
            "effort": "low",
        }
        # Salvar outra opção não materializa as escolhas do arquivo em Redis.
        await store.update({"review_mode": "manual", "stages": settings["stages"]})
        assert json.loads(redis.values[store.prefix + "settings"])["stages"] == {
            "draft": previous
        }
        write_config(config_file, model="outro-modelo", effort="medium")
        assert (await store.settings())["stages"]["draft"]["effort"] == "medium"
        assert (await store.settings())["stages"]["draft"]["model"] == "outro-modelo"
        config_file.write_text('{"stages": {}}')
        assert (await store.settings())["stages"]["draft"] == previous

    asyncio.run(scenario())


def test_worker_applies_file_model_and_effort_on_next_refresh(config_file):
    async def scenario():
        store = AgentStore(MemoryRedis())
        ollama = SimpleNamespace(model=None, vision_model=None)
        chatgpt = SimpleNamespace(model=None, vision_model=None, effort=None)
        deps = SimpleNamespace(
            settings=AgentSettings(),
            agent_store=store,
            llm=ollama,
            llms={"ollama": ollama, "chatgpt_browser": chatgpt},
            profiler=SimpleNamespace(),
        )
        worker = Worker(deps, graph=None)
        write_config(config_file, effort="medium")
        await worker.refresh()
        assert deps.stages["draft"].model == "modelo-configurado"
        assert deps.stages["draft"].effort == "medium"
        assert deps.stages["draft"].provider == "chatgpt_browser"
        assert deps.profiler.stages is deps.stages
        write_config(config_file, model="outro", effort="low")
        await worker.refresh()
        assert deps.stages["draft"].model == "outro"
        assert deps.stages["draft"].effort == "low"

    asyncio.run(scenario())


def test_ui_saves_model_and_effort_to_file_and_can_restore_default(config_file, monkeypatch):
    async def scenario():
        store = AgentStore(MemoryRedis())
        initial = {"provider": "ollama", "model": "antigo"}
        await store.update({"stages": {"draft": initial}})
        config_file.write_text(json.dumps({
            "_leia": "manter",
            "stages": {
                "draft": {"model": "original", "effort": "low"},
                "reader": {"model": "outro"},
            },
        }))
        request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(
            settings=SimpleNamespace(agent_model="local")
        )))

        async def account(request):
            return {"logged_in": True}

        async def catalog(request):
            return {"novo": {
                "default": False, "efforts": ["medium"], "label": "Novo"
            }}

        monkeypatch.setattr(agent_routes, "agent_store", lambda request: store)
        monkeypatch.setattr(agent_routes, "codex_binary", lambda: "codex")
        monkeypatch.setattr(agent_routes, "chatgpt_account", account)
        monkeypatch.setattr(agent_routes, "chatgpt_catalog", catalog)
        expected = {"provider": "chatgpt_browser", "model": "novo", "effort": "medium"}
        saved = await agent_routes.write_settings(
            request, agent_routes.SettingsEdit(stages={"draft": expected})
        )
        assert saved["stages"]["draft"] == expected
        content = json.loads(config_file.read_text())
        assert content["_leia"] == "manter"
        assert content["stages"]["draft"] == expected
        assert content["stages"]["reader"]["model"] == "outro"

        content["stages"]["draft"]["model"] = "editado-no-arquivo"
        config_file.write_text(json.dumps(content))
        loaded = await agent_routes.read_settings(request)
        assert loaded["stages"]["draft"]["model"] == "editado-no-arquivo"

        await agent_routes.write_settings(
            request, agent_routes.SettingsEdit(stages={"draft": None})
        )
        assert "draft" not in (await store.settings())["stages"]
        assert "draft" not in json.loads(config_file.read_text())["stages"]

    asyncio.run(scenario())
