from ai_core.graph.state import ResearchState


def advance_node(state: ResearchState):
    """Select the next subtask that has not yet been completed."""
    remaining = [
        task for task, done in state.get("completed", {}).items() if not done
    ]
    state["current_subtask"] = remaining[0] if remaining else None
    return state


def route_after_advance(state: ResearchState):
    return "search" if state.get("current_subtask") else "done"
