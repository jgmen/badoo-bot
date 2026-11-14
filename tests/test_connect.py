import asyncio
import json
import stat
import sys
from types import SimpleNamespace
from unittest.mock import AsyncMock

from dotenv import dotenv_values
import pytest

from backend.badoo_api import connect as connector
from backend.badoo_api.config import Settings
from backend.badoo_api.connect import (
    CapturedSession,
    ConnectError,
    login_succeeded,
    save_credentials,
    trusted_api_host,
)

COOKIE = "fake-cookie-used-only-by-tests"
USER_AGENT = "Chromium login test/1.0"


def captured():
    return CapturedSession(COOKIE, "usc1.badoo.com", USER_AGENT, "6.3000.0")


def success():
    return {
        "message_type": 6004,
        "body": [
            {
                "message_type": 17,
                "client_login_success": {"user_info": {"user_id": "fake-owner-id"}},
            }
        ],
    }


@pytest.mark.parametrize(
    "payload",
    [
        None,
        {},
        {"body": [None]},
        {"body": [{"message_type": 693, "user": {"user_id": "anonymous"}}]},
        {"body": [{"message_type": 17, "client_login_success": {}}]},
        {
            "body": [
                {
                    "message_type": 17,
                    "client_login_success": {"user_info": {"user_id": ""}},
                }
            ]
        },
    ],
)
def test_cookie_or_incomplete_envelope_does_not_prove_login(payload):
    assert not login_succeeded(payload)


def test_login_requires_valid_user_and_no_session_error():
    payload = success()
    assert login_succeeded(payload)
    payload["body"].append({"message_type": 124})
    assert not login_succeeded(payload)


@pytest.mark.parametrize(
    "url",
    [
        "http://badoo.com/mwebapi.phtml",
        "https://badoo.com.evil.invalid/mwebapi.phtml",
        "https://accounts.google.com/mwebapi.phtml",
        "https://usc1.badoo.com/profile",
        "https://user:password@badoo.com/mwebapi.phtml",
        "https://badoo.com:bad/mwebapi.phtml",
    ],
)
def test_only_trusted_api_responses_are_observed(url):
    assert trusted_api_host(url) is None


def test_saving_credentials_is_private_and_preserves_existing_settings(
    tmp_path, monkeypatch
):
    monkeypatch.delenv("APP_ACCESS_TOKEN", raising=False)
    destination = tmp_path / ".env"
    token = "existing-local-token-01234567890123456789"
    destination.write_text(
        f"# Configuração existente\nAPP_ACCESS_TOKEN={token}\nCUSTOM_OPTION='texto com espaço'\nBADOO_SESSION=old-session\n"
    )
    save_credentials(captured(), destination)
    values = dotenv_values(destination)
    assert values["APP_ACCESS_TOKEN"] == token
    assert values["BADOO_SESSION"] == COOKIE
    assert values["BADOO_HOST"] == "usc1.badoo.com"
    assert values["BADOO_UA"] == USER_AGENT
    assert values["BADOO_APP_VERSION"] == "6.3000.0"
    assert values["CUSTOM_OPTION"] == "texto com espaço"
    assert "# Configuração existente" in destination.read_text()
    assert stat.S_IMODE(destination.stat().st_mode) == 0o600
    assert not list(tmp_path.glob(".env.connect-*"))
    assert COOKIE not in repr(captured())


def test_first_connection_generates_operator_token_and_reconnect_keeps_it(
    tmp_path, monkeypatch
):
    monkeypatch.delenv("APP_ACCESS_TOKEN", raising=False)
    destination = tmp_path / ".env"
    save_credentials(captured(), destination)
    token = dotenv_values(destination)["APP_ACCESS_TOKEN"]
    assert len(token) >= 32
    save_credentials(captured(), destination)
    assert dotenv_values(destination)["APP_ACCESS_TOKEN"] == token


def test_failed_save_preserves_previous_credentials(tmp_path, monkeypatch):
    destination = tmp_path / ".env"
    destination.write_text("CUSTOM_OPTION=preserved\n")

    def fail(*args, **kwargs):
        raise OSError("Simulated write failure")

    monkeypatch.setattr(connector, "set_key", fail)
    with pytest.raises(OSError):
        save_credentials(captured(), destination)
    assert destination.read_text() == "CUSTOM_OPTION=preserved\n"
    assert not list(tmp_path.glob(".env.connect-*"))


def test_env_symlinks_are_not_overwritten(tmp_path):
    original = tmp_path / "original"
    original.write_text("leave-this-file-alone")
    link = tmp_path / ".env"
    link.symlink_to(original)
    with pytest.raises(ConnectError):
        save_credentials(captured(), link)
    assert original.read_text() == "leave-this-file-alone"


def test_backend_loads_captured_user_agent_and_session(tmp_path, monkeypatch):
    for key in (
        "APP_ACCESS_TOKEN",
        "BADOO_SESSION",
        "BADOO_HOST",
        "BADOO_UA",
        "BADOO_APP_VERSION",
    ):
        monkeypatch.delenv(key, raising=False)
    destination = tmp_path / ".env"
    save_credentials(captured(), destination)
    for key, value in dotenv_values(destination).items():
        monkeypatch.setenv(key, value)
    configuration = Settings.from_env()
    assert configuration.session == COOKIE
    assert configuration.host == "usc1.badoo.com"
    assert configuration.user_agent == USER_AGENT
    assert configuration.app_version == "6.3000.0"


def test_chromium_capture_waits_for_manual_login_and_ignores_anonymous_cookie(tmp_path):
    from playwright.async_api import async_playwright

    async def scenario():
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch(headless=True)
            context = await browser.new_context()
            try:

                async def route(request_route):
                    request = request_route.request
                    if "/mwebapi.phtml" in request.url:
                        data = request.post_data_json
                        is_authenticated = data.get("authenticated") is True
                        payload = (
                            success()
                            if is_authenticated
                            else {"body": [{"message_type": 124}]}
                        )
                        cookie = COOKIE if is_authenticated else "anonymous-cookie"
                        await request_route.fulfill(
                            status=200,
                            content_type="application/json",
                            body=json.dumps(payload),
                            headers={
                                "Set-Cookie": f"session={cookie}; Path=/; Domain=.badoo.com; Secure; HttpOnly; SameSite=Lax"
                            },
                        )
                    else:
                        await request_route.fulfill(
                            content_type="text/html",
                            body="""<!doctype html><button id="login">Login normal</button><script>
                        const query = authenticated => fetch('/mwebapi.phtml?SERVER_APP_STARTUP', {method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({message_type:2, authenticated, body:[{server_app_startup:{app_version:'6.3000.0'}}]})});
                        query(false); document.querySelector('#login').onclick = () => query(true);
                        </script>""",
                        )

                await context.route("**/*", route)
                task = asyncio.create_task(connector.capture_login(context, timeout=10))
                while not context.pages:
                    await asyncio.sleep(0.01)
                await context.pages[0].get_by_role(
                    "button", name="Login normal"
                ).wait_for()
                await asyncio.sleep(0.05)
                assert (
                    not task.done()
                ), "Anonymous session cookie must not close the login window"
                await context.pages[0].get_by_role(
                    "button", name="Login normal"
                ).click()
                result = await task
                assert result.session == COOKIE
                assert result.host == "badoo.com"
                assert result.app_version == "6.3000.0"
                assert result.user_agent
                save_credentials(result, tmp_path / ".env")
                assert dotenv_values(tmp_path / ".env")["BADOO_SESSION"] == COOKIE
            finally:
                await context.close()
                await browser.close()
                await asyncio.gather(task, return_exceptions=True)

    asyncio.run(scenario())


def test_connect_closes_its_window_after_saving_and_never_prints_secrets(
    tmp_path, monkeypatch, capsys
):
    import playwright.async_api

    context = SimpleNamespace(close=AsyncMock())
    launch = AsyncMock(return_value=context)
    browser_api = SimpleNamespace(
        chromium=SimpleNamespace(
            executable_path=sys.executable, launch_persistent_context=launch
        )
    )

    class Manager:
        async def __aenter__(self):
            return browser_api

        async def __aexit__(self, *args):
            pass

    monkeypatch.delenv("APP_ACCESS_TOKEN", raising=False)
    monkeypatch.setattr(playwright.async_api, "async_playwright", Manager)
    monkeypatch.setattr(
        connector, "PROFILE_PATH", tmp_path / "profile-parent" / "chromium"
    )
    monkeypatch.setattr(connector, "capture_login", AsyncMock(return_value=captured()))
    monkeypatch.setattr(
        connector,
        "save_credentials",
        lambda result: save_credentials(result, tmp_path / ".env"),
    )
    asyncio.run(connector.connect_automated())
    context.close.assert_awaited_once()
    assert launch.await_args.kwargs["headless"] is False
    assert stat.S_IMODE((tmp_path / "profile-parent").stat().st_mode) == 0o700
    values = dotenv_values(tmp_path / ".env")
    assert values["BADOO_SESSION"] == COOKIE
    output = capsys.readouterr()
    assert COOKIE not in output.out + output.err
    assert values["APP_ACCESS_TOKEN"] not in output.out + output.err


def test_closing_login_window_cancels_without_credentials():
    from playwright.async_api import async_playwright

    async def scenario():
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch(headless=True)
            context = await browser.new_context()
            await context.route(
                "**/*",
                lambda route: route.fulfill(
                    content_type="text/html", body="<h1>Login</h1>"
                ),
            )
            task = asyncio.create_task(connector.capture_login(context, timeout=10))
            while not context.pages:
                await asyncio.sleep(0.01)
            await context.pages[0].get_by_role("heading", name="Login").wait_for()
            await context.close()
            with pytest.raises(ConnectError, match="Janela fechada"):
                await task
            await browser.close()

    asyncio.run(scenario())
