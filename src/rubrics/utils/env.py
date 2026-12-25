"""Environment-variable helpers for loading API keys from `.env`."""

from __future__ import annotations

import os
from pathlib import Path


def load_openrouter_key(env_path: Path = Path(".env")) -> str:
    """Load OPENROUTER_API_KEY from `.env` (taking precedence over stale exports) or environment."""
    if env_path.is_file():
        for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ[k.strip()] = v.strip().strip('"').strip("'")
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY missing in .env or environment.")
    return key
