from ai_core.graph.nodes.advance_node import advance_node, route_after_advance
from ai_core.graph.nodes.critic_node import critic_node
from ai_core.graph.nodes.planner_node import planner_node


def test_planner_initializes_attempts_and_completion_state():
    state = {"query": "large language models"}

    result = planner_node(state)

    assert len(result["subtasks"]) == 6
    assert result["current_subtask"] == result["subtasks"][0]
    assert all(value == 0 for value in result["attempts"].values())
    assert all(value is False for value in result["completed"].values())


def test_critic_keeps_current_task_stable_when_advancing():
    current = "Current task"
    state = {
        "current_subtask": current,
        "notes": [
            {"subtask": current, "source": "https://source-a.example"},
            {"subtask": current, "source": "https://source-b.example"},
        ],
        "attempts": {current: 1},
        "completed": {current: False, "Next task": False},
    }

    result = critic_node(state)

    assert result["critique"]["action"] == "continue"
    assert result["current_subtask"] == current
    assert result["completed"][current] is True


def test_advance_selects_next_unfinished_task():
    state = {
        "current_subtask": "First",
        "completed": {"First": True, "Second": False},
    }

    result = advance_node(state)

    assert result["current_subtask"] == "Second"
    assert route_after_advance(result) == "search"


def test_advance_ends_when_all_tasks_are_complete():
    state = {
        "current_subtask": "Last",
        "completed": {"Last": True},
    }

    result = advance_node(state)

    assert result["current_subtask"] is None
    assert route_after_advance(result) == "done"
