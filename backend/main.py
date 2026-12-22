import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.research import router as research_router

app = FastAPI(
    title="Deep Research Agent Backend",
    version="1.1.0",
    description="Multi-stage research workflow with source-linked evidence and LLM synthesis.",
)

origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://127.0.0.1:5500,http://localhost:5500",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(research_router, prefix="/research")


@app.get("/")
def root():
    return {"status": "Backend running", "service": "Deep Research Agent"}
