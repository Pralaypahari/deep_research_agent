import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ai_core.service import run_deep_research
from ai_core.tools.url_validation import is_public_http_url

logger = logging.getLogger(__name__)
router = APIRouter()


class ResearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=1000)
    sources: list[str] = Field(default_factory=list, max_length=8)


class SourceItem(BaseModel):
    title: str
    url: str
    retrieved_page: bool


class ResearchResponse(BaseModel):
    query: str
    answers: dict[str, str]
    sources: list[SourceItem]
    subtasks: list[str]
    completed: dict[str, bool]


def validate_source_urls(urls: list[str]) -> list[str]:
    """Reject malformed or non-public URLs before passing them to the reader."""
    result = []
    seen = set()
    for url in urls:
        url = url.strip()
        if not is_public_http_url(url):
            raise HTTPException(
                status_code=422,
                detail=f"Invalid or non-public source URL: {url}",
            )
        if url not in seen:
            seen.add(url)
            result.append(url)
    return result


@router.get("/")
def research_root():
    """Health check for the research API."""
    return {"status": "Research API running"}


@router.post("/query", response_model=ResearchResponse)
def run_research(data: ResearchRequest):
    """Run the research workflow in FastAPI's worker thread pool."""
    query = data.query.strip()
    if len(query) < 3:
        raise HTTPException(
            status_code=422,
            detail="Enter a query with at least 3 characters.",
        )

    sources = validate_source_urls(data.sources)
    try:
        return run_deep_research(query, sources=sources)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        logger.warning("Research configuration error: %s", exc)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Research request failed")
        raise HTTPException(
            status_code=502,
            detail="The research workflow failed. Check backend logs for details.",
        ) from exc
