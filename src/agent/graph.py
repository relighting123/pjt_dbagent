from __future__ import annotations

from functools import partial

from langgraph.graph import END, StateGraph

from src.agent.nodes import analyze_data_node, execute_query_node, select_query_node
from src.agent.state import AgentState
from src.config.settings import Settings


def build_agent_graph(settings: Settings | None = None):
    settings = settings or Settings()

    graph = StateGraph(AgentState)

    graph.add_node("select_query", partial(select_query_node, settings=settings))
    graph.add_node("execute_query", partial(execute_query_node, settings=settings))
    graph.add_node("analyze_data", partial(analyze_data_node, settings=settings))

    graph.set_entry_point("select_query")
    graph.add_edge("select_query", "execute_query")
    graph.add_edge("execute_query", "analyze_data")
    graph.add_edge("analyze_data", END)

    return graph.compile()
