"""Provedor ChatGPT (login no navegador) pelo ``codex app-server``.

Mesma interface de :class:`agent.llm.Llm` (``structured``, ``chat``,
``fetch_image``, ``model``/``vision_model``), para o grafo não saber qual
provedor está ativo. Cada chamada é uma conversa efêmera de um turno no Codex,
sem ferramentas do próprio Codex (sandbox somente leitura, aprovações negadas).

O protocolo estável do app-server não aceita funções próprias do cliente, então
o laço de ferramentas do rascunho é feito por JSON: a cada rodada o modelo
responde ``{"acao": "ferramenta" | "responder", ...}`` (structured output), o
agente executa a ferramenta localmente e devolve o resultado na rodada seguinte.
"""

from __future__ import annotations

import json
import logging
from typing import Awaitable, Callable

from backend.badoo_api.codex_app import CodexAppServer, CodexError

from .llm import Llm

log = logging.getLogger("agent.chatgpt")


def transcript(messages: list[dict]) -> tuple[str, str]:
    """Separa instruções de sistema e transcreve o resto da conversa."""
    system, lines = [], []
    for message in messages:
        role, content = message.get("role"), message.get("content") or ""
        if role == "system":
            system.append(content)
        elif role == "assistant":
            lines.append(f"[VOCÊ] {content}")
        elif role == "tool":
            lines.append(f"[resultado de {message.get('tool_name')}] {content}")
        else:
            lines.append(f"[MATCH] {content}")
    return "\n\n".join(system), "\n".join(lines)


def tool_catalog(tools: list[dict]) -> str:
    rows = []
    for tool in tools:
        function = tool.get("function") or {}
        parameters = (function.get("parameters") or {}).get("properties") or {}
        args = ", ".join(
            f"{name}: {spec.get('type', 'texto')}" for name, spec in parameters.items()
        )
        rows.append(
            f"- {function.get('name')}({args}): {function.get('description', '')}"
        )
    return "\n".join(rows)


def action_schema(names: list[str]) -> dict:
    return {
        "type": "object",
        "properties": {
            "acao": {"type": "string", "enum": ["ferramenta", "responder"]},
            "ferramenta": {"type": "string", "enum": [*names, ""]},
            "argumentos_json": {
                "type": "string",
                "description": 'Argumentos da ferramenta em JSON, ex.: {"numero": 1}. Vazio se responder.',
            },
            "resposta": {
                "type": "string",
                "description": "A mensagem final, quando acao = responder.",
            },
        },
    }


PROTOCOL = """\

## Ferramentas
Você pode consultar ferramentas antes de responder. Responda SEMPRE com o JSON pedido:
- para usar uma ferramenta: acao = "ferramenta", ferramenta = nome, argumentos_json = argumentos;
- para terminar: acao = "responder" e a mensagem final em resposta (com o mesmo formato
  que as regras acima pedem para a resposta).
Ferramentas disponíveis:
{catalog}"""


class ChatGptLlm(Llm):
    def __init__(self, settings, server: CodexAppServer | None = None):
        super().__init__(settings)
        self.server = server or CodexAppServer(getattr(settings, "codex_home", None))
        # Nível de raciocínio (low/medium/high...), trocado pelo worker por job.
        self.effort: str | None = None

    async def close(self) -> None:
        await super().close()
        await self.server.close()

    async def turn(self, **kwargs) -> str:
        await self.server.start()
        return await self.server.run_turn(effort=self.effort, **kwargs)

    async def structured(
        self,
        system: str,
        prompt: str,
        schema: dict,
        images: list[bytes] | None = None,
        think: bool = False,
        temperature: float = 0.3,
    ) -> dict:
        text = await self.turn(
            model=self.vision_model if images else self.model,
            instructions=system,
            text=prompt,
            images=images,
            output_schema=schema,
        )
        return json.loads(text)

    async def chat(
        self,
        messages: list[dict],
        tools: list[dict],
        handlers: dict[str, Callable[..., Awaitable[str]]],
        max_rounds: int = 3,
        temperature: float = 0.8,
    ) -> str:
        system, history = transcript(messages)
        names = [tool["function"]["name"] for tool in tools]
        instructions = system + PROTOCOL.format(catalog=tool_catalog(tools))
        results: list[str] = []
        for round_ in range(max_rounds + 1):
            last = round_ == max_rounds
            text = history
            if results:
                text += "\n\n" + "\n".join(results)
            if last:
                text += (
                    "\n\n(Não há mais consultas: responda agora com acao = responder.)"
                )
            raw = await self.turn(
                model=self.model,
                instructions=instructions,
                text=text,
                output_schema=action_schema(names),
            )
            try:
                decision = json.loads(raw)
            except ValueError:
                return raw.strip()
            if decision.get("acao") != "ferramenta" or last:
                return (decision.get("resposta") or "").strip()
            name = decision.get("ferramenta") or ""
            handler = handlers.get(name)
            try:
                arguments = json.loads(decision.get("argumentos_json") or "{}")
                if not isinstance(arguments, dict):
                    arguments = {}
            except ValueError:
                arguments = {}
            try:
                result = (
                    await handler(**arguments)
                    if handler
                    else f"ferramenta desconhecida: {name}"
                )
            except Exception as error:  # noqa: BLE001 - vira texto para o modelo
                log.warning("tool %s falhou: %s", name, error)
                result = f"erro ao executar {name}"
            results.append(f"[resultado de {name}] {result}")
        return ""


__all__ = ["ChatGptLlm", "CodexError"]
