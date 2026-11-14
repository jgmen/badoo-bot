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
