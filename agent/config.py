import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class AgentSettings:
    api_url: str = "http://127.0.0.1:8000"
    access_token: str = field(default="", repr=False)
    redis_url: str = field(default="redis://127.0.0.1:6379/0", repr=False)
    ollama_host: str = "http://127.0.0.1:11434"
    model: str = "qwen3.5:9b"
    vision_model: str = "qwen3.5:9b"
    num_ctx: int = 8192
    keep_alive: str = "30m"
    # Raciocínio na persona: ~300 s contra ~9 s sem (qwen3.5:9b, RTX 4060).
    think_persona: bool = False
    max_photos: int = 4
    image_side: int = 768
    history: int = 30
    timezone: str = "America/Sao_Paulo"
    checkpoint_db: Path = ROOT / ".config" / "badoo_bot" / "agent-checkpoints.sqlite"
    idle_seconds: float = 5.0
    # Provedor ChatGPT (codex app-server): CODEX_HOME próprio do agente, separado
    # do Codex pessoal do usuário. Vazio usa .config/codex-agent.
    codex_home: str = ""
    # Fotos autorizadas (mesma pasta do backend; PHOTO_LIBRARY_DIR).
    photos_dir: str = ""
    # Máximo de fotos anexadas numa resposta.
    max_reply_photos: int = 2

    @classmethod
    def from_env(cls) -> "AgentSettings":
        env = os.environ
        values: dict = {
            "api_url": env.get("AGENT_API_URL", cls.api_url),
            "access_token": env.get("APP_ACCESS_TOKEN", ""),
            "redis_url": env.get("REDIS_URL") or cls.redis_url,
            "ollama_host": env.get("OLLAMA_HOST", cls.ollama_host),
            "model": env.get("AGENT_MODEL", cls.model),
            "timezone": env.get("AGENT_TZ", cls.timezone),
            "codex_home": env.get("AGENT_CODEX_HOME", ""),
            "photos_dir": env.get(
                "PHOTO_LIBRARY_DIR", str(ROOT / ".config" / "badoo_bot" / "photos")
            ),
        }
        values["vision_model"] = env.get("AGENT_VISION_MODEL", values["model"])
        for name, key, kind in (
            ("num_ctx", "AGENT_NUM_CTX", int),
            ("max_photos", "AGENT_MAX_PHOTOS", int),
            ("history", "AGENT_HISTORY", int),
        ):
            if env.get(key):
                values[name] = kind(env[key])
        if env.get("AGENT_THINK_PERSONA"):
            values["think_persona"] = env["AGENT_THINK_PERSONA"].lower() in {
                "1",
                "true",
            }
        if not values["access_token"]:
            raise SystemExit("APP_ACCESS_TOKEN ausente: rode com --env-file .env.")
        return cls(**values)
