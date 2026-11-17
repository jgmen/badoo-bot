"""Sessão do frontend: troca a chave do operador por um cookie HttpOnly.

O frontend não guarda a chave (nem em memória entre recargas, nem em storage).
O cookie tem um valor derivado da chave, SameSite=Strict e caminho /api.
"""

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel

from .security import SESSION_COOKIE, require_operator, session_value

router = APIRouter(prefix="/api/v1/session", tags=["Conexão"])
MAX_AGE = 30 * 86400


class Done(BaseModel):
    ok: bool = True


def is_https(request: Request) -> bool:
    return request.url.scheme == "https"


@router.post(
    "",
    response_model=Done,
    dependencies=[Depends(require_operator)],
    summary="Lembrar este navegador",
)
async def start(request: Request, response: Response):
    """Com a chave válida (Bearer), grava o cookie de sessão por 30 dias."""
    response.set_cookie(
        SESSION_COOKIE,
        session_value(request.app.state.settings.access_token),
        max_age=MAX_AGE,
        path="/api",
        httponly=True,
        samesite="strict",
        secure=is_https(request),
    )
    return Done()


@router.delete("", response_model=Done, summary="Esquecer este navegador")
async def end(request: Request, response: Response):
    response.delete_cookie(
        SESSION_COOKIE,
        path="/api",
        httponly=True,
        samesite="strict",
        secure=is_https(request),
    )
    return Done()
