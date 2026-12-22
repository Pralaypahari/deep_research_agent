"""Groq chat-model configuration."""
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


def get_llm():
    """Create the configured Groq chat model.

    Set GROQ_API_KEY in the environment or .env file. The model can be
    overridden with GROQ_MODEL without changing application code.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Copy .env.example to .env and add "
            "your Groq API key before running a research query."
        )

    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        temperature=0.2,
        api_key=api_key,
    )
