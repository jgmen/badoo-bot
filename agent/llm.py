"""Ollama local: um modelo (qwen3.5 com visão) para análise e rascunhos."""

from __future__ import annotations

import io
import json
import logging
from typing import Awaitable, Callable

import httpx
from ollama import AsyncClient
from PIL import Image

from backend.badoo_api.features.models import photo_url

log = logging.getLogger("agent.llm")
MAX_IMAGE_BYTES = 8_000_000
UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36"
)


class Llm:
    def __init__(self, settings, client: AsyncClient | None = None):
        self.settings = settings
        # Trocados pelo worker a cada job conforme a configuração do frontend.
        self.model = settings.model
        self.vision_model = settings.vision_model
        self.client = client or AsyncClient(host=settings.ollama_host)
        self.http = httpx.AsyncClient(
            timeout=30, follow_redirects=False, headers={"User-Agent": UA}
        )

    async def close(self) -> None:
        await self.http.aclose()

    def options(self, temperature: float) -> dict:
        return {"num_ctx": self.settings.num_ctx, "temperature": temperature}

    async def structured(
        self,
        system: str,
        prompt: str,
        schema: dict,
        images: list[bytes] | None = None,
        think: bool = False,
        temperature: float = 0.3,
    ) -> dict:
        """Resposta validada por JSON schema (format do Ollama)."""
        response = await self.client.chat(
            model=self.vision_model if images else self.model,
            messages=[
                {"role": "system", "content": system},
                {
                    "role": "user",
                    "content": prompt,
                    **({"images": images} if images else {}),
                },
            ],
            format=schema,
            think=think,
            options=self.options(temperature),
            keep_alive=self.settings.keep_alive,
        )
        return json.loads(response.message.content)

    async def chat(
        self,
        messages: list[dict],
        tools: list[dict],
        handlers: dict[str, Callable[..., Awaitable[str]]],
        max_rounds: int = 3,
        temperature: float = 0.8,
    ) -> str:
        """Laço de tool calling; devolve o texto final do assistente."""
        messages = list(messages)
        for round_ in range(max_rounds + 1):
            response = await self.client.chat(
                model=self.model,
                messages=messages,
                tools=tools if round_ < max_rounds else None,
                think=False,
                options=self.options(temperature),
                keep_alive=self.settings.keep_alive,
            )
            message = response.message
            if not message.tool_calls:
                return (message.content or "").strip()
            messages.append(message)
            for call in message.tool_calls:
                name = call.function.name
                handler = handlers.get(name)
                try:
                    result = (
                        await handler(**(call.function.arguments or {}))
                        if handler
                        else f"ferramenta desconhecida: {name}"
                    )
                except Exception as error:  # noqa: BLE001 - vira texto para o modelo
                    log.warning("tool %s falhou: %s", name, error)
                    result = f"erro ao executar {name}"
                messages.append({"role": "tool", "content": result, "tool_name": name})
        return ""

    async def fetch_image(self, url: str) -> bytes | None:
        """Baixa só do CDN Badoo, reduz e converte para JPEG (menos tokens/VRAM)."""
        safe = photo_url(url)
        if not safe:
            return None
        try:
            async with self.http.stream("GET", safe) as response:
                response.raise_for_status()
                data = bytearray()
                async for chunk in response.aiter_bytes():
                    data.extend(chunk)
                    if len(data) > MAX_IMAGE_BYTES:
                        return None
            return shrink(bytes(data), self.settings.image_side)
        except (httpx.HTTPError, OSError, Image.DecompressionBombError) as error:
            log.warning("imagem ignorada: %s", type(error).__name__)
            return None


def shrink(data: bytes, side: int) -> bytes:
    """Reduz para no máximo ``side`` px e regrava em JPEG (menos tokens e VRAM)."""
    image = Image.open(io.BytesIO(data)).convert("RGB")
    image.thumbnail((side, side))
    out = io.BytesIO()
    image.save(out, "JPEG", quality=85)
    return out.getvalue()
