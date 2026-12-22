from ai_core.graph.state import ResearchState


def search_node(state: ResearchState):
    from ai_core.tools.search import search_web

    subtask = state["current_subtask"]
    state.setdefault("attempts", {})
    state["attempts"][subtask] = state["attempts"].get(subtask, 0) + 1
    state["search_results"] = search_web(subtask)
    return state
