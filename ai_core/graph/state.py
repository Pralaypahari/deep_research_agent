from typing import TypedDict


class ResearchState(TypedDict):
    query: str

    # Planning and control
    subtasks: list[str]
    completed: dict[str, bool]
    current_subtask: str | None
    attempts: dict[str, int]

    # Optional URLs supplied by the user and normalized search results
    provided_sources: list[str]
    search_results: list[dict]

    # Evidence notes retain the subtask and exact source URL
    notes: list[dict]

    # Generated output and critic decision
    answers: dict[str, str]
    critique: dict
