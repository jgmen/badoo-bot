"""Login manual em um Chromium isolado; salva a sessão no .env local."""

import argparse
import asyncio
import io
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import sqlite3
import stat
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from dotenv import dotenv_values, set_key

from .config import Settings
from .badoo.client import BadooClient
from .errors import ApiError

ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = ROOT / ".env"
PROFILE_PATH = ROOT / ".config" / "badoo_bot" / "connect-chromium"
MANUAL_PROFILE_PATH = ROOT / ".config" / "badoo_bot" / "manual-chromium"
LOGIN_URL = "https://badoo.com/en-us/own-profile"


class ConnectError(Exception):
    """Erro seguro para exibição no terminal, sem conteúdo da sessão."""


@dataclass(frozen=True)
class CapturedSession:
    session: str = field(repr=False)
    host: str
    user_agent: str
    app_version: str | None = None

    def __post_init__(self):
        Settings(session=self.session, host=self.host)
        if not self.session:
            raise ValueError("A sessão não pode estar vazia.")
        if (
            not self.user_agent
            or len(self.user_agent) > 1024
            or any(ord(char) < 32 for char in self.user_agent)
        ):
            raise ValueError("User-Agent inválido.")
        if self.app_version is not None and not re.fullmatch(
            r"\d+(?:\.\d+){1,4}", self.app_version
        ):
            raise ValueError("Versão do aplicativo inválida.")


def trusted_api_host(url: str) -> str | None:
    try:
        parsed = urlsplit(url)
        host = parsed.hostname or ""
        if (
            parsed.scheme != "https"
            or parsed.username
            or parsed.password
            or parsed.port not in (None, 443)
        ):
            return None
        if parsed.path != "/mwebapi.phtml":
            return None
        Settings(host=host)
        return host
    except ValueError:
        return None


def login_succeeded(data: object) -> bool:
    """Um cookie anônimo não basta: exige CLIENT_LOGIN_SUCCESS com usuário."""
    if not isinstance(data, dict) or not isinstance(data.get("body"), list):
        return False
    bodies = data["body"]
    if data.get("message_type") in (1, 124) or not all(
        isinstance(body, dict) for body in bodies
    ):
        return False
    if any(
        body.get("message_type") in (1, 124, 176) or body.get("server_error_message")
        for body in bodies
    ):
        return False
    for body in bodies:
        login = body.get("client_login_success")
        if body.get("message_type") == 17 and isinstance(login, dict):
            user = login.get("user_info")
            if (
                isinstance(user, dict)
                and isinstance(user.get("user_id"), str)
                and user["user_id"]
                and not user.get("is_deleted")
            ):
                return True
    return False


def save_credentials(captured: CapturedSession, env_path: Path = ENV_PATH):
    """Atualiza todas as chaves em uma substituição atômica, com modo 0600."""
    env_path = Path(env_path)
    if env_path.is_symlink() or (env_path.exists() and not env_path.is_file()):
        raise ConnectError("O arquivo .env precisa ser um arquivo local regular.")
    original = env_path.read_text(encoding="utf-8") if env_path.exists() else ""
    existing = dotenv_values(stream=io.StringIO(original), interpolate=False)
    token = (
        os.environ.get("APP_ACCESS_TOKEN")
        or existing.get("APP_ACCESS_TOKEN")
        or secrets.token_urlsafe(32)
    )
    try:
        Settings(access_token=token, session=captured.session, host=captured.host)
    except ValueError:
        raise ConnectError(
            "APP_ACCESS_TOKEN inválido. Use uma chave de pelo menos 32 caracteres."
        ) from None
    updates = {
        "APP_ACCESS_TOKEN": token,
        "BADOO_SESSION": captured.session,
        "BADOO_HOST": captured.host,
        "BADOO_UA": captured.user_agent,
    }
    if captured.app_version:
        updates["BADOO_APP_VERSION"] = captured.app_version
    elif not existing.get("BADOO_APP_VERSION"):
        updates["BADOO_APP_VERSION"] = Settings().app_version

    fd, filename = tempfile.mkstemp(prefix=".env.connect-", dir=env_path.parent)
    temporary = Path(filename)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(original)
        for key, value in updates.items():
            set_key(temporary, key, value, quote_mode="always")
        os.chmod(temporary, stat.S_IRUSR | stat.S_IWUSR)
        with temporary.open("rb") as stream:
            os.fsync(stream.fileno())
        os.replace(temporary, env_path)
    finally:
        temporary.unlink(missing_ok=True)


async def capture_login(context, *, timeout: float = 900) -> CapturedSession:
    """Observa apenas o tráfego produzido pelo login normal feito pelo usuário."""
    from playwright.async_api import Error as PlaywrightError

    loop = asyncio.get_running_loop()
    result = loop.create_future()
    closed = asyncio.Event()
    pending: set[asyncio.Task] = set()

    async def inspect_response(response):
        host = trusted_api_host(response.url)
        if result.done() or not host or response.status != 200:
            return
        try:
            raw = await response.body()
            if len(raw) > 4_000_000 or not login_succeeded(json.loads(raw)):
                return
            cookies = await context.cookies([response.url])
            cookie = next(
                (
                    item
                    for item in cookies
                    if item["name"] == "session"
                    and item.get("value")
                    and item.get("secure")
                    and item.get("httpOnly")
                    and (item.get("expires", -1) == -1 or item["expires"] > time.time())
                ),
                None,
            )
            if not cookie:
                return
            request = response.request
            request_data = request.post_data_json
            if (
                not isinstance(request_data, dict)
                or request_data.get("message_type") != 2
            ):
                return
            user_agent = request.headers.get("user-agent", "")
            app_version = None
            try:
                if isinstance(request_data, dict):
                    for body in request_data.get("body", []):
                        startup = body.get("server_app_startup", {})
                        version = startup.get("app_version")
                        if isinstance(version, str) and re.fullmatch(
                            r"\d+(?:\.\d+){1,4}", version
                        ):
                            app_version = version
            except (ValueError, TypeError, AttributeError, PlaywrightError):
                pass
            captured = CapturedSession(cookie["value"], host, user_agent, app_version)
            if not result.done():
                result.set_result(captured)
        except (ValueError, TypeError, KeyError, PlaywrightError):
            # Respostas de login intermediárias e janelas fechadas são esperadas.
            return

    def on_response(response):
        task = asyncio.create_task(inspect_response(response))
        pending.add(task)
        task.add_done_callback(pending.discard)

    def on_close(*_):
        closed.set()

    context.on("response", on_response)
    context.on("close", on_close)
    close_waiter = asyncio.create_task(closed.wait())
    deadline = loop.time() + timeout
    try:
        page = context.pages[0] if context.pages else await context.new_page()
        try:
            await page.goto(
                LOGIN_URL,
                wait_until="domcontentloaded",
                timeout=min(60000, timeout * 1000),
            )
        except PlaywrightError:
            if closed.is_set():
                raise ConnectError(
                    "Janela fechada. As credenciais anteriores foram preservadas."
                ) from None
            print(
                "A navegação inicial não terminou. Continue o login na janela aberta."
            )
        done, _ = await asyncio.wait(
            {result, close_waiter},
            timeout=max(0, deadline - loop.time()),
            return_when=asyncio.FIRST_COMPLETED,
        )
        if result in done:
            return result.result()
        if closed.is_set():
            raise ConnectError(
                "Janela fechada. As credenciais anteriores foram preservadas."
            )
        raise ConnectError("Tempo de login esgotado. Execute make connect novamente.")
    finally:
        context.remove_listener("response", on_response)
        context.remove_listener("close", on_close)
        result.cancel()
        close_waiter.cancel()
        tasks = tuple(pending)
        for task in tasks:
            task.cancel()
        await asyncio.gather(close_waiter, *tasks, return_exceptions=True)


async def connect_automated(timeout: float = 900):
    try:
        from playwright.async_api import Error as PlaywrightError, async_playwright
    except ImportError:
        raise ConnectError(
            "Instale as dependências: python -m pip install -r requirements-dev.txt"
        ) from None

    PROFILE_PATH.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(PROFILE_PATH.parent, 0o700)
    PROFILE_PATH.mkdir(exist_ok=True, mode=0o700)
    os.chmod(PROFILE_PATH, 0o700)
    async with async_playwright() as playwright:
        if not Path(playwright.chromium.executable_path).is_file():
            print("Instalando Chromium para o primeiro login…")
            subprocess.run(
                [sys.executable, "-m", "playwright", "install", "chromium"], check=True
            )
        try:
            context = await playwright.chromium.launch_persistent_context(
                str(PROFILE_PATH),
                headless=False,
                viewport={"width": 1100, "height": 850},
                locale="pt-BR",
            )
        except PlaywrightError:
            raise ConnectError(
                "Não foi possível abrir o Chromium. Confira o ambiente gráfico e feche outra execução de make connect."
            ) from None
        try:
            print(
                "Faça login normalmente no Chromium. Conclua qualquer confirmação solicitada pelo Badoo."
            )
            print(
                "Quando a sessão estiver autenticada, a janela fechará e a configuração será salva automaticamente."
            )
            captured = await capture_login(context, timeout=timeout)
            save_credentials(captured)
        except PlaywrightError:
            raise ConnectError(
                "A janela de login foi encerrada antes de concluir a conexão."
            ) from None
        finally:
            try:
                await context.close()
            except PlaywrightError:
                pass
    print("Conectado. Sessão salva em .env com acesso restrito ao seu usuário.")
    print("A chave de acesso ao frontend está em APP_ACCESS_TOKEN no .env.")
    print("Inicie ou reinicie o backend com make api. A interface abre com make run.")


def installed_browser() -> str:
    for name in (
        "google-chrome-stable",
        "google-chrome",
        "chromium",
        "chromium-browser",
    ):
        executable = shutil.which(name)
        if executable:
            return executable
    raise ConnectError(
        "Instale Google Chrome ou Chromium no sistema para fazer login normalmente."
    )


def private_profile(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    path.mkdir(exist_ok=True, mode=0o700)
    os.chmod(path.parent, 0o700)
    os.chmod(path, 0o700)


def session_host(profile: Path) -> str:
    """Lê somente o host de páginas Badoo visitadas no perfil exclusivo."""
    history = profile / "Default" / "History"
    if history.is_file():
        try:
            with sqlite3.connect(
                history.resolve().as_uri() + "?mode=ro", uri=True
            ) as database:
                rows = database.execute(
                    "SELECT url FROM urls WHERE url LIKE 'https://%.badoo.com/%' OR url LIKE 'https://badoo.com/%' ORDER BY last_visit_time DESC LIMIT 100"
                )
                for (url,) in rows:
                    parsed = urlsplit(url)
                    host = parsed.hostname or ""
                    if any(
                        part in parsed.path.lower()
                        for part in (
                            "authorize",
                            "/google/",
                            "/facebook/",
                            "/external/",
                            "/cb.html",
                        )
                    ):
                        continue
                    if host == "www.badoo.com":
                        host = "badoo.com"
                    try:
                        Settings(host=host)
                    except ValueError:
                        continue
                    return host
        except (sqlite3.Error, ValueError):
            pass
    values = dotenv_values(ENV_PATH) if ENV_PATH.is_file() else {}
    host = os.environ.get("BADOO_HOST") or values.get("BADOO_HOST") or Settings().host
    try:
        Settings(host=host)
    except ValueError:
        raise ConnectError("BADOO_HOST inválido na configuração local.") from None
    return host


async def login_in_browser(executable: str, profile: Path, timeout: float):
    """O login ocorre no navegador comum, sem Playwright ou porta de depuração."""
    process = await asyncio.create_subprocess_exec(
        executable,
        f"--user-data-dir={profile}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-background-mode",
        "--new-window",
        LOGIN_URL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        try:
            code = await asyncio.wait_for(process.wait(), timeout)
        except asyncio.TimeoutError:
            raise ConnectError(
                "Tempo de login esgotado. Execute make connect novamente."
            ) from None
        if code:
            raise ConnectError(
                "O navegador não iniciou ou encerrou com erro. Feche outra execução de make connect e tente novamente."
            )
    finally:
        if process.returncode is None:
            try:
                process.terminate()
                await asyncio.wait_for(process.wait(), 5)
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
            except ProcessLookupError:
                pass


def snapshot_cookies(profile: Path, destination: Path):
    """Copia somente cookies Badoo e metadados de criptografia; origem só de leitura."""
    source = next(
        (
            profile / relative
            for relative in ("Default/Network/Cookies", "Default/Cookies")
            if (profile / relative).is_file()
        ),
        None,
    )
    if source is None:
        raise ConnectError(
            "Não encontrei o banco de cookies no perfil de conexão. Faça login com make connect."
        )
    default = destination / "Default"
    default.mkdir(parents=True, exist_ok=True, mode=0o700)
    relative = source.relative_to(profile)
    target = destination / relative
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        with (
            sqlite3.connect(
                source.resolve().as_uri() + "?mode=ro", uri=True
            ) as original,
            sqlite3.connect(target) as copied,
        ):
            original.backup(copied)
            copied.execute(
                "DELETE FROM cookies WHERE host_key != 'badoo.com' AND host_key NOT LIKE '%.badoo.com'"
            )
            copied.commit()
            copied.execute("VACUUM")
            count = copied.execute(
                "SELECT count(*) FROM cookies WHERE name = 'session'"
            ).fetchone()[0]
        os.chmod(target, 0o600)
        if not count:
            raise ConnectError(
                "O perfil não contém mais o cookie da sessão Badoo. Execute make connect, entre no Badoo e feche a janela novamente. O perfil original será preservado pela nova importação."
            )
        state_path = profile / "Local State"
        if state_path.is_file():
            state = json.loads(state_path.read_text(encoding="utf-8"))
            target_state = destination / "Local State"
            target_state.write_text(
                json.dumps({"os_crypt": state.get("os_crypt", {})}), encoding="utf-8"
            )
            os.chmod(target_state, 0o600)
    except (sqlite3.Error, ValueError):
        raise ConnectError(
            "Não foi possível criar uma cópia de leitura da sessão. O perfil original foi preservado."
        ) from None


async def import_browser_session(executable: str, profile: Path) -> CapturedSession:
    """Abre o perfil já fechado apenas para ler o cookie; não navega no Google."""
    from playwright.async_api import Error as PlaywrightError, async_playwright

    host = session_host(profile)
    try:
        with tempfile.TemporaryDirectory(prefix="badoo-cookie-import-") as directory:
            snapshot = Path(directory)
            snapshot_cookies(profile, snapshot)
            async with async_playwright() as playwright:
                context = await playwright.chromium.launch_persistent_context(
                    str(snapshot),
                    executable_path=executable,
                    headless=True,
                    # Preserva o chaveiro nativo usado durante o login normal.
                    ignore_default_args=[
                        "--password-store=basic",
                        "--use-mock-keychain",
                    ],
                )
                try:
                    cookies = await context.cookies([f"https://{host}/mwebapi.phtml"])
                finally:
                    await context.close()
    except PlaywrightError:
        raise ConnectError(
            "Não foi possível abrir a cópia da sessão. Confira o acesso ao chaveiro do sistema. O perfil original foi preservado."
        ) from None
    cookie = next(
        (
            item
            for item in cookies
            if item["name"] == "session"
            and item.get("value")
            and item.get("secure")
            and item.get("httpOnly")
            and (item.get("expires", -1) == -1 or item["expires"] > time.time())
        ),
        None,
    )
    if not cookie:
        raise ConnectError(
            "O cookie existe no perfil, mas não pôde ser lido como uma sessão válida. Confira se o chaveiro do sistema está desbloqueado. O perfil original foi preservado."
        )
    values = dotenv_values(ENV_PATH) if ENV_PATH.is_file() else {}
    try:
        configuration = Settings(
            session=cookie["value"],
            host=host,
            app_version=os.environ.get("BADOO_APP_VERSION")
            or values.get("BADOO_APP_VERSION")
            or Settings().app_version,
        )
    except ValueError:
        raise ConnectError(
            "O cookie foi lido, mas a validação local recusou seu formato. O perfil foi preservado; refazer o login não resolve essa falha de importação."
        ) from None
    client = BadooClient(configuration)
    try:
        await client.own_id()
        captured = CapturedSession(
            client.session,
            client.host,
            configuration.user_agent,
            configuration.app_version,
        )
    except ApiError as error:
        raise ConnectError("A sessão não foi salva: " + error.message) from None
    finally:
        await client.close()
    return captured


async def connect(timeout: float = 900):
    try:
        import playwright.async_api  # noqa: F401
    except ImportError:
        raise ConnectError(
            "Instale as dependências: python -m pip install -r requirements-dev.txt"
        ) from None
    executable = installed_browser()
    private_profile(MANUAL_PROFILE_PATH)
    print("Abrindo seu navegador instalado, com um perfil separado para esta conexão.")
    print(
        "Faça login normalmente. Depois de entrar no Badoo, feche todas as janelas desse perfil."
    )
    print(
        "O script continuará sozinho para validar e salvar a sessão. Seu navegador pessoal não será alterado."
    )
    await login_in_browser(executable, MANUAL_PROFILE_PATH, timeout)
    captured = await import_browser_session(executable, MANUAL_PROFILE_PATH)
    save_credentials(captured)
    print("Conectado. Sessão validada e salva no .env com acesso restrito.")
    print(
        "Inicie ou reinicie o backend com make api. A chave do frontend está em APP_ACCESS_TOKEN no .env."
    )


def main():
    parser = argparse.ArgumentParser(
        description="Abre Chrome/Chromium normalmente, importa e valida a sessão após você fechar a janela."
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=900,
        help="Tempo máximo para login em segundos (padrão: 900).",
    )
    parser.add_argument(
        "--mode",
        choices=("browser", "automated"),
        default="browser",
        help="browser: login normal (padrão); automated: fluxo anterior com Playwright, sujeito a bloqueio do provedor.",
    )
    args = parser.parse_args()
    if not 1 <= args.timeout <= 3600:
        parser.error("--timeout deve ficar entre 1 e 3600 segundos")
    try:
        asyncio.run(
            connect(args.timeout)
            if args.mode == "browser"
            else connect_automated(args.timeout)
        )
    except KeyboardInterrupt:
        print("Conexão cancelada.")
        return 1
    except ConnectError as error:
        print(str(error), file=sys.stderr)
        return 1
    except (OSError, subprocess.CalledProcessError):
        print(
            "Não foi possível concluir a conexão ou salvar a configuração local. Confira as permissões e dependências.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
