"""Live web search adapter used by the research graph."""
import logging
from urllib.parse import urlparse

from ddgs import DDGS

logger = logging.getLogger(__name__)


def search_web(query: str, max_results: int = 6) -> list[dict]:
    """Search the public web and normalize results for the reader node.

    DDGS returns keys such as href and body. The rest of this application
    uses one stable schema: title, url and snippet.
    Search failures are logged and returned as an empty list so the graph can
    retry once and then report that evidence was unavailable.
    """
    query = (query or "").strip()
    if not query:
        return []

    try:
        raw_results = DDGS(timeout=10).text(
            query,
            region="in-en",
            safesearch="moderate",
            max_results=max_results,
            backend="auto",
        )
    except Exception:
        logger.exception("Web search failed for query: %s", query)
        return []

    normalized = []
    seen_urls = set()

    for item in raw_results or []:
        url = (item.get("href") or item.get("url") or item.get("link") or "").strip()
        title = (item.get("title") or "Untitled source").strip()
        snippet = (
            item.get("body")
            or item.get("snippet")
            or item.get("description")
            or ""
        ).strip()

        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            continue
        if url in seen_urls:
            continue

        seen_urls.add(url)
        normalized.append({"title": title, "url": url, "snippet": snippet})

    return normalized[:max_results]
