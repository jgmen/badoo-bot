"""python -m agent [run|review|requeue|sweep|photos] [--fresh|--force] — veja o makefile."""

import argparse
import asyncio
import logging

from dotenv import load_dotenv
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from redis import asyncio as aioredis

from backend.badoo_api.inbox.activity import ActivityReporter, ActivityStore
from backend.badoo_api.inbox.agent_store import AgentStore
from backend.badoo_api.inbox.drafts import DraftStore
from backend.badoo_api.inbox.lab import LabStore
from backend.badoo_api.inbox.photos import PhotoLibrary
from backend.badoo_api.inbox.queue import now_ms

from .api import LocalApi
from .config import ROOT, AgentSettings
from .graph import Deps, build_graph
from .chatgpt import ChatGptLlm
from .llm import Llm
from .persona import Profiler
from .photos import analyze
from .requeue import requeue, sweep
from .review import review
from .worker import Worker


async def main(command: str, fresh: bool = False, force: bool = False) -> None:
    settings = AgentSettings.from_env()
    redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    drafts = DraftStore(redis)
    try:
        if command == "requeue":
            await requeue(redis, settings.redis_url, fresh)
            return
        if command == "sweep":
            api = LocalApi(settings.api_url, settings.access_token)
            try:
                await sweep(redis, api, fresh)
            finally:
                await api.close()
            return
        if command == "review":
            api = LocalApi(settings.api_url, settings.access_token)
            try:
                await review(drafts, api)
            finally:
                await api.close()
            return
        if command == "photos":
            await photos(settings, redis, drafts, force)
            return
        settings.checkpoint_db.parent.mkdir(parents=True, exist_ok=True)
        api = LocalApi(settings.api_url, settings.access_token)
        llm = Llm(settings)
        chatgpt = ChatGptLlm(settings)
        async with AsyncSqliteSaver.from_conn_string(
            str(settings.checkpoint_db)
        ) as checkpointer:
            deps = Deps(
                api=api,
                llm=llm,
                profiler=Profiler(llm, redis, settings),
                drafts=drafts,
                redis=redis,
                settings=settings,
                now_ms=now_ms,
                agent_store=AgentStore(redis),
                llms={"ollama": llm, "chatgpt_browser": chatgpt},
                lab=LabStore(redis),
                activity=ActivityReporter(ActivityStore(redis), now_ms),
            )
            try:
                await Worker(
                    deps,
                    build_graph(deps, checkpointer),
                    preview_graph=build_graph(deps, None, preview=True),
                ).run_forever()
            finally:
                await api.close()
                await llm.close()
                await chatgpt.close()
    finally:
        await redis.aclose()


async def photos(settings, redis, drafts, force: bool) -> None:
    """Descreve as fotos autorizadas com o modelo da etapa "fotos"."""
    library = PhotoLibrary(settings.photos_dir)
    library.root.mkdir(mode=0o700, parents=True, exist_ok=True)
    llm, chatgpt = Llm(settings), ChatGptLlm(settings)
    deps = Deps(
        api=None,
        llm=llm,
        profiler=Profiler(llm, redis, settings),
        drafts=drafts,
        redis=redis,
        settings=settings,
        now_ms=now_ms,
        agent_store=AgentStore(redis),
        llms={"ollama": llm, "chatgpt_browser": chatgpt},
    )
    try:
        await Worker(deps, None).refresh()  # mesmo modelo/provedor da aba Modelo
        if not library.files():
            print(f"Nenhuma foto em {library.root}. Coloque .jpg/.png/.webp lá.")
            return
        result = await analyze(
            library, deps.llm_for("images"), settings.image_side, force
        )
    finally:
        await llm.close()
        await chatgpt.close()
    print(f"Pasta: {library.root}")
    print(f"Analisadas: {len(result['analyzed'])}  Mantidas: {result['kept']}")
    for name, why in result["failed"]:
        print(f"  falhou {name}: {why}")
    for name in result["removed"]:
        print(f"  removida do catálogo (arquivo sumiu): {name}")
    for item in library.items():
        state = "" if item["enabled"] else " (desativada)"
        print(f"- {item['id']}{state}: {item['description']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="agent")
    parser.add_argument(
        "command",
        nargs="?",
        default="run",
        choices=["run", "review", "requeue", "sweep", "photos"],
    )
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="requeue/sweep: apaga análises, juiz, estratégias e estados antes",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="photos: descreve de novo todas as fotos, mesmo as já analisadas",
    )
    args = parser.parse_args()
    load_dotenv(ROOT / ".env")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    try:
        asyncio.run(main(args.command, args.fresh, args.force))
    except KeyboardInterrupt:
        pass
