from ai_core.agents.planner import plan_research


def test_planner_creates_six_clear_subtasks():
    tasks = plan_research("retrieval augmented generation")

    assert len(tasks) == 6
    assert tasks[0] == "Definition and core idea of retrieval augmented generation"
    assert any("Limitations" in task for task in tasks)
    assert any("Future directions" in task for task in tasks)
