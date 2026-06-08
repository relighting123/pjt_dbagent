from __future__ import annotations

import json
from typing import Any

import pandas as pd
from sqlalchemy import text

from src.config import QueryConfig, get_app_config
from src.db.connection import get_engine


class QueryExecutor:
    """설정된 DB에서 쿼리를 실행합니다."""

    def __init__(self, row_limit: int = 500) -> None:
        self.row_limit = row_limit
        self._config = get_app_config()

    def list_queries(self) -> list[QueryConfig]:
        return self._config.queries

    def get_query(self, query_id: str) -> QueryConfig:
        for query in self._config.queries:
            if query.id == query_id:
                return query
        raise KeyError(f"등록되지 않은 쿼리: {query_id}")

    def execute_registered(self, query_id: str) -> dict[str, Any]:
        query = self.get_query(query_id)
        return self.execute_sql(query.database, query.sql, source_query_id=query_id)

    def execute_sql(
        self,
        database: str,
        sql: str,
        *,
        source_query_id: str | None = None,
    ) -> dict[str, Any]:
        if database not in self._config.databases:
            raise KeyError(f"등록되지 않은 데이터베이스: {database}")

        db_config = self._config.databases[database]
        if db_config.read_only and not _is_read_only_sql(sql):
            raise ValueError("read_only DB에서는 SELECT 계열만 실행할 수 있습니다.")

        engine = get_engine(database)
        with engine.connect() as conn:
            df = pd.read_sql(text(sql), conn)

        if len(df) > self.row_limit:
            df = df.head(self.row_limit)
            truncated = True
        else:
            truncated = False

        return {
            "database": database,
            "query_id": source_query_id,
            "row_count": len(df),
            "truncated": truncated,
            "columns": list(df.columns),
            "rows": json.loads(df.to_json(orient="records", date_format="iso")),
            "preview_markdown": df.head(20).to_markdown(index=False),
        }


def _is_read_only_sql(sql: str) -> bool:
    normalized = " ".join(sql.strip().upper().split())
    forbidden = ("INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE", "GRANT", "REVOKE")
    if not (normalized.startswith("SELECT") or normalized.startswith("WITH")):
        return False
    return not any(token in normalized for token in forbidden)
