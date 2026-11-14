import asyncio
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
from types import SimpleNamespace
from unittest.mock import AsyncMock

from dotenv import dotenv_values
import pytest

from backend.badoo_api import connect as connector
from backend.badoo_api.connect import CapturedSession, ConnectError
from backend.badoo_api.errors import ApiError


def test_installed_browser_prefers_chrome_then_chromium(monkeypatch):
    monkeypatch.setattr(
        shutil,
        "which",
        lambda name: "/usr/bin/chromium" if name == "chromium" else None,
    )
    assert connector.installed_browser() == "/usr/bin/chromium"
    monkeypatch.setattr(shutil, "which", lambda name: None)
    with pytest.raises(ConnectError, match="Instale"):
        connector.installed_browser()


def test_normal_browser_has_no_automation_or_debugging_flags(tmp_path, monkeypatch):
    process = SimpleNamespace(wait=AsyncMock(return_value=0), returncode=0)
    spawn = AsyncMock(return_value=process)
    monkeypatch.setattr(asyncio, "create_subprocess_exec", spawn)
    profile = tmp_path / "separate-profile"
    asyncio.run(connector.login_in_browser("/usr/bin/chromium", profile, 5))
    args = spawn.await_args.args
    assert args[0] == "/usr/bin/chromium"
    assert f"--user-data-dir={profile}" in args
    assert connector.LOGIN_URL in args
    assert not any(
        "automation" in arg
        or "remote-debugging" in arg
        or "no-sandbox" in arg
        or "user-agent" in arg
        for arg in args
    )


def test_browser_launch_failure_never_imports_or_saves(tmp_path, monkeypatch):
    process = SimpleNamespace(wait=AsyncMock(return_value=1), returncode=1)
    monkeypatch.setattr(
        asyncio, "create_subprocess_exec", AsyncMock(return_value=process)
    )
    with pytest.raises(ConnectError, match="erro"):
        asyncio.run(connector.login_in_browser("/usr/bin/chromium", tmp_path, 5))


def test_regional_host_comes_only_from_badoo_history(tmp_path):
    history = tmp_path / "Default" / "History"
    history.parent.mkdir()
    with sqlite3.connect(history) as database:
        database.execute("CREATE TABLE urls (url TEXT, last_visit_time INTEGER)")
        database.executemany(
            "INSERT INTO urls VALUES (?, ?)",
            [
                ("https://usc1.badoo.com/en-us/own-profile", 1),
                ("https://badoo.com.evil.invalid/profile", 2),
                ("https://accounts.google.com/", 3),
            ],
        )
    assert connector.session_host(tmp_path) == "usc1.badoo.com"


def test_normal_flow_saves_only_after_window_closed_and_session_validated(
    tmp_path, monkeypatch, capsys
):
    captured = CapturedSession(
        "test-normal-session", "usc1.badoo.com", "Test browser/1.0", "6.3000.0"
    )
    steps = []

    async def login(executable, profile, timeout):
        steps.append("closed")

    async def read(executable, profile):
        assert steps == ["closed"]
        steps.append("validated")
        return captured

    original_save = connector.save_credentials

    def save(value):
        assert steps == ["closed", "validated"]
        original_save(value, tmp_path / ".env")
        steps.append("saved")

    monkeypatch.delenv("APP_ACCESS_TOKEN", raising=False)
    monkeypatch.setattr(connector, "installed_browser", lambda: "/usr/bin/chromium")
    monkeypatch.setattr(
        connector, "MANUAL_PROFILE_PATH", tmp_path / "profiles" / "browser"
    )
    monkeypatch.setattr(connector, "login_in_browser", login)
    monkeypatch.setattr(connector, "import_browser_session", read)
    monkeypatch.setattr(connector, "save_credentials", save)
    asyncio.run(connector.connect())
    assert steps == ["closed", "validated", "saved"]
    assert dotenv_values(tmp_path / ".env")["BADOO_SESSION"] == "test-normal-session"
    assert "test-normal-session" not in capsys.readouterr().out


@pytest.mark.parametrize("authenticated", [True, False])
@pytest.mark.parametrize("native_keyring", [False, True])
def test_profile_import_reads_cookies_and_validates_session_without_google(
    tmp_path, monkeypatch, authenticated, native_keyring
):
    from playwright.async_api import async_playwright

    executable = shutil.which("chromium") or shutil.which("google-chrome")
    if not executable:
        pytest.skip("A normal Chrome/Chromium installation is required")
    cookie = "test-persisted:browser-session"
    profile = tmp_path / "browser"
    calls = []

    class FakeClient:
        def __init__(self, configuration):
            assert configuration.session == cookie
            assert configuration.host == "usc1.badoo.com"
            self.host = configuration.host
            self.session = "test-validated-rotated-session"

        async def own_id(self):
            calls.append("validate")
            if not authenticated:
                raise ApiError("BADOO_SESSION_EXPIRED", "Sessão inválida.", 503)
            return "test-owner"

        async def close(self):
            calls.append("close")

    monkeypatch.setattr(connector, "BadooClient", FakeClient)
    monkeypatch.setattr(connector, "ENV_PATH", tmp_path / ".env")
    monkeypatch.setattr(connector, "session_host", lambda path: "usc1.badoo.com")

    async def scenario():
        async with async_playwright() as playwright:
            context = await playwright.chromium.launch_persistent_context(
                str(profile),
                executable_path=executable,
                headless=True,
                ignore_default_args=(
                    ["--password-store=basic", "--use-mock-keychain"]
                    if native_keyring
                    else []
                ),
            )
            await context.add_cookies(
                [
                    {
                        "name": "session",
                        "value": cookie,
                        "domain": ".badoo.com",
                        "path": "/",
                        "httpOnly": True,
                        "secure": True,
                        "expires": 2000000000,
                    }
                ]
            )
            await context.close()
        cookie_file = profile / "Default" / "Cookies"
        state_file = profile / "Local State"
        cookie_hash = hashlib.sha256(cookie_file.read_bytes()).digest()
        state_hash = hashlib.sha256(state_file.read_bytes()).digest()
        if authenticated:
            captured = await connector.import_browser_session(executable, profile)
            assert captured.session == "test-validated-rotated-session"
        else:
            with pytest.raises(ConnectError, match="não foi salva"):
                await connector.import_browser_session(executable, profile)
        assert calls == ["validate", "close"]
        assert hashlib.sha256(cookie_file.read_bytes()).digest() == cookie_hash
        assert hashlib.sha256(state_file.read_bytes()).digest() == state_hash
        assert not (tmp_path / ".env").exists()

    asyncio.run(scenario())


def test_snapshot_copies_only_badoo_cookies_and_encryption_metadata(tmp_path):
    profile = tmp_path / "source"
    (profile / "Default").mkdir(parents=True)
    cookies = profile / "Default" / "Cookies"
    with sqlite3.connect(cookies) as database:
        database.execute(
            "CREATE TABLE cookies (host_key TEXT, name TEXT, encrypted_value BLOB)"
        )
        database.executemany(
            "INSERT INTO cookies VALUES (?, ?, ?)",
            [
                (".badoo.com", "session", b"encrypted-test-cookie"),
                (".google.com", "other-cookie", b"unrelated-encrypted-cookie"),
            ],
        )
    state = {
        "os_crypt": {"portal": {"token": "test-portal-metadata"}},
        "unrelated": "do-not-copy",
    }
    (profile / "Local State").write_text(json.dumps(state))
    original = cookies.read_bytes()
    destination = tmp_path / "copy"
    connector.snapshot_cookies(profile, destination)
    assert cookies.read_bytes() == original
    with sqlite3.connect(destination / "Default" / "Cookies") as database:
        assert database.execute("SELECT host_key FROM cookies").fetchall() == [
            (".badoo.com",)
        ]
    assert json.loads((destination / "Local State").read_text()) == {
        "os_crypt": state["os_crypt"]
    }


def test_latest_app_host_wins_over_oauth_redirect_host(tmp_path):
    history = tmp_path / "Default" / "History"
    history.parent.mkdir()
    with sqlite3.connect(history) as database:
        database.execute("CREATE TABLE urls (url TEXT, last_visit_time INTEGER)")
        database.executemany(
            "INSERT INTO urls VALUES (?, ?)",
            [
                ("https://us1.badoo.com/google/authorize.phtml", 1),
                ("https://badoo.com/en-us/connections", 2),
            ],
        )
    assert connector.session_host(tmp_path) == "badoo.com"
