from ai_core.graph.state import ResearchState
from ai_core.agents.planner import plan_research


def planner_node(state: ResearchState):
    subtasks = plan_research(state["query"])

    state["subtasks"] = subtasks
    state["completed"] = {task: False for task in subtasks}
    state["current_subtask"] = subtasks[0] if subtasks else None
    state["attempts"] = {task: 0 for task in subtasks}
    state["provided_sources"] = state.get("provided_sources", [])
    state["search_results"] = []
    state["notes"] = []
    state["answers"] = {}
    state["critique"] = {}

    return state
