"""Prompts and message builders for the single-LLM BiomniBench-DA instruction judge (Experiment 3, v4)."""

from __future__ import annotations

INSTRUCTION_JUDGE_PROMPT = """You are a rigorous, well-calibrated computational biology benchmark auditor evaluating a candidate `instruction.md` using the source paper and `dataset_profile.txt`.

Score each of the 6 binary checks (`true` = PASS, `false` = FAIL).
Any single `false` rejects the instruction, so reserve `false` for substantive, task-breaking defects rather than minor wording imperfections or legitimate open-endedness.

1. zero_spoiler_leakage
   - The instruction must not reveal the paper's empirical conclusions, effect directions, winning hits, or reported statistics/results, and must not instruct the solver to reproduce a specific figure or table from the study or include paper identifiers that give away the answer.

2. grounded_in_dataset_profile
   - The task must be genuinely solvable from the mounted files, and any file descriptions, schema details, column/category references, or study design requirements stated for the analysis must be consistent with `dataset_profile.txt` and the source paper.
   - Note that `dataset_profile.txt` is an automated summary: wide tables may truncate columns, binary or archive containers do not expose internal fields, and row-indexed text tables can show shifted summary scans. Do not fail an instruction solely because a detail is omitted or truncated by the profiler—fail when there is a real contradiction or missing data needed to answer the question.

3. self_contained_unambiguous
   - A bioinformatician who has never seen the paper must be able to understand the biological question, the target cohort/comparison, and what to report without relying on unstated paper-specific rules.
   - Do not penalize open-ended scientific tasks for leaving standard modeling choices (e.g., choice of statistical test, normalization, or significance cutoffs) to the solver.

4. faithful_and_nontrivial
   - The task must reflect a real, substantive analysis from the paper requiring genuine multi-step analytical reasoning and biological interpretation, rather than a trivial lookup or an unfocused exploratory prompt with no clear scientific contrast.

5. fair_not_overprescribed
   - The instruction should define the scientific objective and inputs without dictating a rigid single-tool or arbitrary hyperparameter recipe that excludes valid alternative methods (unless benchmarking named tools is the scientific goal).

6. requires_data_execution
   - The question must require executing code on the mounted data rather than being answerable from general domain knowledge alone.

Populate `fatal_issues` with a concise explanation for every check marked `false`, or an empty list when all checks pass."""


def make_instruction_user_block(
    paper_text: str,
    dataset_profile: str,
    instruction_md: str,
    paper_id: str | None = None,
) -> str:
    """Format paper + dataset_profile + candidate instruction for the instruction judge."""
    paper_hdr = f"=== PAPER (`{paper_id}.txt`) ===" if paper_id else "=== PAPER ==="
    return (
        f"{paper_hdr}\n{paper_text.strip()}\n\n"
        f"=== DATASET PROFILE ===\n{dataset_profile.strip()}\n\n"
        f"=== INSTRUCTION ===\n{instruction_md.strip()}"
    )


def build_instruction_audit_messages(
    paper_text: str,
    dataset_profile: str,
    instruction_md: str,
    paper_id: str | None = None,
) -> list[tuple[str, str]]:
    """Build system + user messages for the single-LLM instruction judge."""
    return [
        ("system", INSTRUCTION_JUDGE_PROMPT),
        (
            "user",
            make_instruction_user_block(
                paper_text=paper_text,
                dataset_profile=dataset_profile,
                instruction_md=instruction_md,
                paper_id=paper_id,
            ),
        ),
    ]
