from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    user_question: str
    selected_query_name: str
    sql: str
    query_result: dict[str, Any] | None
    analysis: str
    error: str
