"""Modelo/raciocínio por etapa em JSON, relido a cada consulta de settings."""

from __future__ import annotations

import json
import os
import tempfile
from fcntl import LOCK_EX, flock
from pathlib import Path

from ..errors import ApiError

STAGES = ("analysis", "judge", "persona", "reader", "draft", "images")
VISION_STAGES = ("analysis", "images")
EFFORTS = ("none", "minimal", "low", "medium", "high", "xhigh", "max", "ultra")
DEFAULT_FILE = Path(__file__).resolve().parents[3] / ".config/badoo_bot/models.json"


class ModelConfigError(ApiError):
    def __init__(self, message: str):
        super().__init__("AGENT_MODEL_CONFIG_INVALID", message, 503)

    def __str__(self) -> str:
        return self.message


def models_file() -> Path:
    return Path(os.environ.get("AGENT_MODELS_FILE") or DEFAULT_FILE)


def read_config(path: Path) -> dict | None:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("a raiz deve ser um objeto")
        if any(k != "stages" and not k.startswith("_") for k in raw):
            raise ValueError("use apenas stages e comentários iniciados por _")
        stages = raw.get("stages", {})
        if not isinstance(stages, dict):
            raise ValueError("stages deve ser um objeto")
        result = {}
        for stage, selected in stages.items():
            if stage not in STAGES:
                raise ValueError(f"etapa desconhecida: {stage}")
            if not isinstance(selected, dict):
                raise ValueError(f"{stage}: a escolha deve ser um objeto")
            if set(selected) - {"provider", "model", "effort"}:
                raise ValueError(f"{stage}: use provider, model e effort")
            provider = selected.get("provider", "chatgpt_browser")
            model, effort = selected.get("model"), selected.get("effort")
            if provider not in ("chatgpt_browser", "ollama"):
                raise ValueError(f"{stage}: provedor inválido")
            if model is not None and (
                not isinstance(model, str) or not model.strip() or len(model) > 200
            ):
                raise ValueError(f"{stage}: model deve ser um nome ou null")
            if effort is not None and effort not in EFFORTS:
                raise ValueError(f"{stage}: effort inválido")
            if provider == "ollama" and effort is not None:
                raise ValueError(f"{stage}: effort só se aplica ao ChatGPT")
            result[stage] = {"provider": provider, "model": model, "effort": effort}
        return {**raw, "stages": result}
    except FileNotFoundError:
        if not os.environ.get("AGENT_MODELS_FILE"):
            return None
        reason = "arquivo configurado não encontrado"
    except (ValueError, OSError) as error:
        reason = str(error)
    raise ModelConfigError(f"Configuração de modelos inválida em {path}: {reason}")


def file_stages() -> dict[str, dict]:
    config = read_config(models_file())
    return config["stages"] if config is not None else {}


def save_file_stages(edits: dict) -> bool:
    """Aplica só as etapas editadas e publica o JSON em uma gravação atômica."""
    path = models_file().resolve()
    if read_config(path) is None:
        return False
    try:
        with path.with_name(path.name + ".lock").open("a") as lock:
            flock(lock, LOCK_EX)
            config = read_config(path)
            if config is None:
                return False
            for stage, selected in edits.items():
                if selected is None:
                    config["stages"].pop(stage, None)
                else:
                    config["stages"][stage] = selected
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=path.parent, delete=False
            ) as stream:
                temporary = Path(stream.name)
                try:
                    json.dump(config, stream, ensure_ascii=False, indent=2)
                    stream.write("\n")
                    stream.close()
                    temporary.replace(path)
                finally:
                    temporary.unlink(missing_ok=True)
    except OSError as error:
        raise ModelConfigError(f"Não foi possível salvar {path}: {error}") from error
    return True
