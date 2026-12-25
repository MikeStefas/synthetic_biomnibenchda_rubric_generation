"""Minimal wrapper class for invoking the local `agy` CLI one-shot."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from rubrics.evals.llm_scorer_rubric import score_rubric_comparison
from rubrics.prompts.rubric_judge_prompt import build_rubric_comparison_messages
from rubrics.schemas.rubric_comparison import RubricComparison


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

    def judge_rubric(
        self,
        instruction_md: str,
        real_rubric_txt: str,
        synth_rubric_txt: str,
        out_path: Path | str | None = None,
        cwd: Path | str | None = None,
        dataset_profile: str | None = None,
        task_id: str | None = None,
    ) -> tuple[RubricComparison, dict]:
        """Run `agy` with the 8-check binary-checklist judge and return `(comparison, score)`."""
        msgs = build_rubric_comparison_messages(
            instruction_md=instruction_md,
            real_rubric_txt=real_rubric_txt,
            synth_rubric_txt=synth_rubric_txt,
            task_id=task_id,
            dataset_profile=dataset_profile,
        )
        schema_json = json.dumps(RubricComparison.model_json_schema(), indent=2)
        prompt = (
            f"{msgs[0]['content']}\n\n"
            f"{msgs[1]['content']}\n\n"
            "Respond with ONLY a raw JSON object (no markdown fences, no commentary) matching this exact schema:\n"
            f"{schema_json}"
        )

        work_dir = Path(cwd) if cwd is not None else (Path(out_path).parent if out_path else None)
        if work_dir is not None:
            work_dir.mkdir(parents=True, exist_ok=True)

        res = self.call(prompt, cwd=work_dir)
        if res.returncode != 0:
            raise RuntimeError(f"agy judge failed (rc={res.returncode}): {res.stderr.strip()}")

        raw = res.stdout.strip()
        # Strip optional ```json ... ``` fences if the CLI wraps its output
        m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", raw, flags=re.DOTALL)
        if m:
            raw = m.group(1).strip()
        elif "{" in raw and "}" in raw:
            raw = raw[raw.index("{") : raw.rindex("}") + 1]

        if not raw:
            raise RuntimeError("agy judge returned empty output.")

        comparison = RubricComparison.model_validate_json(raw)
        score = score_rubric_comparison(comparison)

        if out_path is not None:
            out_file = Path(out_path)
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_text(
                json.dumps(
                    {
                        "task_id": task_id,
                        "judge_model": self.model,
                        "score": score,
                        "comparison": comparison.model_dump(),
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )

        return comparison, score
