from ai_core.graph.state import ResearchState


def reader_node(state: ResearchState):
    from ai_core.agents.reader import read_sources

    current = state["current_subtask"]
    notes = read_sources(state.get("search_results", []), current)

    state.setdefault("notes", [])
    existing = {
        (note.get("subtask"), note.get("source"))
        for note in state["notes"]
    }

    for note in notes:
        key = (note.get("subtask"), note.get("source"))
        if key not in existing:
            state["notes"].append(note)
            existing.add(key)

    return state
