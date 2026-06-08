from __future__ import annotations

import json
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from src.agent.state import AgentState
from src.config import get_app_config
from src.db.executor import QueryExecutor
from src.llm.http_llm import create_llm


class IntentDecision(BaseModel):
    intent: str = Field(description="registered_query | ad_hoc_sql | general")
    query_id: str | None = Field(default=None, description="등록 쿼리 ID")
    database: str | None = Field(default=None, description="ad_hoc_sql일 때 DB 키")
    sql: str | None = Field(default=None, description="ad_hoc_sql일 때 SQL")
    reason: str = Field(description="선택 이유")


def _query_catalog() -> str:
    config = get_app_config()
    lines = []
    for query in config.queries:
        lines.append(
            f"- id={query.id} | name={query.name} | db={query.database} | {query.description}"
        )
    return "\n".join(lines) if lines else "(등록된 쿼리 없음)"


def _database_catalog() -> str:
    config = get_app_config()
    lines = []
    for key, db in config.databases.items():
        lines.append(f"- id={key} | name={db.name} | {db.description}")
    return "\n".join(lines) if lines else "(등록된 DB 없음)"


def classify_intent(state: AgentState) -> dict[str, Any]:
    llm = create_llm()
    user_question = _latest_user_message(state)

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """당신은 데이터 분석 에이전트의 라우터입니다.
사용자 질문을 보고 아래 중 하나를 선택하세요.

1. registered_query: 사전 등록 쿼리로 답할 수 있는 경우 (query_id 지정)
2. ad_hoc_sql: 등록 쿼리로 부족하지만 SELECT로 답할 수 있는 경우 (database + sql 지정)
3. general: DB 조회 없이 일반 대화

등록 쿼리:
{queries}

등록 DB:
{databases}

ad_hoc_sql일 때는 반드시 SELECT 또는 WITH 로 시작하는 안전한 읽기 전용 SQL만 생성하세요.""",
            ),
            ("human", "{question}"),
        ]
    )

    structured = llm.with_structured_output(IntentDecision)
    decision: IntentDecision = (prompt | structured).invoke(
        {
            "queries": _query_catalog(),
            "databases": _database_catalog(),
            "question": user_question,
        }
    )

    intent = decision.intent if decision.intent in {"registered_query", "ad_hoc_sql", "general"} else "general"

    return {
        "intent": intent,
        "selected_query_id": decision.query_id,
        "selected_database": decision.database,
        "generated_sql": decision.sql,
        "error": None,
    }


def run_registered_query(state: AgentState) -> dict[str, Any]:
    executor = QueryExecutor()
    query_id = state.get("selected_query_id")

    if not query_id:
        return {"error": "실행할 등록 쿼리가 선택되지 않았습니다."}

    try:
        result = executor.execute_registered(query_id)
        return {"query_result": result, "error": None}
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc), "query_result": None}


def run_ad_hoc_sql(state: AgentState) -> dict[str, Any]:
    executor = QueryExecutor()
    database = state.get("selected_database")
    sql = state.get("generated_sql")

    if not database or not sql:
        return {"error": "ad_hoc_sql 실행에 필요한 database 또는 sql이 없습니다."}

    try:
        result = executor.execute_sql(database, sql)
        return {"query_result": result, "error": None}
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc), "query_result": None}


def analyze_data(state: AgentState) -> dict[str, Any]:
    llm = create_llm()
    user_question = _latest_user_message(state)
    query_result = state.get("query_result")

    if not query_result:
        return {"analysis": "조회된 데이터가 없습니다."}

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """당신은 데이터 분석가입니다.
사용자 질문에 맞게 쿼리 결과를 해석하고 인사이트를 한국어로 작성하세요.

포함할 내용:
- 핵심 수치 요약
- 추세/패턴/이상치
- 실행 가능한 제안 (가능하면)

데이터는 JSON과 표 미리보기로 제공됩니다.""",
            ),
            (
                "human",
                """질문: {question}

쿼리 메타:
- database: {database}
- query_id: {query_id}
- row_count: {row_count}
- truncated: {truncated}

데이터(JSON):
{rows}

표 미리보기:
{preview}""",
            ),
        ]
    )

    message = (prompt | llm).invoke(
        {
            "question": user_question,
            "database": query_result.get("database"),
            "query_id": query_result.get("query_id"),
            "row_count": query_result.get("row_count"),
            "truncated": query_result.get("truncated"),
            "rows": json.dumps(query_result.get("rows", [])[:50], ensure_ascii=False, indent=2),
            "preview": query_result.get("preview_markdown", ""),
        }
    )

    return {"analysis": message.content}


def respond_general(state: AgentState) -> dict[str, Any]:
    llm = create_llm()
    user_question = _latest_user_message(state)

    messages = [
        SystemMessage(
            content=(
                "당신은 사내 데이터 분석 도우미입니다. "
                "DB 기반 분석이 필요하면 어떤 데이터를 보면 좋을지 안내하세요."
            )
        ),
        HumanMessage(content=user_question),
    ]
    response = llm.invoke(messages)
    return {"analysis": response.content}


def finalize_response(state: AgentState) -> dict[str, Any]:
    if state.get("error"):
        content = f"오류가 발생했습니다.\n\n{state['error']}"
    else:
        content = state.get("analysis") or "분석 결과를 생성하지 못했습니다."

    return {"messages": [AIMessage(content=content)]}


def _latest_user_message(state: AgentState) -> str:
    for message in reversed(state["messages"]):
        if isinstance(message, HumanMessage):
            return str(message.content)
        if getattr(message, "type", None) == "human":
            return str(message.content)
    return ""
