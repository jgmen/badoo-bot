"""Fotos autorizadas que o agente pode mandar no chat.

Ficam numa pasta local (padrão ``.config/badoo_bot/photos``). Cada imagem tem
uma entrada em ``photos.json`` com a descrição feita por IA (``make photos``)
e o hash do arquivo analisado. Só fotos do catálogo, ativadas e com o arquivo
igual ao analisado podem ser enviadas: trocar a imagem exige analisar de novo.
"""

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

CATALOG = "photos.json"
TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}
MAX_BYTES = 10_000_000
ID = r"^[a-z0-9_-]{1,64}$"


class LibraryPhoto(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    id: str = Field(pattern=ID)
    file: str = Field(min_length=1, max_length=255)
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    description: str = Field(min_length=1, max_length=1000)
    tags: list[str] = Field(default_factory=list, max_length=20)
    enabled: bool = True
    analyzed_by: str | None = None
    analyzed_at: int | None = None


class LibraryError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def slug(name: str) -> str:
    value = re.sub(r"[^a-z0-9_-]+", "-", Path(name).stem.lower()).strip("-")
    return (value or "foto")[:64]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class PhotoLibrary:
    def __init__(self, root: str | Path):
        self.root = Path(root) if root else None

    # Arquivos ---------------------------------------------------------------

    def path(self, name: str) -> Path:
        """Caminho de um arquivo da pasta; nunca sai dela."""
        if self.root is None:
            raise LibraryError("PHOTOS_DISABLED", "Pasta de fotos não configurada.")
        if not name or "/" in name or "\\" in name or name.startswith("."):
            raise LibraryError("PHOTO_NOT_FOUND", "Arquivo de foto inválido.")
        path = self.root / name
        if path.suffix.lower() not in TYPES or path.is_symlink():
            raise LibraryError("PHOTO_NOT_FOUND", "Arquivo de foto inválido.")
        return path

    def files(self) -> list[Path]:
        if self.root is None or not self.root.is_dir():
            return []
        return sorted(
            p
            for p in self.root.iterdir()
            if p.is_file()
            and not p.is_symlink()
            and not p.name.startswith(".")
            and p.suffix.lower() in TYPES
        )

    # Catálogo ---------------------------------------------------------------

    def items(self) -> list[dict]:
        if self.root is None:
            return []
        try:
            raw = json.loads((self.root / CATALOG).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        items = []
        for entry in raw.get("items", []) if isinstance(raw, dict) else []:
            try:
                items.append(LibraryPhoto(**entry).model_dump())
            except (TypeError, ValueError):
                continue  # entrada editada à mão e inválida: fica de fora
        return items

    def enabled(self) -> list[dict]:
        return [item for item in self.items() if item["enabled"]]

    def get(self, photo_id: str) -> dict | None:
        return next((item for item in self.items() if item["id"] == photo_id), None)

    def save(self, items: list[dict]) -> None:
        if self.root is None:
            raise LibraryError("PHOTOS_DISABLED", "Pasta de fotos não configurada.")
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        payload = {"items": [LibraryPhoto(**item).model_dump() for item in items]}
        fd, temp = tempfile.mkstemp(dir=self.root, prefix=".photos-", suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
        os.replace(temp, self.root / CATALOG)

    def read(
        self, photo_id: str, require_enabled: bool = True
    ) -> tuple[bytes, str, dict]:
        """Bytes, content-type e entrada de uma foto autorizada."""
        item = self.get(photo_id)
        if item is None or (require_enabled and not item["enabled"]):
            raise LibraryError(
                "PHOTO_NOT_AUTHORIZED", "Foto fora das fotos autorizadas."
            )
        path = self.path(item["file"])
        try:
            if path.stat().st_size > MAX_BYTES:
                raise LibraryError("PHOTO_TOO_LARGE", "A foto passa de 10 MB.")
            data = path.read_bytes()
        except FileNotFoundError:
            raise LibraryError(
                "PHOTO_NOT_FOUND", "O arquivo da foto sumiu da pasta."
            ) from None
        if digest(data) != item["sha256"]:
            raise LibraryError(
                "PHOTO_CHANGED",
                "A foto mudou desde a análise. Rode a análise de novo antes de enviar.",
            )
        return data, TYPES[path.suffix.lower()], item

    def status(self) -> dict:
        """Catálogo e arquivos da pasta ainda sem análise (ou alterados)."""
        items = self.items()
        known = {item["file"]: item["sha256"] for item in items}
        pending = []
        for path in self.files():
            if path.name not in known:
                pending.append(path.name)
                continue
            try:
                if digest(path.read_bytes()) != known[path.name]:
                    pending.append(path.name)
            except OSError:
                continue
        present = {p.name for p in self.files()}
        return {
            "folder": str(self.root) if self.root else None,
            "items": [
                {**item, "missing": item["file"] not in present} for item in items
            ],
            "pending": pending,
        }
