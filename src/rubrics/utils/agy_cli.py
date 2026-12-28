"""Minimal wrapper class for invoking the local `agy` CLI one-shot."""

from __future__ import annotations

import subprocess
from pathlib import Path


class AgyCLI:
    """Thin client around the local `agy` CLI."""

    def __init__(
        self,
        model: str = "gemini-helium-medium",
        effort: str = "medium",
        timeout: str = "5m",
        skip_permissions: bool = True,
    ) -> None:
        self.model = model
        self.effort = effort
        self.timeout = timeout
        self.skip_permissions = skip_permissions

    def call(
        self,
        prompt: str,
        cwd: Path | str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        """Run a one-shot `agy` CLI call with the configured model."""
        cmd = ["agy", "--model", self.model, "--effort", self.effort]
        if self.skip_permissions:
            cmd.append("--dangerously-skip-permissions")
        cmd.extend(["--print-timeout", self.timeout, "-p", prompt])
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)

    def create_rubric(
        self,
        prompt: str,
        out_path: Path | str,
        cwd: Path | str | None = None,
    ) -> Path:
        """Run `agy` to generate a rubric and ensure `rubric.txt` is written to `out_path`."""
        out_file = Path(out_path)
        work_dir = Path(cwd) if cwd is not None else out_file.parent
        work_dir.mkdir(parents=True, exist_ok=True)
        out_file.parent.mkdir(parents=True, exist_ok=True)

        res = self.call(prompt, cwd=work_dir)
        if res.returncode != 0:
            raise RuntimeError(f"agy failed (rc={res.returncode}): {res.stderr.strip()}")

        staged_rubric = work_dir / "rubric.txt"
        if staged_rubric.is_file():
            content = staged_rubric.read_text(encoding="utf-8").strip()
        else:
            content = res.stdout.strip()

        if not content:
            raise RuntimeError("agy returned an empty rubric and did not write rubric.txt.")

        out_file.write_text(content + "\n", encoding="utf-8")
        return out_file
