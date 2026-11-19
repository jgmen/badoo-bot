"""Cliente da API local (backend). O agente nunca fala com o Badoo direto."""

from __future__ import annotations

import httpx


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(f"{status} {code}: {message}")
        self.status = status
        self.code = code


class LocalApi:
    def __init__(self, base_url: str, token: str, transport=None):
        self.http = httpx.AsyncClient(
            base_url=base_url.rstrip("/") + "/api/v1",
            headers={"Authorization": f"Bearer {token}"},
            # Chamadas Badoo são serializadas a cada 3,5 s no backend.
            timeout=httpx.Timeout(120.0),
            transport=transport,
        )

    async def close(self) -> None:
        await self.http.aclose()

    async def request(self, method: str, path: str, **kwargs):
        response = await self.http.request(method, path, **kwargs)
        if response.status_code == 204:
            return None
        if response.is_error:
            try:
                error = response.json()["error"]
            except Exception:
                error = {"code": "HTTP_ERROR", "message": response.text[:200]}
            raise ApiError(response.status_code, error["code"], error["message"])
        return response.json()

    async def with_reload(self, method: str, path: str, **kwargs):
        """Após reinício do backend, ids precisam ser listados de novo."""
        try:
            return await self.request(method, path, **kwargs)
        except ApiError as error:
            if error.code not in {"CONNECTION_NOT_LOADED", "PERSON_NOT_LOADED"}:
                raise
            await self.request("GET", "/connections", params={"limit": 50})
            return await self.request(method, path, **kwargs)

    async def me(self) -> dict:
        return await self.request("GET", "/me")

    async def profile(self, person_id: str) -> dict:
        return await self.with_reload(
            "GET", "/profile", params={"person_id": person_id}
        )

    async def messages(self, person_id: str, limit: int) -> list[dict]:
        page = await self.with_reload(
            "GET", "/messages", params={"person_id": person_id, "limit": limit}
        )
        return page["items"]

    async def send(self, person_id: str, text: str) -> dict:
        return await self.with_reload(
            "POST", "/messages", json={"person_id": person_id, "text": text}
        )

    async def send_photo(self, person_id: str, photo_id: str) -> dict:
        """Foto da pasta de fotos autorizadas (o backend sobe e envia)."""
        return await self.with_reload(
            "POST",
            "/messages/photo",
            json={"person_id": person_id, "photo_id": photo_id},
        )

    async def inbox_status(self) -> dict:
        return await self.request("GET", "/inbox")

    async def claim(self) -> dict | None:
        return await self.request("POST", "/inbox/claim")

    async def ack(self, person_id: str, claim_id: str) -> None:
        await self.request(
            "POST", "/inbox/ack", json={"person_id": person_id, "claim_id": claim_id}
        )

    async def release(self, person_id: str, claim_id: str, retry_in: int) -> None:
        await self.request(
            "POST",
            "/inbox/release",
            json={"person_id": person_id, "claim_id": claim_id, "retry_in": retry_in},
        )

    async def sweep(self) -> dict:
        return await self.request("POST", "/inbox/sweep", json={})

    async def set_priority(self, person_id: str, score: float) -> None:
        await self.request(
            "POST", "/inbox/priority", json={"person_id": person_id, "score": score}
        )


def setup_problems(status: dict) -> list[str]:
    """Configurações do backend que impedem o agente de receber conversas."""
    problems = []
    if status["watcher"]["state"] == "disabled":
        problems.append(
            "watcher desligado no backend: ponha WATCHER_ENABLED=1 no .env e "
            "reinicie o make api"
        )
    elif status["watcher"].get("last_error"):
        problems.append(
            f"watcher com erro: {status['watcher']['last_error']} "
            f"(estado {status['watcher']['state']})"
        )
    if status["backend"] != "redis":
        problems.append(
            "backend sem Redis (fila em memória, rascunhos indisponíveis): ponha "
            "REDIS_URL=redis://127.0.0.1:6379/0 no .env e reinicie o make api"
        )
    return problems
