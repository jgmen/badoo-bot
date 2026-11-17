"""Autolike do Encontros: decisões, ritmo e paradas de segurança."""

import asyncio
import time

import httpx
import pytest
from fastapi.testclient import TestClient

from backend.badoo_api.badoo.client import BadooClient
from backend.badoo_api.config import Settings
from backend.badoo_api.errors import ApiError
from backend.badoo_api.features.autolike import (
    AutolikeConfig,
    Autoliker,
    ConfigStore,
    HistoryEntry,
    HistoryStore,
    decide,
    history_path,
    in_window,
)
from backend.badoo_api.features.likes import LikeCounter
from backend.badoo_api.features.models import Person
from backend.badoo_api.main import create_app
from tests.backend_fixtures import TEST_SESSION, TEST_TOKEN, FakeBadoo

ALWAYS = dict(hour_start=0, hour_end=24, min_photos=0)


def profile(**fields) -> Person:
    return Person(**{"id": "p", "name": "Teste", **fields})


def test_decide_applies_filters_ratio_and_liked_you():
    config = AutolikeConfig(age_min=25, age_max=35, min_photos=2, like_ratio=70)
    assert decide(config, profile(age=22), 3, 0.0) == ("pass", "idade")
    assert decide(config, profile(age=30), 1, 0.0) == ("pass", "fotos")
    assert decide(config, profile(age=30), 3, 0.5) == ("like", None)
    assert decide(config, profile(age=30), 3, 0.9) == ("pass", "ritmo humano")
    # Quem já curtiu ganha like mesmo fora dos filtros (padrão).
    assert decide(config, profile(age=50, liked_you=True), 0, 0.99)[0] == "like"
    skip = config.model_copy(update={"filtered_action": "skip", "liked_you_always": False})
    assert decide(skip, profile(age=50, liked_you=True), 3, 0.0) == ("skip", "idade")


def test_window_supports_overnight():
    day = AutolikeConfig(hour_start=9, hour_end=23)
    assert in_window(day, 9) and in_window(day, 22) and not in_window(day, 23)
    night = AutolikeConfig(hour_start=20, hour_end=2)
    assert in_window(night, 23) and in_window(night, 1) and not in_window(night, 12)


@pytest.mark.parametrize(
    "fields",
    [
        dict(delay_min=30, delay_max=10),
        dict(delay_min=1),
        dict(break_min=90, break_max=30),
        dict(hour_start=10, hour_end=10),
        dict(age_min=40, age_max=30),
    ],
)
def test_config_rejects_unsafe_or_inconsistent_values(fields):
    with pytest.raises(ValueError):
        AutolikeConfig(**fields)


async def wait_for(condition, timeout=5.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if await condition():
            return
        await asyncio.sleep(0.01)
    raise AssertionError("condição não atingida")


def make(tmp_path, fake=None):
    settings = Settings(access_token=TEST_TOKEN, session=TEST_SESSION, min_interval=0)
    client = BadooClient(settings, httpx.MockTransport(fake or FakeBadoo()))
    runner = Autoliker(
        client,
        LikeCounter(),
        ConfigStore(str(tmp_path / "auto.json")),
        HistoryStore(str(tmp_path / "auto-history.jsonl")),
    )
    runner.scale = 0
    return client, runner


def test_runner_likes_then_waits_for_new_profiles(tmp_path):
    async def scenario():
        client, runner = make(tmp_path)
        runner.start()
        runner.update(AutolikeConfig(enabled=True, like_ratio=100, **ALWAYS))
        await wait_for(lambda: _likes(runner, 1))
        # A fixture devolve sempre o mesmo perfil: já visto, a fila fica vazia.
        await wait_for(lambda: _state(runner, "empty"))
        status = await runner.status()
        assert status.today.matches == 1 and status.recent[0].action == "like"
        assert (await runner.likes.status())["used_today"] == 1
        liked = runner.history.page("likes", 10, 0)
        assert liked.total == 1 and liked.matches == 1
        assert liked.items[0].person_id == "fixture-encounter"
        assert liked.items[0].name == "Encontro de teste" and liked.items[0].age == 30
        await runner.stop()
        await client.close()

    asyncio.run(scenario())
    # A configuração e o histórico ficaram salvos para o próximo processo.
    assert ConfigStore(str(tmp_path / "auto.json")).load().enabled
    reloaded = HistoryStore(str(tmp_path / "auto-history.jsonl"))
    assert [e.person_id for e in reloaded.entries] == ["fixture-encounter"]


def test_history_filters_paginates_and_persists(tmp_path):
    path = history_path(str(tmp_path / "autolike.json"))
    assert path.endswith("autolike-history.jsonl") and history_path("") == ""
    store = HistoryStore(path)
    for index in range(5):
        store.add(
            HistoryEntry(
                at=index,
                person_id=f"p{index}",
                name="Ana" if index % 2 else "Bia",
                action="like" if index < 4 else "pass",
                match=index == 3,
            )
        )
    likes = store.page("likes", 2, 0)
    # Mais recente primeiro; a contagem geral não depende do filtro.
    assert [e.person_id for e in likes.items] == ["p3", "p2"]
    assert (likes.total, likes.next_offset) == (4, 2)
    assert (likes.likes, likes.passes, likes.matches) == (4, 1, 1)
    assert [e.person_id for e in store.page("matches", 10, 0).items] == ["p3"]
    assert [e.person_id for e in store.page("passes", 10, 0).items] == ["p4"]
    assert [e.person_id for e in store.page("all", 10, 0, "ana").items] == ["p3", "p1"]
    with open(path, "a", encoding="utf-8") as handle:
        handle.write("linha corrompida\n")
    assert len(HistoryStore(path).entries) == 5


def test_runner_halts_when_badoo_pauses_the_client(tmp_path):
    async def scenario():
        client, runner = make(tmp_path)
        client.paused = ApiError("BADOO_ACTION_REQUIRED", "Captcha.", 503)
        runner.start()
        runner.update(AutolikeConfig(enabled=True, **ALWAYS))
        await wait_for(lambda: _state(runner, "halted"))
        assert runner.halted_reason == "BADOO_ACTION_REQUIRED"
        assert not runner.config.enabled
        await runner.stop()
        await client.close()

    asyncio.run(scenario())


def test_runner_stops_for_the_day_at_reserve(tmp_path):
    fake = FakeBadoo()

    async def scenario():
        client, runner = make(tmp_path, fake)
        await runner.likes.server_quota(3)  # Badoo: restam 3, reserva é 5.
        runner.start()
        runner.update(AutolikeConfig(enabled=True, reserve=5, **ALWAYS))
        await wait_for(lambda: _state(runner, "done_today"))
        await runner.stop()
        await client.close()

    asyncio.run(scenario())
    assert not any(command == "SERVER_ENCOUNTERS_VOTE" for command, _ in fake.calls)


def test_api_reads_and_saves_config(tmp_path):
    settings = Settings(
        access_token=TEST_TOKEN,
        session=TEST_SESSION,
        min_interval=0,
        autolike_path=str(tmp_path / "auto.json"),
    )
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        view = client.get("/api/v1/autolike").json()
        assert view["config"]["enabled"] is False and view["status"]["state"] == "off"
        bad = client.put("/api/v1/autolike", json={**view["config"], "delay_min": 2})
        assert bad.status_code == 422
        saved = client.put(
            "/api/v1/autolike", json={**view["config"], "daily_limit": 10, "hour_start": 8}
        ).json()
        assert saved["config"]["daily_limit"] == 10
        assert client.get("/api/v1/autolike").json()["config"]["hour_start"] == 8
        history = client.get("/api/v1/autolike/history?kind=matches").json()
        assert history["items"] == [] and history["total"] == 0
        assert client.get("/api/v1/autolike/history?kind=x").status_code == 422
    assert ConfigStore(str(tmp_path / "auto.json")).load().daily_limit == 10


async def _likes(runner, count):
    return (await runner.today()).likes >= count


async def _state(runner, state):
    return runner.state == state
