"""Source reader: turn search results and user links into attributable notes."""
import logging
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

from ai_core.tools.url_validation import is_public_http_url

logger = logging.getLogger(__name__)

PAGE_TIMEOUT_SECONDS = 6.0
MAX_PAGE_CHARS = 2400
MAX_REDIRECTS = 3


def _fetch_page_text(url: str) -> str:
    """Fetch a public HTML page and extract readable text.

    Redirects are handled manually so every redirect destination is checked
    before another request is issued.
    """
    if not is_public_http_url(url):
        return ""

    try:
        current_url = url
        with httpx.Client(
            follow_redirects=False,
            timeout=PAGE_TIMEOUT_SECONDS,
            headers={"User-Agent": "DeepResearchAgent/1.0 (+source-reading)"},
        ) as client:
            for _ in range(MAX_REDIRECTS + 1):
                if not is_public_http_url(current_url):
                    return ""
                response = client.get(current_url)

                if response.is_redirect:
                    location = response.headers.get("location")
                    if not location:
                        return ""
                    next_url = urljoin(str(response.url), location)
                    if not is_public_http_url(next_url):
                        logger.warning("Blocked non-public redirect target: %s", next_url)
                        return ""
                    current_url = next_url
                    continue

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

            logger.info("Too many redirects while reading %s", url)
            return ""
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
    if not is_public_http_url(url):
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
        if url and url not in seen_urls and is_public_http_url(url):
            seen_urls.add(url)
            unique.append(result)
        if len(unique) >= max_sources:
            break

    if not unique:
        return []

    with ThreadPoolExecutor(max_workers=min(4, len(unique))) as pool:
        notes = list(pool.map(lambda item: _make_note(item, subtask), unique))

    return [note for note in notes if note is not None]
