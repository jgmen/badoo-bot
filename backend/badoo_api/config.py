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
        return cls(**values)
