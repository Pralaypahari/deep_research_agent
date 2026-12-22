from ai_core.agents import reader


def test_reader_accepts_ddgs_href_and_body_fields(monkeypatch):
    monkeypatch.setattr(reader, "is_public_http_url", lambda url: True)
    monkeypatch.setattr(
        reader,
        "_fetch_page_text",
        lambda url: "Extracted page evidence. " * 8,
    )
    results = [{
        "title": "Example result",
        "href": "https://research.example/article",
        "body": "A search snippet.",
    }]

    notes = reader.read_sources(results, "Research subtask")

    assert len(notes) == 1
    assert notes[0]["source"] == "https://research.example/article"
    assert notes[0]["retrieved_page"] is True
    assert notes[0]["subtask"] == "Research subtask"


def test_reader_falls_back_to_a_long_search_snippet(monkeypatch):
    monkeypatch.setattr(reader, "is_public_http_url", lambda url: True)
    monkeypatch.setattr(reader, "_fetch_page_text", lambda url: "")
    snippet = "This is a sufficiently long source snippet for the reader to retain as evidence. " * 2

    notes = reader.read_sources(
        [{"title": "Search result", "url": "https://research.example/page", "snippet": snippet}],
        "A subtask",
    )

    assert len(notes) == 1
    assert notes[0]["retrieved_page"] is False
    assert notes[0]["evidence"] == snippet.strip()


def test_reader_skips_unreadable_source_without_snippet(monkeypatch):
    monkeypatch.setattr(reader, "is_public_http_url", lambda url: True)
    monkeypatch.setattr(reader, "_fetch_page_text", lambda url: "")

    notes = reader.read_sources(
        [{"title": "No extract", "url": "https://research.example/page", "snippet": ""}],
        "A subtask",
    )

    assert notes == []
