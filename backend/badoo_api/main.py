from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from starlette.exceptions import HTTPException
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .badoo.client import BadooClient
from .config import Settings
from .errors import ApiError
from .features.routes import router
from .security import require_operator


def create_app(
    settings: Settings | None = None, transport: httpx.AsyncBaseTransport | None = None
):
    configuration = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app):
        app.state.settings = configuration
        app.state.badoo = BadooClient(configuration, transport)
        try:
            yield
        finally:
            await app.state.badoo.close()

    app = FastAPI(
        title="Badoo · API local",
        version="0.1.0",
        description="Integração HTTP para um operador e uma conta: consultas, conversas, votos e favoritos. Comandos destrutivos (bloquear, denunciar, apagar, comprar) não são expostos.",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        lifespan=lifespan,
    )
    app.include_router(router)

    @app.middleware("http")
    async def private_responses(request: Request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    @app.exception_handler(ApiError)
    async def api_error(request: Request, error: ApiError):
        return JSONResponse(
            status_code=error.status,
            content={"error": {"code": error.code, "message": error.message}},
        )

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, error: HTTPException):
        code = "UNAUTHORIZED" if error.status_code == 401 else "REQUEST_REJECTED"
        return JSONResponse(
            status_code=error.status_code,
            headers=error.headers,
            content={"error": {"code": code, "message": str(error.detail)}},
        )

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, error: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "INVALID_PARAMETERS",
                    "message": "Confira os parâmetros e limites documentados para esta operação.",
                }
            },
        )

    # Mudanças no formato remoto geram um erro estável, sem expor o payload.
    async def invalid_upstream(request: Request, error: Exception):
        return JSONResponse(
            status_code=502,
            content={
                "error": {
                    "code": "UPSTREAM_PROTOCOL_ERROR",
                    "message": "O Badoo retornou dados incompatíveis com o contrato atual.",
                }
            },
        )

    for error_type in (ValidationError, KeyError, TypeError, AttributeError):
        app.add_exception_handler(error_type, invalid_upstream)

    @app.get("/api/health", tags=["Serviço"])
    async def health():
        return {"status": "ok"}

    @app.get(
        "/api/openapi.json",
        include_in_schema=False,
        dependencies=[Depends(require_operator)],
    )
    async def schema():
        return app.openapi()

    @app.get(
        "/api/docs", include_in_schema=False, dependencies=[Depends(require_operator)]
    )
    async def docs():
        return get_swagger_ui_html(
            openapi_url="/api/openapi.json", title="Badoo · Documentação executável"
        )

    # O build React pode ser servido pelo mesmo processo, com a mesma origem.
    frontend = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if (frontend / "index.html").is_file():
        for directory in ("assets", "images"):
            if (frontend / directory).is_dir():
                app.mount(f"/{directory}", StaticFiles(directory=frontend / directory))

        async def index():
            return FileResponse(frontend / "index.html")

        for path in (
            "/",
            "/encounters",
            "/people-nearby",
            "/likes",
            "/connections",
            "/own-profile",
            "/profile",
            "/settings",
        ):
            app.add_api_route(path, index, include_in_schema=False)
    return app
