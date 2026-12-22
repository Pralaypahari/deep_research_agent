"""Public web search adapter used by the research graph."""
import logging
from urllib.parse import urlparse

from ddgs import DDGS

logger = logging.getLogger(__name__)


def _valid_http_url(url: str) -> bool:
    parsed = urlparse(url or "")
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def search_web(query: str, max_results: int = 6) -> list[dict]:
    """Search the public web and normalize results to title/url/snippet."""
    query = (query or "").strip()
    if not query:
        return []

    try:
        with DDGS(timeout=10) as search_client:
            raw_results = search_client.text(
                query,
                region="in-en",
                safesearch="moderate",
                max_results=max_results,
            )
    except Exception:
        logger.exception("Web search failed for query: %s", query)
        return []

    normalized = []
    seen_urls = set()
    for item in raw_results or []:
        url = (
            item.get("href")
            or item.get("url")
            or item.get("link")
            or ""
        ).strip()
        if not _valid_http_url(url) or url in seen_urls:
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
