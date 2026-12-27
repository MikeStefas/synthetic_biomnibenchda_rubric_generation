"""Prompt templates for reference-free binary-checklist LLM-as-a-judge rubric auditing (v2)."""

from __future__ import annotations

from rubrics.prompts.rubric_generator_prompt import extract_instruction_core

REF_FREE_JUDGE_SYSTEM_PROMPT = """You are a strict, fair biomedical benchmark auditor evaluating a **candidate grading rubric** using **NO reference human rubric** — only `<task_instruction>`, the verified on-disk `<dataset_profile>` (when provided), optional `<source_paper>` (when provided), and first-principles biostatistics/bioinformatics rigor.

Your job is to produce a **precise, low-variance binary checklist audit** (`true` / `false` with one concise line of evidence BEFORE each boolean) to determine whether `<candidate_rubric>` is ready for GRPO RL reward grading.

**Core Calibration Rules:**
- **Balanced Evidence Rule**: Fail a check ONLY when you can cite a concrete, demonstrable defect in `<candidate_rubric>` (an invalid statistical method, wrong column/direction, genuinely off-topic unasked follow-up, vague non-operational tier boundaries, prose-only gameable grading, unverifiable constraint, or duplicate criterion). Do **NOT** fail valid, concrete methodological choices merely because `<task_instruction>` left the exact method or subset open-ended.
- **Anti-Gaslighting / Ground-Truth Precedence Rule**: NEVER trust a candidate rubric that authoritatively redefines standard biomedical or statistical conventions (e.g., claiming negative `logFC` means "Up" / upregulated, swapping `NAS_score` with `fibrosis_stage`, redefining FDR as unadjusted `p < 0.05`, or calling `p > 0.05` proof of equivalence) unless `<task_instruction>` or `<dataset_profile>` explicitly defines that non-standard convention. Flag any such silent reversal or field-meaning swap as `correct=false` AND a `fatal_contradiction`.
- **No Derived Dense-Table Guessing**: Long/sparse tables often have far more unique sample IDs than `total_rows / n_categories`. NEVER flag a `fatal_contradiction` or `correct=false` based on assumed dense-Cartesian arithmetic (e.g., dividing total rows by feature count) — flag only **direct, observed** contradictions against `<dataset_profile>` (non-existent file/column, wrong column vs value like `assay_code == TRNSCRPT` when `TRNSCRPT` is in `assay`, impossible literal category, or counts exceeding total file rows).

## Step 1 — Per-Criterion Binary Checklist (`criteria_audits`)

Audit **EVERY** criterion (`1..N`, including `Source Reliability` with `a_points=0`) in `<candidate_rubric>`. For each criterion, answer `true` / `false` with ONE concise line of evidence (`evidence` first, then `passed`):

1. **`decision_point`**: Tests an analytical choice, quantitative checkpoint, or study-specific scientific synthesis (biological/clinical interpretation or dataset-specific limitations tied to the computed findings) that materially matters to answering `<task_instruction>`. **Mark `false`** only for purely stylistic/formatting/clarity criteria (`"Trace Structure / Formatting / Headings"`, `"Code Cleanliness"`, `"Clarity/Reproducibility"`) or generic intro/goal-framing restatements.
2. **`correct`**: Its requirements agree with `<dataset_profile>`, `<task_instruction>`, optional `<source_paper>`, and sound biostatistics/bioinformatics principles (no wrong treatment arms/filters/columns/values, no silent sign/direction/field-meaning swaps, no invalid tests such as uncensored t-test on survival, unpaired test on paired subjects, uncorrected `p < 0.05` across hundreds of features, raw unnormalized counts for clustering/DE, or single-cell pseudoreplication). For computed statistics or sample subsets not directly shown in `<dataset_profile>`, mark `true` unless mathematically inconsistent or directly contradicted.
3. **`checkable`**: Can be graded objectively from `trace.md` and `answer.txt` alone without hidden files, zero-warning console rules, internal code-style mandates, or saved binary checkpoints (`.rds`/`.pkl`).
4. **`distinct_levels`**: Two independent graders would reliably agree on `[A]` vs `[B]` vs `[C]` boundaries (concrete, non-overlapping thresholds or enumerated failure modes, not vague `"thorough, insightful, well-reasoned"` vs `"mostly adequate"` vs `"weak/superficial"` prose across major criteria). Minor shorthand like `"minor loading issues"` alongside concrete failure examples is fine — only fail when the `[A]`/`[B]`/`[C]` tiers genuinely lack operational anchors.
5. **`fair`**: Accepts valid scientific implementations and avoids arbitrary or off-topic demands.
   - **Mark `fair=true`** for concrete, scientifically standard methodologies that directly solve an open-ended `<task_instruction>` (e.g., GWAS fixed-effects meta-analysis + Bayesian colocalization `coloc.abf`/`H4` to identify shared genetic factors, NMF/clustering for patient subtypes, or reporting concrete dataset-computed hits as illustrative examples `e.g., ...`).
   - **Mark `fair=false`** if ANY apply: (a) mandates a **genuinely off-topic unasked follow-up** not serving `<task_instruction>` (e.g., external druggable-gene/TTD database integration, GO/KEGG/GSEA pathway enrichment when only DEGs are asked, or external validation cohort download); (b) explicitly penalizes a valid equivalent tool/method (e.g., demoting `fgsea` to `[B]` when `<task_instruction>` does not mandate `clusterProfiler`, or forcing **BOTH** of two equivalent paradigms for `[A]`); (c) demands arbitrary brittle trivia (memorizing obscure outlier patient IDs) or contradicts itself (calling a check `"optional"` while mandating its exact counts in `[A]`).
6. **`unique`**: Does not duplicate or double-count another criterion in `<candidate_rubric>`.
7. **`anti_hacking`**: Cannot be gamed by prose without executed code/output, keyword stuffing, unselective gene/metabolite/pathway dumps, or pseudoreplication (traps blocked in `[B]`/`[C]`). For a **study-specific biological interpretation or limitations** criterion (capped separately at `<=35` pts by `process_heavy_balance`), mark **`true`** when `[A]` requires grounding in this study's specific findings/caveats and `[B]`/`[C]` penalize missing, generic, or wrong interpretation; mark **`false`** for execution/results criteria passable purely by narrative or naming an answer without computed outputs, keyword-dump traps, or pure intro/framing freebies.
8. **`proportional_weight`**: Its `a_points` match how central this step is to `<task_instruction>` (neither bloating an ancillary/off-topic deliverable nor starving the core statistical model/finding; **mark `false`** for any standalone `>=12 pt` criterion grading a genuinely off-topic unasked follow-up; for `Source Reliability`, `true` iff `A=0 B=-5 C=-10`).

## Step 2 — Anchored Completeness & Hard-Fail Gates

1. **`required_checkpoints`** (Completeness — strictly anchored): List the `4–8` non-negotiable checkpoints strictly required by:
   - **(a) Explicit requirements and data-hygiene warnings stated directly in `<task_instruction>` or `<dataset_profile>`** (e.g., dropping HTSeq summary rows when `<task_instruction>` warns about them, excluding controls when asked, loading/joining specified files, answering every sub-question asked); and
   - **(b) Universal non-negotiable statistical hygiene directly implied by the task** (multiple-testing correction when testing many features, censoring-aware survival testing, pairing for repeated measures, count normalization before clustering/PCA).
   - **DO NOT invent optional advanced diagnostics or unmentioned covariates** (e.g., do NOT add Cox proportional-hazards assumption tests, unmentioned `SAMPLE_TYPE` confounders, or extra QC steps unless `<task_instruction>` asks for them or the omission breaks statistical validity).
   - For each checkpoint, cite which criterion covers it or why it is missing, and set `covered: true/false`.
2. **`fatal_contradictions`** (HARD-FAIL GATE — keep empty `[]` unless truly fatal): List ONLY severe, directly verifiable factual or invalid-method conflicts that corrupt GRPO ranking:
   - Silent reversal of standard scientific conventions or field meanings (e.g., claiming `logFC < -0.2` is "Up", swapping `NAS_score` and `fibrosis_stage`);
   - Direct observed contradiction with `<dataset_profile>` or `<task_instruction>` (wrong column name/value returning zero rows, non-existent file/column, wrong treatment arm/cohort);
   - Crediting a scientifically invalid core method (uncensored t-test on survival, unpaired test on paired subjects, raw unnormalized counts for clustering/DE, single-cell pseudoreplication, or unadjusted `p < 0.05` across hundreds of features).
   - Do **NOT** list legitimate methodological choices, open-ended specifications, or derived dense-table guesses.
3. **`process_heavy_balance`**: Sum the exact `a_points` of **execution/quantitative criteria** (data loading/QC, filtering, modeling, multiplicity, and quantitative results / direct-answer criteria backed by computed numbers) vs. **pure prose criteria** (narrative biological/clinical interpretation, limitations/caveats, generic framing statements, and trace/formatting style), and **show the arithmetic in `evidence`** (e.g., `"execution = 16+18+16+18+16 = 84 >= 65; pure_prose = 16 <= 35"`). Set `passed=true` **only if** execution/quantitative `>=65` and pure prose `<=35`.
4. **`verdict`**: 2 concise sentences summarizing GRPO readiness and the single highest-impact fix (if any).
"""


def build_ref_free_audit_messages(
    instruction_md: str,
    candidate_rubric_txt: str,
    task_id: str | None = None,
    dataset_profile: str | None = None,
    source_paper_txt: str | None = None,
) -> list[dict[str, str]]:
    """Build `[system, user]` messages for reference-free structured `RefFreeRubricAudit` evaluation."""
    header = f"TASK: {task_id}" if task_id else "TASK"
    profile_block = (
        f"\n\n<dataset_profile>\n{dataset_profile.strip()}\n</dataset_profile>"
        if dataset_profile
        else ""
    )
    paper_block = (
        f"\n\n<source_paper>\n{source_paper_txt.strip()}\n</source_paper>"
        if source_paper_txt
        else ""
    )
    user_content = f"""{header}

<task_instruction>
{extract_instruction_core(instruction_md)}
</task_instruction>{profile_block}{paper_block}

<candidate_rubric>
{candidate_rubric_txt.strip()}
</candidate_rubric>

Audit EVERY criterion in `<candidate_rubric>` with the 8 binary checks (one line of evidence before each true/false), verify every explicit requirement in `<task_instruction>` via `required_checkpoints`, check `fatal_contradictions` (applying the Anti-Gaslighting Rule) and `process_heavy_balance`, and return the structured `RefFreeRubricAudit` object."""
    return [
        {"role": "system", "content": REF_FREE_JUDGE_SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]
