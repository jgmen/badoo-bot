"""Ponte com o ``codex app-server`` (JSON-RPC por stdio) para usar o ChatGPT.

O Codex CLI é o cliente oficial da OpenAI que aceita "Sign in with ChatGPT":
o login acontece no navegador (OAuth) e as chamadas usam o plano da conta.
Este módulo só fala o protocolo do app-server; não guarda nem lê tokens.

O projeto usa um ``CODEX_HOME`` próprio (padrão ``.config/codex-agent``), para
que o login do agente fique separado do Codex pessoal do usuário e para não
herdar MCPs, plugins e configurações dele.

Protocolo conferido com ``codex app-server generate-json-schema`` (codex-cli
0.166.0, 2026-11-17): ``account/read``, ``account/login/start`` (type chatgpt →
authUrl), ``account/login/completed``, ``account/logout``, ``model/list``,
``thread/start``, ``turn/start`` (outputSchema, localImage), ``item/completed``
e ``turn/completed``.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any, Callable

log = logging.getLogger("codex_app")
ROOT = Path(__file__).resolve().parents[2]
DEFAULT_HOME = ROOT / ".config" / "codex-agent"
CLIENT_INFO = {"name": "badoo_bot", "title": "Badoo Bot", "version": "0.1.0"}
# Linhas do app-server podem trazer listas grandes de modelos.
LINE_LIMIT = 16 * 1024 * 1024


class CodexError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def codex_binary(name: str = "codex") -> str | None:
    return shutil.which(name)


def codex_home(value: str | os.PathLike | None = None) -> Path:
    home = Path(value) if value else DEFAULT_HOME
    home.mkdir(parents=True, exist_ok=True, mode=0o700)
    return home


def strict_schema(schema: Any) -> Any:
    """Completa o JSON schema para o modo estrito do structured output.

    Objetos ganham ``additionalProperties: false`` e todas as propriedades
    obrigatórias, como o modo estrito exige.
    """
    if isinstance(schema, list):
        return [strict_schema(item) for item in schema]
    if not isinstance(schema, dict):
        return schema
    result = {key: strict_schema(value) for key, value in schema.items()}
    if result.get("type") == "object" and isinstance(result.get("properties"), dict):
        result["additionalProperties"] = False
        result["required"] = list(result["properties"])
    return result


class CodexAppServer:
    """Um processo ``codex app-server`` com requisições concorrentes por id."""

    def __init__(
        self,
        home: str | os.PathLike | None = None,
        binary: str = "codex",
        spawn: Callable[..., Any] | None = None,
    ):
        self.home = codex_home(home)
        self.binary = binary
        self.spawn = spawn or asyncio.create_subprocess_exec
        self.process: Any = None
        self.reader: asyncio.Task | None = None
        self.pending: dict[int, asyncio.Future] = {}
        self.listeners: list[Callable[[dict], None]] = []
        self.next_id = 0
        self.lock = asyncio.Lock()

    async def __aenter__(self) -> "CodexAppServer":
        await self.start()
        return self

    async def __aexit__(self, *exc) -> None:
        await self.close()

    @property
    def running(self) -> bool:
        return self.process is not None and self.process.returncode is None

    async def start(self) -> None:
        async with self.lock:
            if self.running:
                return
            path = codex_binary(self.binary)
            if not path:
                raise CodexError(
                    "CODEX_NOT_INSTALLED",
                    "O Codex CLI não está instalado (npm i -g @openai/codex).",
                )
            env = {**os.environ, "CODEX_HOME": str(self.home)}
            self.process = await self.spawn(
                path,
                "app-server",
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
                env=env,
                limit=LINE_LIMIT,
            )
            self.reader = asyncio.create_task(self.read_loop())
        await self.request("initialize", {"clientInfo": CLIENT_INFO})
        await self.notify("initialized", {})

    async def close(self) -> None:
        if self.reader:
            self.reader.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await self.reader
            self.reader = None
        if self.running:
            with contextlib.suppress(ProcessLookupError):
                self.process.terminate()
            with contextlib.suppress(asyncio.TimeoutError, Exception):
                await asyncio.wait_for(self.process.wait(), 5)
            if self.running:
                with contextlib.suppress(ProcessLookupError):
                    self.process.kill()
        self.process = None
        for future in self.pending.values():
            if not future.done():
                future.set_exception(
                    CodexError("CODEX_CLOSED", "O app-server do Codex foi encerrado.")
                )
        self.pending.clear()

    async def write(self, message: dict) -> None:
        if not self.running:
            raise CodexError("CODEX_CLOSED", "O app-server do Codex não está rodando.")
        self.process.stdin.write((json.dumps(message) + "\n").encode())
        await self.process.stdin.drain()

    async def notify(self, method: str, params: dict) -> None:
        await self.write({"method": method, "params": params})

    async def request(self, method: str, params: dict, timeout: float = 60) -> dict:
        self.next_id += 1
        request_id = self.next_id
        future = asyncio.get_running_loop().create_future()
        self.pending[request_id] = future
        try:
            await self.write({"method": method, "id": request_id, "params": params})
            return await asyncio.wait_for(future, timeout)
        except asyncio.TimeoutError:
            raise CodexError(
                "CODEX_TIMEOUT", f"O Codex não respondeu a {method} a tempo."
            ) from None
        finally:
            self.pending.pop(request_id, None)

    async def read_loop(self) -> None:
        try:
            while True:
                line = await self.process.stdout.readline()
                if not line:
                    break
                try:
                    message = json.loads(line)
                except ValueError:
                    continue
                await self.dispatch(message)
        finally:
            for future in self.pending.values():
                if not future.done():
                    future.set_exception(
                        CodexError("CODEX_CLOSED", "O app-server do Codex encerrou.")
                    )

    async def dispatch(self, message: dict) -> None:
        if "id" in message and "method" in message:
            # Pedido do servidor (aprovações, ferramentas): nada é permitido.
            await self.write(
                {
                    "id": message["id"],
                    "error": {
                        "code": -32601,
                        "message": "não suportado por este cliente",
                    },
                }
            )
            return
        if "id" in message:
            future = self.pending.get(message["id"])
            if future and not future.done():
                if message.get("error"):
                    error = message["error"]
                    future.set_exception(
                        CodexError(
                            "CODEX_REQUEST_FAILED",
                            str(error.get("message") or error),
                        )
                    )
                else:
                    future.set_result(message.get("result") or {})
            return
        for listener in list(self.listeners):
            listener(message)

    # Conta, login e modelos -------------------------------------------------

    async def account(self) -> dict:
        result = await self.request("account/read", {"refreshToken": False})
        account = result.get("account") or {}
        return {
            "logged_in": bool(account),
            "auth_type": account.get("type"),
            "plan": account.get("planType"),
            "email": account.get("email"),
        }

    async def login_start(self) -> dict:
        result = await self.request("account/login/start", {"type": "chatgpt"})
        if not result.get("authUrl"):
            raise CodexError(
                "CODEX_LOGIN_FAILED", "O Codex não devolveu a URL de login."
            )
        return {"auth_url": result["authUrl"], "login_id": result.get("loginId")}

    async def wait_login(self, login_id: str | None, timeout: float = 600) -> dict:
        done: asyncio.Future = asyncio.get_running_loop().create_future()

        def listener(message: dict) -> None:
            if message.get("method") != "account/login/completed" or done.done():
                return
            params = message.get("params") or {}
            if login_id and params.get("loginId") not in (None, login_id):
                return
            done.set_result(params)

        self.listeners.append(listener)
        try:
            return await asyncio.wait_for(done, timeout)
        finally:
            self.listeners.remove(listener)

    async def login_cancel(self, login_id: str) -> None:
        with contextlib.suppress(CodexError):
            await self.request("account/login/cancel", {"loginId": login_id})

    async def logout(self) -> None:
        await self.request("account/logout", {})

    async def models(self) -> list[dict]:
        models, cursor = [], None
        for _ in range(20):
            params: dict = {"limit": 100}
            if cursor:
                params["cursor"] = cursor
            result = await self.request("model/list", params)
            models.extend(result.get("data") or [])
            cursor = result.get("nextCursor")
            if not cursor:
                break
        return [
            {
                "id": str(item.get("model") or item.get("id")),
                "label": str(
                    item.get("displayName") or item.get("model") or item.get("id")
                ),
                "default": bool(item.get("isDefault")),
                "vision": "image" in (item.get("inputModalities") or []),
                "efforts": [
                    effort.get("reasoningEffort")
                    for effort in item.get("supportedReasoningEfforts") or []
                    if effort.get("reasoningEffort")
                ],
                "default_effort": item.get("defaultReasoningEffort"),
            }
            for item in models
            if not item.get("hidden") and (item.get("model") or item.get("id"))
        ]

    # Turnos --------------------------------------------------------------------

    async def run_turn(
        self,
        *,
        model: str,
        instructions: str,
        text: str,
        images: list[bytes] | None = None,
        output_schema: dict | None = None,
        effort: str | None = None,
        timeout: float = 300,
    ) -> str:
        """Uma conversa efêmera de um turno; devolve a última mensagem do modelo.

        Sem ferramentas do Codex: sandbox somente leitura, aprovações negadas e
        um diretório de trabalho vazio e temporário.
        """
        with tempfile.TemporaryDirectory(prefix="badoo-codex-") as workdir:
            inputs: list[dict] = [{"type": "text", "text": text, "text_elements": []}]
            for index, data in enumerate(images or []):
                path = Path(workdir) / f"imagem-{index + 1}.jpg"
                path.write_bytes(data)
                inputs.append({"type": "localImage", "path": str(path)})
            started = await self.request(
                "thread/start",
                {
                    "model": model,
                    "ephemeral": True,
                    "sandbox": "read-only",
                    "approvalPolicy": "never",
                    "cwd": workdir,
                    "developerInstructions": instructions,
                },
            )
            thread_id = (started.get("thread") or {}).get("id")
            if not thread_id:
                raise CodexError("CODEX_PROTOCOL", "O Codex não abriu a conversa.")
            finished: asyncio.Future = asyncio.get_running_loop().create_future()
            messages: list[str] = []

            def listener(message: dict) -> None:
                params = message.get("params") or {}
                if params.get("threadId") != thread_id:
                    return
                method = message.get("method")
                if method == "item/completed":
                    item = params.get("item") or {}
                    if item.get("type") == "agentMessage" and item.get("text"):
                        messages.append(item["text"])
                elif method == "turn/completed" and not finished.done():
                    finished.set_result(params.get("turn") or {})

            self.listeners.append(listener)
            try:
                params: dict = {"threadId": thread_id, "input": inputs}
                if output_schema is not None:
                    params["outputSchema"] = strict_schema(output_schema)
                if effort:
                    params["effort"] = effort
                await self.request("turn/start", params)
                try:
                    turn = await asyncio.wait_for(finished, timeout)
                except asyncio.TimeoutError:
                    raise CodexError(
                        "CODEX_TIMEOUT", "O ChatGPT não terminou a resposta a tempo."
                    ) from None
            finally:
                self.listeners.remove(listener)
            if turn.get("status") != "completed":
                error = (turn.get("error") or {}).get("message") or turn.get("status")
                raise CodexError("CODEX_TURN_FAILED", f"O ChatGPT falhou: {error}")
            if not messages:
                raise CodexError("CODEX_EMPTY", "O ChatGPT não devolveu resposta.")
            return messages[-1]
