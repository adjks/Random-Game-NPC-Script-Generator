from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.config import Settings


CONFIG_ENV_VARS = (
    "LLM_MODEL_ID",
    "LLM_API_KEY",
    "LLM_BASE_URL",
    "EMBEDDING_MODEL",
    "QDRANT_COLLECTION",
    "SHORT_MEMORY_LIMIT",
    "STATUS_REFRESH_SECONDS",
)


@pytest.fixture(autouse=True)
def clear_config_env(monkeypatch):
    for env_var in CONFIG_ENV_VARS:
        monkeypatch.delenv(env_var, raising=False)


def test_settings_plan_defaults(tmp_path: Path):
    settings = Settings(backend_dir=tmp_path)

    assert settings.llm_model_id == "gpt-4o-mini"
    assert settings.llm_api_key == ""
    assert settings.llm_base_url is None
    assert settings.embedding_model == "text-embedding-3-small"
    assert settings.qdrant_collection == "cyber_town_memories"
    assert settings.short_memory_limit == 10
    assert settings.status_refresh_seconds == 30


def test_settings_defaults_keep_storage_inside_backend(tmp_path: Path):
    settings = Settings(backend_dir=tmp_path)

    assert settings.data_path == tmp_path / "data.json"
    assert settings.storage_dir == tmp_path / "storage"
    assert settings.sqlite_path == tmp_path / "storage" / "town.db"
    assert settings.logs_dir == tmp_path / "storage" / "logs"
    assert settings.qdrant_path == tmp_path / "storage" / "qdrant"
    assert settings.qdrant_collection == "cyber_town_memories"


def test_settings_reads_model_env(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("LLM_MODEL_ID", "test-model")
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    monkeypatch.setenv("LLM_BASE_URL", "https://example.test/v1")

    settings = Settings(backend_dir=tmp_path)

    assert settings.llm_model_id == "test-model"
    assert settings.llm_api_key == "test-key"
    assert settings.llm_base_url == "https://example.test/v1"


def test_settings_treats_empty_base_url_as_absent(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("LLM_BASE_URL", "")

    settings = Settings(backend_dir=tmp_path)

    assert settings.llm_base_url is None


def test_settings_preserves_falsy_constructor_overrides(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("LLM_MODEL_ID", "env-model")
    monkeypatch.setenv("LLM_API_KEY", "env-key")
    monkeypatch.setenv("LLM_BASE_URL", "https://env.test/v1")
    monkeypatch.setenv("EMBEDDING_MODEL", "env-embedding")
    monkeypatch.setenv("QDRANT_COLLECTION", "env_collection")
    monkeypatch.setenv("SHORT_MEMORY_LIMIT", "99")
    monkeypatch.setenv("STATUS_REFRESH_SECONDS", "99")

    settings = Settings(
        backend_dir=tmp_path,
        llm_model_id="",
        llm_api_key="",
        llm_base_url="",
        embedding_model="",
        qdrant_collection="",
        short_memory_limit=0,
        status_refresh_seconds=0,
    )

    assert settings.llm_model_id == ""
    assert settings.llm_api_key == ""
    assert settings.llm_base_url == ""
    assert settings.embedding_model == ""
    assert settings.qdrant_collection == ""
    assert settings.short_memory_limit == 0
    assert settings.status_refresh_seconds == 0
