from __future__ import annotations

import unittest
from pathlib import Path

from scripts.init_sample_db import main as init_sample_db
from src.db.executor import QueryExecutor


class QueryExecutorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        init_sample_db()
        assert Path("data/sample.db").exists()

    def test_registered_query(self) -> None:
        executor = QueryExecutor()
        result = executor.execute_registered("monthly_sales")

        self.assertEqual(result["database"], "sample")
        self.assertGreater(result["row_count"], 0)
        self.assertIn("month", result["columns"])

    def test_read_only_guard(self) -> None:
        executor = QueryExecutor()
        with self.assertRaises(ValueError):
            executor.execute_sql("sample", "DELETE FROM orders")


if __name__ == "__main__":
    unittest.main()
