"""python -m agent [run|review|requeue|sweep] [--fresh] — veja o makefile."""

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
from backend.badoo_api.inbox.queue import now_ms

from .api import LocalApi
from .config import ROOT, AgentSettings
from .graph import Deps, build_graph
from .chatgpt import ChatGptLlm
from .llm import Llm
from .persona import Profiler
from .requeue import requeue, sweep
from .review import review
from .worker import Worker


async def main(command: str, fresh: bool = False) -> None:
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="agent")
    parser.add_argument(
        "command",
        nargs="?",
        default="run",
        choices=["run", "review", "requeue", "sweep"],
    )
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="requeue/sweep: apaga análises, juiz, estratégias e estados antes",
    )
    args = parser.parse_args()
    load_dotenv(ROOT / ".env")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    try:
        asyncio.run(main(args.command, args.fresh))
    except KeyboardInterrupt:
        pass
