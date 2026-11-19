"""Ambiente isolado da auditoria: prompts fictícios, models.json temporário e
Redis efêmero em porta aleatória. Nada de produção é lido ou escrito."""

import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest

PROJECT = Path("/home/alice/Projects/badoo-bot")
sys.path.insert(0, str(PROJECT))

os.environ["AGENT_PROMPTS_FILE"] = str(PROJECT / "tests" / "fixtures" / "prompts.json")
_models = Path(tempfile.mkdtemp(prefix="sec-models-")) / "models.json"
_models.write_text('{"stages": {}}', encoding="utf-8")
os.environ["AGENT_MODELS_FILE"] = str(_models)


@pytest.fixture(scope="session")
def redis_url():
    binary = shutil.which("valkey-server") or shutil.which("redis-server")
    if not binary:
        pytest.skip("redis-server/valkey-server indisponível")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen(
        [binary, "--port", str(port), "--save", "", "--appendonly", "no"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(50):
            with socket.socket() as sock:
                if sock.connect_ex(("127.0.0.1", port)) == 0:
                    break
            time.sleep(0.1)
        yield f"redis://127.0.0.1:{port}/0"
    finally:
        process.terminate()
        process.wait(5)
