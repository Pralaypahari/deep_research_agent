from ai_core.tools import search


class FakeDDGS:
    def __init__(self, **kwargs):
        self.kwargs = kwargs

    def text(self, query, **kwargs):
        return [
            {
                "title": "First",
                "href": "https://one.example/article",
                "body": "First search snippet",
            },
            {
                "title": "Duplicate",
                "href": "https://one.example/article",
                "body": "Duplicate URL",
            },
            {
                "title": "Second",
                "href": "https://two.example/article",
                "body": "Second search snippet",
            },
        ]


def test_search_normalizes_ddgs_results_and_removes_duplicates(monkeypatch):
    monkeypatch.setattr(search, "DDGS", FakeDDGS)
    monkeypatch.setattr(search, "is_public_http_url", lambda url: True)

    results = search.search_web("test question")

    assert len(results) == 2
    assert results[0] == {
        "title": "First",
        "url": "https://one.example/article",
        "snippet": "First search snippet",
    }


def test_search_returns_empty_for_blank_query():
    assert search.search_web("   ") == []
