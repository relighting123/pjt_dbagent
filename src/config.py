from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class LLMSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    llm_base_url: str = Field(default="http://localhost:8000/v1", alias="LLM_BASE_URL")
    llm_api_key: str = Field(default="changeme", alias="LLM_API_KEY")
    llm_model: str = Field(default="default", alias="LLM_MODEL")
    llm_temperature: float = Field(default=0.1, alias="LLM_TEMPERATURE")
    llm_timeout: int = Field(default=120, alias="LLM_TIMEOUT")

    databases_config: str = Field(default="config/databases.yaml", alias="DATABASES_CONFIG")
    queries_config: str = Field(default="config/queries.yaml", alias="QUERIES_CONFIG")


class DatabaseConfig(BaseModel):
    name: str
    description: str = ""
    connection_string: str
    read_only: bool = True


class QueryConfig(BaseModel):
    id: str
    name: str
    description: str = ""
    database: str
    sql: str


class AppConfig(BaseModel):
    databases: dict[str, DatabaseConfig]
    queries: list[QueryConfig]


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"설정 파일을 찾을 수 없습니다: {path}")
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


@lru_cache
def get_settings() -> LLMSettings:
    return LLMSettings()


@lru_cache
def get_app_config() -> AppConfig:
    settings = get_settings()
    root = Path.cwd()

    db_raw = _load_yaml(root / settings.databases_config)
    query_raw = _load_yaml(root / settings.queries_config)

    databases = {
        key: DatabaseConfig(**value)
        for key, value in (db_raw.get("databases") or {}).items()
    }
    queries = [QueryConfig(**item) for item in (query_raw.get("queries") or [])]

    return AppConfig(databases=databases, queries=queries)
