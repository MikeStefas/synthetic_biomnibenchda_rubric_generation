"""Centralized LangChain OpenRouter client with DeepSeek judge defaults baked in."""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

from langchain_openai import ChatOpenAI

from rubrics.utils.env import load_openrouter_key

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
OPENROUTER_DECISIONS_URL = f"{OPENROUTER_BASE_URL}/decisions"
DEFAULT_JUDGE_MODEL = "deepseek/deepseek-v4.1-flash-1214"
DEFAULT_JUDGE_PROVIDER: str | None = "primalabs/mxfp4"
DEFAULT_DECISION_MODEL = "perplexity/pplx-decider-flash-v1.3:free"
DEFAULT_APP_TITLE = "BiomniBench-DA Rubric Judge"


class OpenRouterDecisionClient:
    """Minimal client for OpenRouter's System One Decisions API (`/api/v1/decisions`)."""

    def __init__(self, api_key: str, model: str = DEFAULT_DECISION_MODEL, timeout: int = 30) -> None:
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def decide(self, state: str, questions: dict[str, dict]) -> dict:
        """Evaluate `questions` against `state` in a single forward pass."""
        payload = json.dumps({"model": self.model, "state": state, "questions": questions}).encode("utf-8")
        req = urllib.request.Request(
            OPENROUTER_DECISIONS_URL,
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "X-Title": DEFAULT_APP_TITLE,
            },
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read())


def get_decision_client(
    model: str = DEFAULT_DECISION_MODEL,
    env_path: Path = Path(".env"),
    timeout: int = 30,
) -> OpenRouterDecisionClient:
    """Return a pre-configured `OpenRouterDecisionClient` pointed at OpenRouter `/api/v1/decisions`."""
    return OpenRouterDecisionClient(api_key=load_openrouter_key(env_path), model=model, timeout=timeout)


def get_openrouter_client(env_path: Path = Path(".env"), effort: str = "low") -> ChatOpenAI:
    """Return a pre-configured `ChatOpenAI` pointed at OpenRouter with all judge defaults baked in."""
    extra_body: dict = {"reasoning": {"effort": effort}}
    if DEFAULT_JUDGE_PROVIDER:
        extra_body["provider"] = {"only": [DEFAULT_JUDGE_PROVIDER], "allow_fallbacks": False}
    return ChatOpenAI(
        base_url=OPENROUTER_BASE_URL,
        api_key=load_openrouter_key(env_path),
        model=DEFAULT_JUDGE_MODEL,
        temperature=0.0,
        seed=42,
        timeout=180,
        max_tokens=20000,
        default_headers={"X-Title": DEFAULT_APP_TITLE},
        extra_body=extra_body,
    )
