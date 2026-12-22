from types import SimpleNamespace

from ai_core.agents.llm_brain import synthesize_answer


class FakeLLM:
    def __init__(self):
        self.prompt = None

    def invoke(self, prompt):
        self.prompt = prompt
        return SimpleNamespace(content="A concise evidence-based explanation. [1]")


def test_synthesis_uses_evidence_and_appends_source_url():
    task = "Definition of RAG"
    note = {
        "subtask": task,
        "title": "Research paper",
        "evidence": "Retrieval augmented generation combines retrieval with generation. " * 3,
        "source": "https://research.example/paper",
        "retrieved_page": True,
    }
    llm = FakeLLM()

    answer = synthesize_answer(task, [note], llm)

    assert "Retrieval augmented generation combines retrieval" in llm.prompt
    assert "Use ONLY the source evidence" in llm.prompt
    assert "https://research.example/paper" in answer
    assert "### Sources" in answer


def test_synthesis_does_not_call_model_without_evidence():
    class MustNotCall:
        def invoke(self, prompt):
            raise AssertionError("LLM should not be called without evidence")

    answer = synthesize_answer("No sources", [], MustNotCall())

    assert "Insufficient source material" in answer
