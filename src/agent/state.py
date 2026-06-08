from __future__ import annotations

from typing import Annotated, Any, Literal, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    intent: Literal["registered_query", "ad_hoc_sql", "general"]
    selected_query_id: str | None
    selected_database: str | None
    generated_sql: str | None
    query_result: dict[str, Any] | None
    analysis: str | None
    error: str | None
