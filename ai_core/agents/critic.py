"""Evidence-aware critic for the research workflow."""

MIN_NOTES = 2
MAX_SEARCH_ATTEMPTS = 2


def critique(state: dict) -> dict:
    """Decide whether a subtask needs another search or can be closed."""
    current = state.get("current_subtask")
    if not current:
        return {"action": "accept", "reason": "No pending subtask"}

    notes = [
        note for note in state.get("notes", [])
        if note.get("subtask") == current and note.get("source")
    ]
    attempts = state.get("attempts", {}).get(current, 0)

    if len(notes) < MIN_NOTES and attempts < MAX_SEARCH_ATTEMPTS:
        return {
            "action": "retry",
            "reason": (
                f"Only {len(notes)} usable source note(s) were collected; "
                "perform one more search."
            ),
            "next_subtask": current,
        }

    state.setdefault("completed", {})[current] = True
    remaining = [
        task for task, done in state.get("completed", {}).items() if not done
    ]

    if remaining:
        return {
            "action": "continue",
            "reason": "Current subtask reviewed; move to the next subtask.",
            "next_subtask": remaining[0],
        }

    return {
        "action": "accept",
        "reason": "All planned subtasks have been reviewed.",
    }
