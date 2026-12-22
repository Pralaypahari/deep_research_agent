from ai_core.graph.state import ResearchState


def search_node(state: ResearchState):
    from ai_core.tools.search import search_web

    subtask = state["current_subtask"]
    state.setdefault("attempts", {})
    state["attempts"][subtask] = state["attempts"].get(subtask, 0) + 1

    results = search_web(subtask)
    seen_urls = {
        item.get("url") for item in results if item.get("url")
    }

    # User-supplied URLs are included as first-class sources, even when the
    # metasearch engine does not return them.
    for url in state.get("provided_sources", []):
        if url not in seen_urls:
            results.insert(0, {"title": "User-provided source", "url": url, "snippet": ""})
            seen_urls.add(url)

    state["search_results"] = results
    return state
