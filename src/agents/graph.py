from langgraph.graph import StateGraph, END
from src.agents.nodes import research_agent, drafting_agent, quality_check_agent


def build_graph():
    graph = StateGraph(dict)

    graph.add_node("research", research_agent)
    graph.add_node("draft", drafting_agent)
    graph.add_node("quality_check", quality_check_agent)

    graph.set_entry_point("research")
    graph.add_edge("research", "draft")
    graph.add_edge("draft", "quality_check")
    graph.add_edge("quality_check", END)

    return graph.compile()


# Compiled once at import time, reused across all requests
pipeline = build_graph()
