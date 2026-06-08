from __future__ import annotations

from typing import Literal

from langgraph.graph import END, START, StateGraph

from src.agent.nodes import (
    analyze_data,
    classify_intent,
    finalize_response,
    respond_general,
    run_ad_hoc_sql,
    run_registered_query,
)
from src.agent.state import AgentState


def _route_by_intent(state: AgentState) -> Literal["registered_query", "ad_hoc_sql", "general"]:
    return state.get("intent", "general")


def build_agent():
    graph = StateGraph(AgentState)

    graph.add_node("classify_intent", classify_intent)
    graph.add_node("run_registered_query", run_registered_query)
    graph.add_node("run_ad_hoc_sql", run_ad_hoc_sql)
    graph.add_node("analyze_data", analyze_data)
    graph.add_node("respond_general", respond_general)
    graph.add_node("finalize_response", finalize_response)

    graph.add_edge(START, "classify_intent")
    graph.add_conditional_edges(
        "classify_intent",
        _route_by_intent,
        {
            "registered_query": "run_registered_query",
            "ad_hoc_sql": "run_ad_hoc_sql",
            "general": "respond_general",
        },
    )
    graph.add_edge("run_registered_query", "analyze_data")
    graph.add_edge("run_ad_hoc_sql", "analyze_data")
    graph.add_edge("analyze_data", "finalize_response")
    graph.add_edge("respond_general", "finalize_response")
    graph.add_edge("finalize_response", END)

    return graph.compile()
