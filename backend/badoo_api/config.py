import os
import re
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    access_token: str = field(default="", repr=False)
    session: str = field(default="", repr=False)
    host: str = "usc1.badoo.com"
    min_interval: float = 3.5
    timeout: float = 20.0
    app_version: str = "6.2925.0"
    user_agent: str = (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36"
    )
    # Watcher de conversas e fila do agente (backend/badoo_api/inbox/).
    redis_url: str = field(default="", repr=False)
    watcher_enabled: bool = False
    watcher_poll: float = 15.0
    watcher_debounce: float = 90.0
    watcher_max_wait: float = 300.0
    inbox_lease: float = 600.0
    # Agente: Ollama para listar modelos e o modelo padrão (AGENT_MODEL).
    ollama_host: str = "http://127.0.0.1:11434"
    agent_model: str = "qwen3.5:9b"
    # CODEX_HOME do agente (login do ChatGPT separado do Codex pessoal).
    codex_home: str = ""
    # Conversas mais recentes conferidas na partida mesmo se já lidas.
    watcher_backfill: int = 20
    # Filtros de busca estendidos escolhidos pelo operador. Um novo
    # SERVER_APP_STARTUP pode zerá-los no servidor; o cliente os reaplica.
    # Vazio desativa (padrão nos testes).
    filters_path: str = ""
    # Configuração do autolike (JSON editado pelo frontend). Vazio = só memória.
    autolike_path: str = ""
    # Índice local de perfis para a busca avançada. Vazio = só memória.
    profile_index_path: str = ""
    # Fotos autorizadas para o agente mandar no chat (inbox/photos.py).
    photos_dir: str = ""

    def __post_init__(self):
        if not re.fullmatch(r"(?:[a-z0-9]+\.)?badoo\.com", self.host):
            raise ValueError("BADOO_HOST deve ser badoo.com ou um host regional Badoo.")
        if self.access_token and len(self.access_token) < 32:
            raise ValueError("APP_ACCESS_TOKEN deve ter pelo menos 32 caracteres.")
        # RFC 6265 cookie-octet: ':' é válido; controles, espaço, aspas,
        # vírgula, ponto e vírgula e barra invertida não são.
        if self.session and not re.fullmatch(
            r"[\x21\x23-\x2B\x2D-\x3A\x3C-\x5B\x5D-\x7E]+", self.session
        ):
            raise ValueError(
                "BADOO_SESSION deve conter apenas o valor do cookie session."
            )
        if not 0 <= self.min_interval <= 60 or not 1 <= self.timeout <= 120:
            raise ValueError("Intervalo ou timeout inválido.")
        # O servidor sugere delay_sec=10 no polling incremental; abaixo disso não.
        if not 10 <= self.watcher_poll <= 3600:
            raise ValueError("WATCHER_POLL_SECONDS deve ficar entre 10 e 3600.")
        if not 0 <= self.watcher_debounce <= self.watcher_max_wait <= 86400:
            raise ValueError(
                "WATCHER_DEBOUNCE_SECONDS deve ser <= WATCHER_MAX_WAIT_SECONDS."
            )
        if not 0 <= self.watcher_backfill <= 36:
            raise ValueError("WATCHER_BACKFILL deve ficar entre 0 e 36.")
        if not 30 <= self.inbox_lease <= 86400:
            raise ValueError("INBOX_LEASE_SECONDS deve ficar entre 30 e 86400.")
        if not re.match(r"https?://", self.ollama_host):
            raise ValueError("OLLAMA_HOST deve começar com http:// ou https://.")
        if self.redis_url and not re.match(r"rediss?://|unix://", self.redis_url):
            raise ValueError(
                "REDIS_URL deve começar com redis://, rediss:// ou unix://."
            )

    @classmethod
    def from_env(cls):
        values = dict(
            access_token=os.environ.get("APP_ACCESS_TOKEN", ""),
            session=os.environ.get("BADOO_SESSION", ""),
            host=os.environ.get("BADOO_HOST", "usc1.badoo.com"),
            app_version=os.environ.get("BADOO_APP_VERSION", "6.2925.0"),
        )
        if os.environ.get("BADOO_UA"):
            values["user_agent"] = os.environ["BADOO_UA"]
        values["redis_url"] = os.environ.get("REDIS_URL", "")
        values["filters_path"] = os.environ.get(
            "BADOO_FILTERS_PATH", ".config/search-filters.json"
        )
        values["autolike_path"] = os.environ.get(
            "AUTOLIKE_PATH", ".config/badoo_bot/autolike.json"
        )
        values["profile_index_path"] = os.environ.get(
            "PROFILE_INDEX_PATH", ".config/badoo_bot/profile-index.json"
        )
        values["photos_dir"] = os.environ.get(
            "PHOTO_LIBRARY_DIR", ".config/badoo_bot/photos"
        )
        values["ollama_host"] = os.environ.get("OLLAMA_HOST", cls.ollama_host)
        values["agent_model"] = os.environ.get("AGENT_MODEL", cls.agent_model)
        values["codex_home"] = os.environ.get("AGENT_CODEX_HOME", "")
        values["watcher_enabled"] = os.environ.get("WATCHER_ENABLED", "0").lower() in {
            "1",
            "true",
            "yes",
        }
        for name, key in (
            ("watcher_poll", "WATCHER_POLL_SECONDS"),
            ("watcher_debounce", "WATCHER_DEBOUNCE_SECONDS"),
            ("watcher_max_wait", "WATCHER_MAX_WAIT_SECONDS"),
            ("inbox_lease", "INBOX_LEASE_SECONDS"),
        ):
            if os.environ.get(key):
                values[name] = float(os.environ[key])
        if os.environ.get("WATCHER_BACKFILL"):
            values["watcher_backfill"] = int(os.environ["WATCHER_BACKFILL"])
        return cls(**values)
