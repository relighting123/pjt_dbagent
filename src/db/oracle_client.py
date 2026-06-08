from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import oracledb
import pandas as pd

from src.config.settings import Settings


@dataclass
class QueryResult:
    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int
    truncated: bool = False

    def to_markdown(self, max_rows: int = 50) -> str:
        if not self.rows:
            return "_조회 결과 없음_"
        df = pd.DataFrame(self.rows)
        display = df.head(max_rows)
        md = display.to_markdown(index=False)
        if self.truncated or len(self.rows) > max_rows:
            md += f"\n\n_(총 {self.row_count}행, 일부만 표시)_"
        return md

    def to_summary(self) -> str:
        if not self.rows:
            return "조회 결과가 없습니다."
        return (
            f"컬럼: {', '.join(self.columns)}\n"
            f"행 수: {self.row_count}"
            + (" (상한 초과로 잘림)" if self.truncated else "")
        )


class OracleClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        if settings.tns_admin:
            os.environ["TNS_ADMIN"] = settings.tns_admin

    def _connect(self) -> oracledb.Connection:
        dsn = self._settings.yeoro_db_dsn or self._settings.yeoro_db_tns
        if not dsn:
            raise ValueError("YEORO_DB_TNS 또는 YEORO_DB_DSN 중 하나를 설정해야 합니다.")
        return oracledb.connect(
            user=self._settings.yeoro_db_user,
            password=self._settings.yeoro_db_password,
            dsn=dsn,
        )

    def execute(self, sql: str, params: dict[str, Any] | None = None) -> QueryResult:
        max_rows = self._settings.max_query_rows + 1
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, params or {})
                columns = [col[0] for col in cursor.description or []]
                raw_rows = cursor.fetchmany(max_rows)

        truncated = len(raw_rows) > self._settings.max_query_rows
        if truncated:
            raw_rows = raw_rows[: self._settings.max_query_rows]

        rows = [dict(zip(columns, row)) for row in raw_rows]
        return QueryResult(
            columns=columns,
            rows=rows,
            row_count=len(rows),
            truncated=truncated,
        )

    def test_connection(self) -> bool:
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1 FROM DUAL")
                return cursor.fetchone()[0] == 1
