"""Application service for running a complete research request."""
from ai_core.graph.research_graph import build_research_graph

# Compile once and reuse the graph between API requests.
graph = build_research_graph()


def run_deep_research(query: str) -> dict:
    """Run the planner-search-reader-critic-synthesis workflow."""
    query = (query or "").strip()
    if not query:
        raise ValueError("Research query cannot be empty.")

    initial_state = {
        "query": query,
        "subtasks": [],
        "completed": {},
        "current_subtask": None,
        "attempts": {},
        "search_results": [],
        "notes": [],
        "answers": {},
        "critique": {},
    }

    # Six subtasks plus bounded retries need more than LangGraph's default.
    final_state = graph.invoke(initial_state, config={"recursion_limit": 100})

    unique_sources = {}
    for note in final_state.get("notes", []):
        url = note.get("source")
        if url and url not in unique_sources:
            unique_sources[url] = {
                "title": note.get("title", "Untitled source"),
                "url": url,
                "retrieved_page": bool(note.get("retrieved_page")),
            }

    return {
        "query": query,
        "answers": final_state.get("answers", {}),
        "sources": list(unique_sources.values()),
        "subtasks": final_state.get("subtasks", []),
        "completed": final_state.get("completed", {}),
    }
