"""Source reader: turn search results into attributable evidence notes."""
import logging
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

PAGE_TIMEOUT_SECONDS = 6.0
MAX_PAGE_CHARS = 2400


def _fetch_page_text(url: str) -> str:
    """Fetch a public HTML page and extract readable text."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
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


def read_sources(results: list[dict], subtask: str, max_sources: int = 4) -> list[dict]:
    """Convert search results into source-linked notes for one research subtask.

    Notes preserve the original URL and identify whether page text was
    successfully retrieved. A search snippet is used only as a fallback.
    """
    notes = []
    seen_urls = set()

    for result in results or []:
        url = (
            result.get("url")
            or result.get("href")
            or result.get("link")
            or ""
        ).strip()
        title = (result.get("title") or "Untitled source").strip()
        snippet = (
            result.get("snippet")
            or result.get("body")
            or result.get("description")
            or ""
        ).strip()

        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            continue
        if url in seen_urls:
            continue
        seen_urls.add(url)

        page_text = _fetch_page_text(url)
        retrieved_page = len(page_text) >= 80
        evidence = page_text if retrieved_page else snippet

        if len(evidence) < 40:
            continue

        notes.append(
            {
                "subtask": subtask,
                "title": title,
                "evidence": evidence[:MAX_PAGE_CHARS],
                "source": url,
                "retrieved_page": retrieved_page,
            }
        )
        if len(notes) >= max_sources:
            break

    return notes
