import asyncio
import contextlib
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
from .features.autolike import Autoliker, ConfigStore, HistoryStore, history_path
from .features.autolike import router as autolike_router
from .features.likes import LikeCounter
from .features.profile_index import ProfileIndex, Scanner
from .features.profile_index import router as search_router
from .features.routes import router
from .inbox import MemoryInbox, RedisInbox, Watcher
from .inbox.drafts import DraftStore
from .inbox.photos import PhotoLibrary
from .inbox.sweep import Sweeper
from .inbox.agent_routes import router as agent_router
from .inbox.routes import drafts_router
from .inbox.routes import router as inbox_router
from .security import require_operator
from .session import router as session_router


async def create_inbox(configuration: Settings):
    options = dict(
        debounce=configuration.watcher_debounce,
        max_wait=configuration.watcher_max_wait,
        lease=configuration.inbox_lease,
    )
    if not configuration.redis_url:
        return MemoryInbox(**options)
    inbox = RedisInbox(configuration.redis_url, **options)
    try:
        await inbox.ping()
    except Exception as error:
        await inbox.close()
        raise RuntimeError(
            "REDIS_URL configurado, mas o Redis não respondeu. Rode `make redis`."
        ) from error
    return inbox


def create_app(
    settings: Settings | None = None, transport: httpx.AsyncBaseTransport | None = None
):
    configuration = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app):
        app.state.settings = configuration
        app.state.badoo = BadooClient(configuration, transport)
        app.state.photos = PhotoLibrary(configuration.photos_dir)
        app.state.inbox = await create_inbox(configuration)
        redis = getattr(app.state.inbox, "redis", None)
        app.state.drafts = DraftStore(redis) if redis is not None else None
        app.state.likes = LikeCounter(redis)
        app.state.profile_index = ProfileIndex(configuration.profile_index_path)
        app.state.badoo.index = app.state.profile_index
        app.state.profile_index.start()
        app.state.scanner = Scanner(app.state.badoo)
        app.state.autoliker = Autoliker(
            app.state.badoo,
            app.state.likes,
            ConfigStore(configuration.autolike_path),
            HistoryStore(history_path(configuration.autolike_path)),
        )
        app.state.autoliker.start()
        app.state.watcher = None
        app.state.sweeper = Sweeper(app.state.badoo, app.state.inbox)
        if configuration.watcher_enabled and configuration.session:
            app.state.watcher = Watcher(
                app.state.badoo,
                app.state.inbox,
                configuration.watcher_poll,
                backfill=configuration.watcher_backfill,
            )
            app.state.watcher.start()
        try:
            yield
        finally:
            # Login do ChatGPT pendente: encerra o app-server do Codex.
            login = getattr(app.state, "chatgpt_login", None) or {}
            if login.get("task"):
                login["task"].cancel()
                with contextlib.suppress(asyncio.CancelledError, Exception):
                    await login["task"]
            await app.state.autoliker.stop()
            await app.state.scanner.stop()
            await app.state.profile_index.stop()
            await app.state.sweeper.stop()
            if app.state.watcher:
                await app.state.watcher.stop()
            await app.state.inbox.close()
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
    app.include_router(session_router)
    app.include_router(inbox_router)
    app.include_router(drafts_router)
    app.include_router(agent_router)
    app.include_router(autolike_router)
    app.include_router(search_router)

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
            "/autolike",
            "/search",
            "/own-profile",
            "/profile",
            "/settings",
        ):
            app.add_api_route(path, index, include_in_schema=False)
    return app
