"""Source reader: turn search results and user links into attributable notes."""
import logging
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

PAGE_TIMEOUT_SECONDS = 6.0
MAX_PAGE_CHARS = 2400


def _valid_http_url(url: str) -> bool:
    parsed = urlparse(url or "")
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return False
    host = parsed.hostname.lower()
    if host in {"localhost", "127.0.0.1", "::1"} or host.endswith(".localhost"):
        return False
    return True


def _fetch_page_text(url: str) -> str:
    """Fetch a public HTML page and extract readable text."""
    if not _valid_http_url(url):
        return ""

    try:
        with httpx.Client(
            follow_redirects=True,
            timeout=PAGE_TIMEOUT_SECONDS,
            headers={"User-Agent": "DeepResearchAgent/1.0 (+source-reading)"},
        ) as client:
            response = client.get(url)
            response.raise_for_status()

        content_type = response.headers.get("content-type", "").lower()
        if "html" not in content_type:
            return ""

        soup = BeautifulSoup(response.text, "html.parser")
        for element in soup(
            ["script", "style", "nav", "footer", "header", "noscript", "form", "svg"]
        ):
            element.decompose()

        main = soup.find("article") or soup.find("main") or soup.body or soup
        blocks = main.find_all(["h1", "h2", "h3", "p", "li"])
        text = " ".join(
            block.get_text(" ", strip=True)
            for block in blocks
            if block.get_text(" ", strip=True)
        )
        return " ".join(text.split())[:MAX_PAGE_CHARS]
    except (httpx.HTTPError, ValueError) as exc:
        logger.info("Could not retrieve source page %s: %s", url, exc)
        return ""
    except Exception:
        logger.exception("Unexpected error while reading source page: %s", url)
        return ""


def _make_note(result: dict, subtask: str) -> dict | None:
    url = (
        result.get("url")
        or result.get("href")
        or result.get("link")
        or ""
    ).strip()
    if not _valid_http_url(url):
        return None

    title = (result.get("title") or "User-provided source").strip()
    snippet = (
        result.get("snippet")
        or result.get("body")
        or result.get("description")
        or ""
    ).strip()

    page_text = _fetch_page_text(url)
    retrieved_page = len(page_text) >= 80
    evidence = page_text if retrieved_page else snippet
    if len(evidence) < 40:
        return None

    return {
        "subtask": subtask,
        "title": title,
        "evidence": evidence[:MAX_PAGE_CHARS],
        "source": url,
        "retrieved_page": retrieved_page,
    }


def read_sources(
    results: list[dict],
    subtask: str,
    max_sources: int = 6,
) -> list[dict]:
    """Convert search results into source-linked evidence notes.

    Page downloads are concurrent but bounded. If a page cannot be read, a
    sufficiently informative search snippet is retained and labeled as such.
    """
    unique = []
    seen_urls = set()
    for result in results or []:
        url = (
            result.get("url")
            or result.get("href")
            or result.get("link")
            or ""
        ).strip()
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique.append(result)
        if len(unique) >= max_sources:
            break

    with ThreadPoolExecutor(max_workers=min(4, max(1, len(unique)))) as pool:
        notes = list(pool.map(lambda item: _make_note(item, subtask), unique))

    return [note for note in notes if note is not None]
