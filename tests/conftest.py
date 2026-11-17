import os
from pathlib import Path
import shutil
import socket
import subprocess
import time

import pytest

# Prompts fictícios: os reais (privados) ficam em .config/badoo_bot/prompts.json.
# Vale também para os servidores que os testes sobem em subprocesso.
os.environ["AGENT_PROMPTS_FILE"] = str(
    Path(__file__).parent / "fixtures" / "prompts.json"
)

@pytest.fixture(scope="session", autouse=True)
def isolate_model_config(tmp_path_factory):
    # A aplicação pode gravar esse arquivo pelo painel durante os testes.
    path = tmp_path_factory.mktemp("agent-models") / "models.json"
    previous = os.environ.get("AGENT_MODELS_FILE")
    os.environ["AGENT_MODELS_FILE"] = str(path)
    path.write_text('{"stages": {}}', encoding="utf-8")
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop("AGENT_MODELS_FILE", None)
        else:
            os.environ["AGENT_MODELS_FILE"] = previous


@pytest.fixture(autouse=True)
def reset_model_config(isolate_model_config):
    Path(os.environ["AGENT_MODELS_FILE"]).write_text('{"stages": {}}', encoding="utf-8")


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
