"""Contador diário de likes (o Badoo deixou de informar a cota nos encontros)."""

import asyncio

import httpx
import pytest
from fastapi.testclient import TestClient
from redis import asyncio as aioredis

from backend.badoo_api.config import Settings
from backend.badoo_api.features.likes import DEFAULT_LIMIT, LikeCounter
from backend.badoo_api.main import create_app
from tests.backend_fixtures import TEST_SESSION, TEST_TOKEN, FakeBadoo


@pytest.fixture(params=["memory", "redis"])
def counter(request):
    if request.param == "memory":
        return lambda: LikeCounter()
    url = request.getfixturevalue("redis_url")

    def make():
        redis = aioredis.from_url(url, decode_responses=True)
        asyncio.run(redis.flushdb())
        return LikeCounter(aioredis.from_url(url, decode_responses=True))

    return make


def test_estimates_then_learns_limit_when_badoo_refuses(counter):
    async def scenario(likes):
        status = await likes.status()
        assert status["used_today"] == 0 and status["remaining"] == DEFAULT_LIMIT
        assert status["source"] == "estimated" and not status["reached"]
        for _ in range(3):
            await likes.record_like()
        assert (await likes.status())["remaining"] == DEFAULT_LIMIT - 3
        # O Badoo recusou por cota: o limite real é o que foi usado hoje.
        await likes.mark_reached()
        status = await likes.status()
        assert status == {**status, "remaining": 0, "reached": True, "limit": 3}
        assert status["source"] == "badoo"
        # Um like aceito depois (cota renovada) tira o bloqueio.
        await likes.record_like()
        status = await likes.status()
        assert not status["reached"] and status["source"] == "learned"

    asyncio.run(scenario(counter()))


def test_server_quota_wins_and_counts_down(counter):
    async def scenario(likes):
        await likes.record_like()
        await likes.server_quota(None)
        assert (await likes.status())["source"] == "estimated"
        await likes.server_quota(20)
        status = await likes.status()
        assert status["remaining"] == 20 and status["limit"] == 21
        assert status["source"] == "badoo"
        await likes.record_like()
        assert (await likes.status())["remaining"] == 19

    asyncio.run(scenario(counter()))


def test_new_day_resets_usage(counter, monkeypatch):
    async def scenario(likes):
        await likes.record_like()
        await likes.mark_reached()
        monkeypatch.setattr(likes, "today", lambda: "2099-01-01")
        status = await likes.status()
        assert status["used_today"] == 0 and not status["reached"]
        assert status["remaining"] == 1 and status["source"] == "learned"

    asyncio.run(scenario(counter()))


def test_vote_route_returns_counter():
    settings = Settings(access_token=TEST_TOKEN, session=TEST_SESSION, min_interval=0)
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        assert client.get("/api/v1/likes-quota").json()["used_today"] == 0
        # A fixture devolve quota nos encontros (12) e no voto (11).
        page = client.get("/api/v1/encounters").json()
        assert page["likes_remaining"] == 12
        vote = client.post(
            "/api/v1/encounters/vote",
            json={"person_id": "fixture-encounter", "vote": "like"},
        ).json()
        assert vote["result"] == "match"
        assert vote["likes"]["used_today"] == 1
        assert vote["likes"]["remaining"] == 11
        assert vote["likes"]["source"] == "badoo"
        assert client.get("/api/v1/likes-quota").json() == vote["likes"]
