"""Centralized LangChain OpenRouter client with DeepSeek judge defaults baked in."""

from __future__ import annotations

from pathlib import Path

from langchain_openai import ChatOpenAI

from rubrics.utils.env import load_openrouter_key

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_JUDGE_MODEL = "deepseek/deepseek-v4.1-flash"
DEFAULT_JUDGE_PROVIDER = "relace"  # cheapest relace endpoint ($0.15/M in, $0.20/M out; relace/prime retired)
DEFAULT_APP_TITLE = "BiomniBench-DA Rubric Judge"


def get_openrouter_client(env_path: Path = Path(".env")) -> ChatOpenAI:
    """Return a pre-configured `ChatOpenAI` pointed at OpenRouter with all judge defaults baked in."""
    return ChatOpenAI(
        base_url=OPENROUTER_BASE_URL,
        api_key=load_openrouter_key(env_path),
        model=DEFAULT_JUDGE_MODEL,
        temperature=0.0,
        seed=42,
        timeout=90,
        default_headers={"X-Title": DEFAULT_APP_TITLE},
        extra_body={
            "provider": {"only": [DEFAULT_JUDGE_PROVIDER], "allow_fallbacks": False},
            "reasoning": {"effort": "high"},
        },
    )
