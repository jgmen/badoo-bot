import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBasic,
    HTTPBasicCredentials,
    HTTPBearer,
)

from .errors import ApiError

bearer = HTTPBearer(auto_error=False, scheme_name="OperatorToken")
basic = HTTPBasic(auto_error=False, scheme_name="OperatorDocs")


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
