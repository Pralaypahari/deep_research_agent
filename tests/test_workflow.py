from types import SimpleNamespace

from ai_core.service import run_deep_research
from ai_core.agents import reader
from ai_core.tools import search


class FakeLLM:
    def invoke(self, prompt):
        return SimpleNamespace(content="Answer based on the supplied source evidence. [1]")


def test_complete_graph_researches_each_subtask(monkeypatch):
    results = [
        {
            "title": "Source A",
            "url": "https://source-a.example/research",
            "snippet": "Snippet A with sufficient source evidence. " * 3,
        },
        {
            "title": "Source B",
            "url": "https://source-b.example/research",
            "snippet": "Snippet B with sufficient source evidence. " * 3,
        },
    ]
    monkeypatch.setattr(search, "search_web", lambda query: results)
    monkeypatch.setattr(reader, "is_public_http_url", lambda url: True)
    monkeypatch.setattr(reader, "_fetch_page_text", lambda url: "Fetched source page content. " * 8)
    monkeypatch.setattr("ai_core.llm.get_llm", lambda: FakeLLM())

    result = run_deep_research("Explain a test research topic")

    assert len(result["subtasks"]) == 6
    assert set(result["completed"].values()) == {True}
    assert set(result["answers"]) == set(result["subtasks"])
    assert len(result["sources"]) == 2
    assert all("Sources" in answer for answer in result["answers"].values())


def test_graph_finishes_without_evidence(monkeypatch):
    monkeypatch.setattr(search, "search_web", lambda query: [])
    monkeypatch.setattr(reader, "is_public_http_url", lambda url: True)
    monkeypatch.setattr(reader, "_fetch_page_text", lambda url: "")

    result = run_deep_research("A query with no available source results")

    assert set(result["completed"].values()) == {True}
    assert len(result["answers"]) == 6
    assert result["sources"] == []
    assert all("Insufficient source material" in answer for answer in result["answers"].values())
