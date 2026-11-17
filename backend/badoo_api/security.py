import hashlib
import hmac
import secrets
from typing import Annotated
from urllib.parse import urlsplit

from fastapi import Depends, HTTPException, Request
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBasic,
    HTTPBasicCredentials,
    HTTPBearer,
)

from .errors import ApiError

SESSION_COOKIE = "badoo_operator"
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}

bearer = HTTPBearer(auto_error=False, scheme_name="OperatorToken")
basic = HTTPBasic(auto_error=False, scheme_name="OperatorDocs")


def session_value(access_token: str) -> str:
    """Valor do cookie de sessão: derivado da chave, nunca a chave em si.

    Trocar APP_ACCESS_TOKEN invalida todos os cookies emitidos.
    """
    return hmac.new(
        access_token.encode(), b"operator-session-v1", hashlib.sha256
    ).hexdigest()


def same_origin(request: Request) -> bool:
    """Escrita via cookie só da própria origem (o SameSite=Strict já ajuda)."""
    origin = request.headers.get("origin")
    if not origin:
        return True
    return urlsplit(origin).netloc == request.headers.get("host")


def require_operator(
    request: Request,
    token: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    credentials: Annotated[HTTPBasicCredentials | None, Depends(basic)],
):
    expected = request.app.state.settings.access_token
    if not expected:
        raise ApiError(
            "APP_NOT_CONFIGURED", "Configure APP_ACCESS_TOKEN no servidor.", 503
        )
    cookie = request.cookies.get(SESSION_COOKIE)
    if not token and not credentials and cookie:
        if not secrets.compare_digest(
            cookie.encode(), session_value(expected).encode()
        ):
            raise HTTPException(
                status_code=401, detail="Sessão expirada. Conecte novamente."
            )
        if request.method not in SAFE_METHODS and not same_origin(request):
            raise HTTPException(status_code=403, detail="Origem não permitida.")
        return
    supplied = (
        token.credentials if token else (credentials.password if credentials else "")
    )
    valid_token = secrets.compare_digest(supplied.encode(), expected.encode())
    valid_user = credentials is None or secrets.compare_digest(
        credentials.username.encode(), b"operator"
    )
    if not (valid_token and valid_user):
        raise HTTPException(
            status_code=401,
            detail="Credencial de acesso inválida.",
            headers={"WWW-Authenticate": 'Basic realm="Badoo API"'},
        )
