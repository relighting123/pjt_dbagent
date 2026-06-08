from __future__ import annotations

from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from src.config import DatabaseConfig, get_app_config


@lru_cache
def get_engine(db_key: str) -> Engine:
    config = get_app_config()
    if db_key not in config.databases:
        raise KeyError(f"등록되지 않은 데이터베이스: {db_key}")

    db_config: DatabaseConfig = config.databases[db_key]
    return create_engine(
        db_config.connection_string,
        pool_pre_ping=True,
    )
