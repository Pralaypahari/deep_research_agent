from ai_core.agents.critic import critique


def test_critic_retries_when_evidence_is_insufficient():
    task = "How the system works"
    state = {
        "current_subtask": task,
        "notes": [{"subtask": task, "source": "https://a.example"}],
        "attempts": {task: 1},
        "completed": {task: False},
    }

    verdict = critique(state)

    assert verdict["action"] == "retry"
    assert verdict["next_subtask"] == task
    assert state["completed"][task] is False


def test_critic_advances_after_retry_limit():
    task = "How the system works"
    state = {
        "current_subtask": task,
        "notes": [],
        "attempts": {task: 2},
        "completed": {task: False, "Benefits": False},
    }

    verdict = critique(state)

    assert verdict["action"] == "continue"
    assert verdict["next_subtask"] == "Benefits"
    assert state["completed"][task] is True


def test_critic_accepts_when_all_subtasks_are_done():
    task = "Final task"
    state = {
        "current_subtask": task,
        "notes": [
            {"subtask": task, "source": "https://a.example"},
            {"subtask": task, "source": "https://b.example"},
        ],
        "attempts": {task: 1},
        "completed": {task: False},
    }

    verdict = critique(state)

    assert verdict["action"] == "accept"
    assert state["completed"][task] is True
