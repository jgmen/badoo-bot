"""Servidor de teste local: jamais acessa a rede Badoo. Não usar em produção."""

import httpx

from backend.badoo_api.config import Settings
from backend.badoo_api.main import create_app
from tests.backend_fixtures import FakeBadoo, TEST_SESSION, TEST_TOKEN


def create_fixture_app():
    return create_app(
        Settings(access_token=TEST_TOKEN, session=TEST_SESSION, min_interval=0),
        httpx.MockTransport(FakeBadoo()),
    )


def create_agent_fixture_app():
    """Com Redis e CODEX_HOME de teste (variáveis TEST_REDIS_URL/TEST_CODEX_HOME)."""
    import os

    return create_app(
        Settings(
            access_token=TEST_TOKEN,
            session=TEST_SESSION,
            min_interval=0,
            redis_url=os.environ["TEST_REDIS_URL"],
            codex_home=os.environ["TEST_CODEX_HOME"],
            photos_dir=os.environ.get("TEST_PHOTOS_DIR", ""),
        ),
        httpx.MockTransport(FakeBadoo()),
    )
