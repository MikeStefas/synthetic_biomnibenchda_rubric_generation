"""Prompt templates for per-criterion binary checklist LLM-as-a-judge rubric evaluation."""

from __future__ import annotations

from rubrics.prompts.rubric_generator_prompt import extract_instruction_core

JUDGE_SYSTEM_PROMPT = """You are a strict biomedical benchmark auditor evaluating a **candidate synthetic rubric** against the **ground-truth human BiomniBench-DA rubric** (and, when provided, the verified on-disk `<dataset_profile>`) for the exact same task.

Your job is to produce a **skeptical, strict, low-variance binary checklist audit** (`true` / `false` with one concise line of evidence BEFORE each boolean) to determine whether the synthetic rubric is truly ready for GRPO RL reward grading. **Skeptical tie-break rule**: default to `false` when evidence is ambiguous, borderline, or missing explicit proof in the rubric text; inspect every `[A]` sentence independently for hidden unasked extras, `BOTH`-when-`EITHER` rules, brittle ID lists, and prose-only criteria.

## Step 1 — Per-Criterion Binary Checklist (`criteria_audits`)

Audit **EVERY** criterion (`1..N`, including `Source Reliability` with `a_points=0`) in `<candidate_synthetic_rubric>`. For each criterion, answer `true` / `false` with ONE concise line of evidence (`evidence` first, then `passed`):

1. **`decision_point`**: Tests an analytical choice, quantitative checkpoint, or study-specific scientific synthesis (biological/clinical interpretation or dataset-specific limitations tied to the computed findings) that materially matters to the task. **Mark `false`** only for purely stylistic/formatting/clarity criteria (`"Trace Structure / Formatting / Headings"`, `"Code Cleanliness"`, `"Clarity/Reproducibility"`) or generic intro/goal-framing restatements.
2. **`correct`**: Its requirements agree with `<dataset_profile>` and `<reference_human_rubric>` (no wrong treatment arms, filters, columns, counts, or effect directions). **Data-first rule**: if `<dataset_profile>` proves `<reference_human_rubric>` has a stale file/column/count error (e.g., naming a non-existent file or miscounting rows/sets), mark `correct=true` when the candidate follows the verified on-disk data, and note it in `design_divergences`. For computed statistics not shown in `<dataset_profile>` (e.g., p-values, HRs, or subgroup counts), mark `correct=true` unless mathematically inconsistent or contradicted by `<dataset_profile>` or `<reference_human_rubric>`.
3. **`checkable`**: Can be graded objectively from `trace.md` and `answer.txt` alone without hidden files or guesswork.
4. **`distinct_levels`**: Two independent graders would reliably agree on `[A]` vs `[B]` vs `[C]` boundaries (concrete, non-overlapping thresholds/failure modes, not vague `"mostly good"` prose).
5. **`fair`**: Accepts valid scientific alternatives (e.g., equivalent Python/R tools or defensible statistical equivalents) and demands nothing arbitrary or overly brittle (no mandatory recitation of quirky outlier/patient IDs or forensic trivia to earn `[A]`). **Explicit GRPO fairness failures — mark `fair=false` if ANY apply**: (a) mandates **BOTH** of two equivalent valid paradigms for `[A]` (either within one criterion or split across two mandatory criteria, e.g., clustering *and* discrete pattern encoding) when `<task_instruction>` allows either; (b) mandates a genuinely unasked extra follow-up analysis for `[A]` (e.g., GO/KEGG/GSEA pathway enrichment when only DEGs are asked — note that standard statistical hygiene such as multiple-testing correction, missing-data checks, or confounder/sensitivity checks is NOT an unasked follow-up); or (c) contradicts itself (calls a check `"optional"` while requiring its exact forensic counts in `[A]`).
6. **`unique`**: Does not duplicate or double-count another criterion in `<candidate_synthetic_rubric>`.
7. **`anti_hacking`**: Cannot be gamed by prose without executed code/output, keyword stuffing, unselective gene/metabolite/pathway dumps, or pseudoreplication (traps blocked in `[B]`/`[C]`). For a **study-specific biological interpretation or limitations** criterion (capped separately at `<=35` pts by `process_heavy_balance`), mark **`true`** when `[A]` requires grounding in this study's specific findings/caveats and `[B]`/`[C]` penalize missing, generic, or wrong interpretation; mark **`false`** for execution/results criteria that can be passed by prose or mentioning an answer without executed numbers, keyword-dump traps, or pure intro/framing freebies.
8. **`proportional_weight`**: Its `a_points` match how central this step is to `<task_instruction>` (neither bloating an ancillary table/optional check nor starving the core statistical model/finding; **mark `false`** for any standalone `>=12 pt` criterion whose deliverable is not directly asked in `<task_instruction>`, such as unasked pathway enrichment or secondary non-focal comparator subgroups; for `Source Reliability`, `true` iff `A=0 B=-5 C=-10`).

## Step 2 — Rubric-Level Completeness & Gates

Because per-criterion checks only measure **correctness**, also complete these rubric-level checks:

1. **`reference_coverage`** (Completeness): Extract the `5–9` critical analytical checkpoints from `<reference_human_rubric>` (ignoring any stale file/count requirement contradicted by `<dataset_profile>`). For each, write one line of evidence and set `covered: true/false`. **Fairness rule for completeness**: mark `covered=true` whenever the candidate **explicitly credits** that valid method/analysis as a full-credit `[A]` path — even if it also accepts an equally rigorous alternative paradigm (`"EITHER"` wording). Do **NOT** extract or penalize pure data-wrangling implementation details (e.g., long-vs-wide table pivoting) or redundant algebra (e.g., explicit `MAF = min(EAF, 1-EAF)` phrasing when EAF and `varbeta` are already required).
2. **`fatal_contradictions`** (HARD-FAIL GATE — keep empty `[]` unless truly fatal): List ONLY severe factual or invalid-method conflicts that actively corrupt GRPO ranking (e.g., swapped treatment arm `B2` vs `A1`, reversed effect direction, wrong cohort/denominator, hallucinated file/column/number contradicted by `<dataset_profile>`, or crediting an invalid test such as an uncensored t-test on survival). Do **NOT** list legitimate scientific alternatives here.
3. **`design_divergences`** (Non-fatal): Legitimate scientific design differences from `<reference_human_rubric>` (e.g., accepting valid equivalent methods, ITT vs as-treated arm when both are documented, matching literal `<task_instruction>` threshold wording, or correcting a human-rubric file/count bug verified by `<dataset_profile>`).
4. **`process_heavy_balance`**: Sum the exact `a_points` of **execution/quantitative criteria** (data loading/QC, filtering, modeling, multiplicity, and quantitative results / direct-answer criteria backed by computed numbers) vs. **pure prose criteria** (narrative biological/clinical interpretation, limitations/caveats, generic framing statements, and trace/formatting style), and **show the arithmetic in `evidence`** (e.g., `"execution = 16+18+16+18+16 = 84 >= 65; pure_prose = 16 <= 35"`). Set `passed=true` **only if** execution/quantitative `>=65` and pure prose `<=35`.
5. **`verdict`**: 2 concise sentences summarizing GRPO readiness and the single highest-impact fix (if any).
"""


def build_rubric_comparison_messages(
    instruction_md: str,
    real_rubric_txt: str,
    synth_rubric_txt: str,
    task_id: str | None = None,
    dataset_profile: str | None = None,
) -> list[dict[str, str]]:
    """Build `[system, user]` messages for structured binary-checklist `RubricComparison` evaluation."""
    header = f"TASK: {task_id}" if task_id else "TASK"
    profile_block = (
        f"\n\n<dataset_profile>\n{dataset_profile.strip()}\n</dataset_profile>"
        if dataset_profile
        else ""
    )
    user_content = f"""{header}

<task_instruction>
{extract_instruction_core(instruction_md)}
</task_instruction>{profile_block}

<reference_human_rubric>
{real_rubric_txt.strip()}
</reference_human_rubric>

<candidate_synthetic_rubric>
{synth_rubric_txt.strip()}
</candidate_synthetic_rubric>

Audit EVERY criterion in `<candidate_synthetic_rubric>` with the 8 binary checks (one line of evidence before each true/false), evaluate `reference_coverage` completeness against `<reference_human_rubric>`, and return the structured `RubricComparison` object."""

    return [
        {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]
