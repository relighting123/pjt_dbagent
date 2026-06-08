from __future__ import annotations

import argparse
import sys

from dotenv import load_dotenv

from src.agent.graph import build_agent_graph
from src.config.settings import get_settings
from src.db.oracle_client import OracleClient


def run_analysis(question: str) -> str:
    settings = get_settings()
    graph = build_agent_graph(settings)

    result = graph.invoke(
        {
            "messages": [],
            "user_question": question,
            "selected_query_name": "",
            "sql": "",
            "query_result": None,
            "analysis": "",
            "error": "",
        }
    )

    messages = result.get("messages", [])
    if messages:
        return messages[-1].content
    return result.get("analysis", "분석 결과가 없습니다.")


def test_db_connection() -> None:
    settings = get_settings()
    client = OracleClient(settings)
    if client.test_connection():
        print("Yeoro DB 연결 성공")
    else:
        print("Yeoro DB 연결 실패")
        sys.exit(1)


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(description="Yeoro DB LangGraph i-agent")
    parser.add_argument(
        "question",
        nargs="?",
        help="분석할 질문 (예: '최근 테이블별 데이터 건수를 알려줘')",
    )
    parser.add_argument(
        "--test-db",
        action="store_true",
        help="DB 연결만 테스트",
    )
    args = parser.parse_args()

    if args.test_db:
        test_db_connection()
        return

    if not args.question:
        parser.print_help()
        sys.exit(1)

    print(run_analysis(args.question))


if __name__ == "__main__":
    main()
