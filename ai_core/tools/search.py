"""Public web search adapter used by the research graph."""
import logging

from ddgs import DDGS

from ai_core.tools.url_validation import is_public_http_url

logger = logging.getLogger(__name__)


def search_web(query: str, max_results: int = 6) -> list[dict]:
    """Search the public web and normalize results to title/url/snippet."""
    query = (query or "").strip()
    if not query:
        return []

    try:
        results = DDGS(timeout=10).text(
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
    for item in results or []:
        url = (
            item.get("href")
            or item.get("url")
            or item.get("link")
            or ""
        ).strip()
        if not is_public_http_url(url) or url in seen_urls:
            continue

        seen_urls.add(url)
        normalized.append({
            "title": (item.get("title") or "Untitled source").strip(),
            "url": url,
            "snippet": (
                item.get("body")
                or item.get("snippet")
                or item.get("description")
                or ""
            ).strip(),
        })

    return normalized[:max_results]
