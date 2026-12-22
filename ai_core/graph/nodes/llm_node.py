from ai_core.graph.state import ResearchState
from ai_core.agents.llm_brain import synthesize_answer


def synthesizer_node(state: ResearchState):
    subtask = state["current_subtask"]
    notes = [
        note for note in state.get("notes", [])
        if note.get("subtask") == subtask
    ]

    # Avoid creating an LLM client when there is no retrieved evidence.
    if not notes:
        answer = synthesize_answer(subtask=subtask, notes=[], llm=None)
    else:
        from ai_core.llm import get_llm

        answer = synthesize_answer(
            subtask=subtask,
            notes=notes,
            llm=get_llm(),
        )

    state.setdefault("answers", {})[subtask] = answer
    return state
