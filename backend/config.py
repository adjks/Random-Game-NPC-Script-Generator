from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


def _default_backend_dir() -> Path:
    return Path(__file__).resolve().parent


def _env_or_default(name: str, default: str) -> str:
    return os.getenv(name) or default


def _env_or_none(name: str) -> Optional[str]:
    return os.getenv(name) or None


@dataclass
class Settings:
    backend_dir: Path = field(default_factory=_default_backend_dir)
    llm_model_id: Optional[str] = None
    llm_api_key: Optional[str] = None
    llm_base_url: Optional[str] = None
    embedding_model: Optional[str] = None
    qdrant_collection: Optional[str] = None
    short_memory_limit: Optional[int] = None
    status_refresh_seconds: Optional[float] = None

    def __post_init__(self) -> None:
        self.backend_dir = Path(self.backend_dir)
        load_dotenv(self.backend_dir / ".env")
        if self.llm_model_id is None:
            self.llm_model_id = _env_or_default("LLM_MODEL_ID", "gpt-4o-mini")
        if self.llm_api_key is None:
            self.llm_api_key = os.getenv("LLM_API_KEY", "")
        if self.llm_base_url is None:
            self.llm_base_url = _env_or_none("LLM_BASE_URL")
        if self.embedding_model is None:
            self.embedding_model = _env_or_default(
                "EMBEDDING_MODEL", "text-embedding-3-small"
            )
        if self.qdrant_collection is None:
            self.qdrant_collection = _env_or_default(
                "QDRANT_COLLECTION", "cyber_town_memories"
            )
        if self.short_memory_limit is None:
            self.short_memory_limit = int(_env_or_default("SHORT_MEMORY_LIMIT", "10"))
        if self.status_refresh_seconds is None:
            self.status_refresh_seconds = int(
                _env_or_default("STATUS_REFRESH_SECONDS", "30")
            )

    @property
    def data_path(self) -> Path:
        return self.backend_dir / "data.json"

    @property
    def storage_dir(self) -> Path:
        return self.backend_dir / "storage"

    @property
    def sqlite_path(self) -> Path:
        return self.storage_dir / "town.db"

    @property
    def logs_dir(self) -> Path:
        return self.storage_dir / "logs"

    @property
    def qdrant_path(self) -> Path:
        return self.storage_dir / "qdrant"
