"""Production single-LLM structured-output judge for BiomniBench-DA `instruction.md` files."""

from __future__ import annotations

import json
import time
from pathlib import Path

from langchain_core.runnables import Runnable

from rubrics.config import (
    DEFAULT_JUDGE_MODEL,
    DEFAULT_JUDGE_PROVIDER,
    get_openrouter_client,
)
from rubrics.prompts.instruction_judge_prompt import (
    INSTRUCTION_JUDGE_PROMPT,
    make_instruction_user_block,
)
from rubrics.schemas.audit_instruction import INSTRUCTION_CHECK_FIELDS, InstructionAudit

# Production default validated in Experiment 3 (Dev 90.0% / F1 92.8%, Held-Out Eval 90.0% / F1 92.7%)
DEFAULT_INSTRUCTION_EFFORT = "medium"


def score_instruction_audit(audit: InstructionAudit) -> dict:
    """Convert an `InstructionAudit` into a standardized verdict dict (1 `False` = REJECT)."""
    return {
        "passed": audit.passed,
        "failed_checks": audit.failed_checks,
        "checks": audit.checks.model_dump(),
        "fatal_issues": list(audit.fatal_issues),
    }


def build_instruction_judge(
    env_path: Path = Path(".env"),
    effort: str = DEFAULT_INSTRUCTION_EFFORT,
    seed: int = 42,
) -> Runnable:
    """Build a LangChain `with_structured_output(InstructionAudit)` runnable."""
    llm = get_openrouter_client(env_path=env_path, effort=effort)
    if seed != 42:
        llm = llm.bind(seed=seed)
    return llm.with_structured_output(InstructionAudit)


def invoke_instruction_judge(
    judge: Runnable,
    user_msg: str,
    system_prompt: str = INSTRUCTION_JUDGE_PROMPT,
    retries: int = 3,
) -> InstructionAudit:
    """Invoke a `with_structured_output(InstructionAudit)` judge with exponential backoff."""
    msgs = [("system", system_prompt), ("user", user_msg)]
    for attempt in range(retries):
        try:
            return judge.invoke(msgs)
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** (attempt + 1))
    raise RuntimeError("Unreachable")


def judge_instruction(
    paper_text: str,
    dataset_profile: str,
    instruction_md: str,
    judge: Runnable | None = None,
    paper_id: str | None = None,
    task_id: str | None = None,
    out_path: Path | str | None = None,
    retries: int = 3,
    env_path: Path = Path(".env"),
    effort: str = DEFAULT_INSTRUCTION_EFFORT,
    seed: int = 42,
) -> tuple[InstructionAudit, dict]:
    """Run one structured-output judge pass on a single `instruction.md`."""
    if judge is None:
        judge = build_instruction_judge(env_path=env_path, effort=effort, seed=seed)

    user_msg = make_instruction_user_block(
        paper_text=paper_text,
        dataset_profile=dataset_profile,
        instruction_md=instruction_md,
        paper_id=paper_id,
    )
    audit = invoke_instruction_judge(judge, user_msg, retries=retries)
    score = score_instruction_audit(audit)

    if out_path is not None:
        out_file = Path(out_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(
            json.dumps(
                {
                    "task_id": task_id,
                    "paper_id": paper_id,
                    "judge_model": DEFAULT_JUDGE_MODEL,
                    "judge_provider": DEFAULT_JUDGE_PROVIDER,
                    "effort": effort,
                    "seed": seed,
                    "score": score,
                    "audit": audit.model_dump(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    return audit, score
