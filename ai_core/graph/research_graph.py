from langgraph.graph import END, StateGraph

from ai_core.graph.state import ResearchState
from ai_core.graph.nodes.search_node import search_node
from ai_core.graph.nodes.reader_node import reader_node
from ai_core.graph.nodes.critic_node import critic_node
from ai_core.graph.nodes.decision_node import should_retry
from ai_core.graph.nodes.planner_node import planner_node
from ai_core.graph.nodes.llm_node import synthesizer_node
from ai_core.graph.nodes.advance_node import advance_node, route_after_advance


def build_research_graph():
    graph = StateGraph(ResearchState)

    graph.add_node("planner", planner_node)
    graph.add_node("search", search_node)
    graph.add_node("read", reader_node)
    graph.add_node("critic", critic_node)
    graph.add_node("synthesis", synthesizer_node)
    graph.add_node("advance", advance_node)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "search")
    graph.add_edge("search", "read")
    graph.add_edge("read", "critic")

    # Critique runs before synthesis. Weak evidence gets one bounded retry.
    # Both continue and accept must pass through synthesis before advancing.
    graph.add_conditional_edges(
        "critic",
        should_retry,
        {
            "retry": "search",
            "continue": "synthesis",
            "accept": "synthesis",
        },
    )
    graph.add_edge("synthesis", "advance")
    graph.add_conditional_edges(
        "advance",
        route_after_advance,
        {"search": "search", "done": END},
    )

    return graph.compile()
