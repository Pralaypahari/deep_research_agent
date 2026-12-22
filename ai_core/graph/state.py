from typing import TypedDict


class ResearchState(TypedDict):
    query: str

    # Planning and control
    subtasks: list[str]
    completed: dict[str, bool]
    current_subtask: str | None
    attempts: dict[str, int]

    # Retrieval and evidence
    search_results: list[dict]
    notes: list[dict]

    # Generated output and critic decision
    answers: dict[str, str]
    critique: dict
