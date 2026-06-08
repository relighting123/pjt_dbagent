from __future__ import annotations

import json
import re
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from src.agent.prompts import ANALYSIS_SYSTEM, QUERY_SELECTION_SYSTEM
from src.agent.state import AgentState
from src.config.settings import Settings
from src.db.oracle_client import OracleClient
from src.llm.sarang_llm import get_sarang_llm


def _extract_json(text: str) -> dict[str, Any]:
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError("LLM 응답에서 JSON을 찾을 수 없습니다.")
    return json.loads(match.group())


def _build_query_catalog(settings: Settings) -> str:
    config = settings.load_queries()
    queries = config.get("queries", {})
    descriptions = config.get("descriptions", {})
    lines = []
    for name, sql in queries.items():
        desc = descriptions.get(name, "")
        lines.append(f"### {name}\n설명: {desc}\n```sql\n{sql.strip()}\n```")
    return "\n\n".join(lines) if lines else "_사전 정의 쿼리 없음_"


def select_query_node(state: AgentState, settings: Settings) -> dict:
    llm = get_sarang_llm(settings)
    catalog = _build_query_catalog(settings)
    predefined = settings.load_queries().get("queries", {})

    response = llm.invoke(
        [
            SystemMessage(content=QUERY_SELECTION_SYSTEM.format(query_catalog=catalog)),
            HumanMessage(content=state["user_question"]),
        ]
    )
    parsed = _extract_json(response.content)

    query_name = parsed.get("query_name", "custom")
    sql = parsed.get("sql", "").strip()

    if query_name != "custom" and query_name in predefined:
        sql = predefined[query_name].strip()

    if not sql.upper().startswith("SELECT"):
        return {
            "error": "SELECT 쿼리만 실행할 수 있습니다.",
            "selected_query_name": query_name,
            "sql": sql,
        }

    return {
        "selected_query_name": query_name,
        "sql": sql,
        "error": "",
    }


def execute_query_node(state: AgentState, settings: Settings) -> dict:
    if state.get("error"):
        return {}

    client = OracleClient(settings)
    try:
        result = client.execute(state["sql"])
        return {
            "query_result": {
                "columns": result.columns,
                "rows": result.rows,
                "row_count": result.row_count,
                "truncated": result.truncated,
                "markdown": result.to_markdown(),
                "summary": result.to_summary(),
            },
            "error": "",
        }
    except Exception as exc:
        return {"error": f"DB 조회 실패: {exc}", "query_result": None}


def analyze_data_node(state: AgentState, settings: Settings) -> dict:
    if state.get("error"):
        analysis = f"분석을 수행할 수 없습니다.\n\n오류: {state['error']}"
        return {
            "analysis": analysis,
            "messages": [AIMessage(content=analysis)],
        }

    query_result = state.get("query_result") or {}
    llm = get_sarang_llm(settings)

    context = (
        f"## 사용자 질문\n{state['user_question']}\n\n"
        f"## 실행 SQL\n```sql\n{state['sql']}\n```\n\n"
        f"## 조회 요약\n{query_result.get('summary', '')}\n\n"
        f"## 조회 데이터\n{query_result.get('markdown', '')}"
    )

    response = llm.invoke(
        [
            SystemMessage(content=ANALYSIS_SYSTEM),
            HumanMessage(content=context),
        ]
    )

    analysis = response.content
    final = (
        f"### 분석 결과\n{analysis}\n\n"
        f"---\n"
        f"**실행 쿼리** (`{state.get('selected_query_name', 'custom')}`)\n"
        f"```sql\n{state['sql']}\n```\n\n"
        f"**조회 행 수**: {query_result.get('row_count', 0)}"
    )

    return {
        "analysis": analysis,
        "messages": [AIMessage(content=final)],
    }
