"""Informações fornecidas pelo operador; não são respostas prontas."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


class AuthorizedAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    id: str = Field(pattern=r"^[a-z0-9_-]{1,64}$")
    title: str = Field(min_length=1, max_length=100)
    situation: str = Field(min_length=3, max_length=1000)
    information: str = Field(min_length=1, max_length=2000)
    conditions: str = Field(default="", max_length=1000)
    kind: Literal["guidance", "exact", "photo_request"] = "guidance"
    # Fotos autorizadas (ids de photos.json) que o agente pode anexar.
    # Vazio num pedido de foto libera todas as fotos ativadas da pasta.
    photos: list[Annotated[str, Field(pattern=r"^[a-z0-9_-]{1,64}$")]] = Field(
        default_factory=list, max_length=20
    )
    review: bool = True
    enabled: bool = True


class AuthorizedAnswers(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: list[AuthorizedAnswer] = Field(default_factory=list, max_length=50)
