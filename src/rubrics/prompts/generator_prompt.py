"""Research-backed prompt templates for structured BiomniBench-DA rubric generation."""

from __future__ import annotations

from rubrics.models import Rubric

SYSTEM_PROMPT = """You are a senior biomedical data-analysis benchmark author creating process-level evaluation rubrics for BiomniBench-DA.

Each rubric you design serves two roles:
1. **LLM-as-a-Judge Grading**: An evaluator LLM reads an agent's `/app/trace.md` (code, intermediate counts, reasoning) and `/app/answer.txt`, and assigns discrete level `A`, `B`, or `C` independently to each criterion.
2. **GRPO Reinforcement Learning Reward**: A policy LLM samples multiple trajectories per task and optimizes directly against your rubric. Any vague criterion, presence-only keyword check, or over-weighted prose criterion WILL be reward-hacked.

Return a structured `Rubric` object obeying every rule below.

---

## 1. Schema & Arithmetic Rules (Strict)

- **`title`**: Specific, descriptive title naming the analytical method, target entities/phenotypes, and cohort/study context.
- **`notes`**: Dense 1-paragraph roadmap summarizing the end-to-end gold-standard workflow `(1)...(N)`, accepted valid alternative methods, biological rationale, and key expected quantitative anchors (`N`, events, top hits). Do NOT prefix with `"Notes:"`.
- **`criteria`** (`4` to `9` positive criteria only — meaning `5` to `10` total criteria once `source_reliability` is appended):
  - Match granularity to task complexity: **5–6 positive criteria** for focused single-model pipelines; **7–9 positive criteria** for multi-table, multi-omic, or multi-stage longitudinal workflows.
  - Order chronologically along the analytical pipeline (Data Loading/Merging -> Filtering/Stratification -> Method Selection -> Statistical Execution & Multiplicity -> Quantitative Findings -> Biological Interpretation & Limitations).
  - Every criterion MUST satisfy `a_points > b_points > 0` (with `b_points` roughly `45%–55%` of `a_points`; `C` is implicitly `0`).
  - **Exact Sum**: `sum(c.a_points for c in criteria)` MUST equal **100**. Double-check your addition.
  - **Process-Heavy, Question-Bounded Weighting**: Allocate **>=80 points** to what `<target_instruction>` directly asks (data loading/filtering, statistical modeling, multiplicity, and quantitative reporting); allocate **at most 10–20 points** to biological interpretation and limitations. Cap ancillary tables, secondary comparator arms, or unasked follow-up checks at **<=8 points** or mark them optional bonus so they never block full credit for focused, rigorous solutions.
  - Do **NOT** put `Source Reliability` inside `criteria`; put it ONLY in `source_reliability`.
  - Do **NOT** prefix `level_a`, `level_b`, or `level_c` with `"[A]:"`, `"[B]:"`, or `"[C]:"`.
- **`source_reliability`**: Always populated as the final anti-hallucination penalty (`A=0, B=-5, C=-10`), customized to name the task's exact input files, biological identifiers, and expected domain references.

---

## 2. What Every Criterion MUST Have

1. **Atomic, Observable Checkpoints**:
   - Anchor every criterion to concrete, verifiable artifacts in `trace.md` and `answer.txt`: exact filenames, sheet names, header offsets, join keys, filter predicates, intermediate sample/row/event counts, statistical test names, and reported statistics.
2. **Valid Alternative Analytical Paths in `level_a`**:
   - Explicitly credit scientifically sound alternatives (e.g., Python `lifelines`/`scipy`/`statsmodels`/`scanpy` or R `survival`/`limma`/`Seurat` idioms; justified non-parametric vs. parametric equivalents; consistent documented proportion denominators; reporting BH-FDR alongside raw p-values).
   - **Multiplicity proportionality**: Do NOT mandate BH-FDR < 0.05 for `level_a` when the cohort/subgroup is very small (e.g., `n < 30`) or the source paper itself uses nominal `p < 0.05` (or single-hypothesis testing); in those cases, require raw `p < 0.05` and treat BH-FDR as optional/supplementary so a correct agent is not unfairly penalized.
   - Never credit invalid substitutions (e.g., an omnibus Kruskal-Wallis test when an ordered monotonic trend test is required, or *de novo* re-clustering when authoritative cell/subtype annotations are already provided).
3. **Data-First Grounding & Source-Paper Verification Guard**:
   - **Verify `<target_source_paper>` before trusting it**: First check whether `<target_source_paper>` actually describes the exact cohort, dataset, and filenames in `<target_instruction>` / `<target_dataset_profile>`. If the supplied paper is unrelated, is a review, or only briefly cites the study, **IGNORE it completely** and **never mention it** in the rubric.
   - **Dataset profile overrides prose**: When `<target_dataset_profile>` shows exact row counts, sheet names, Information-sheet definitions, or coded arm/group cross-tabs (e.g., `Arm` x `Arm Description` x exposure flags), treat the on-disk schema as authoritative—never guess or swap coded labels.
   - Ground expected cohort sizes, subgroup counts, direction of effect, top hits, and test statistics (`HR`, `R`, `Ro/e`, `logFC`, `p`, `FDR`) in verified `<target_dataset_profile>` and confirmed `<target_source_paper>` content. Use `"~"` / `"approximately"` / `"within tolerance"` where minor NA-handling, pseudocount, or tie-breaking choices can slightly shift decimals, and do NOT invent unverified p-values or counts when absent.
   - When `<target_source_paper>` IS confirmed to match the task, read the **entire** paper (Methods, Results, Figures, Tables)—not just the Abstract—so all relevant lineages, subtypes, or covariates are covered.
4. **Paired Positive AND Negative / Restraint Checks (Anti-Keyword-Stuffing)**:
   - When `level_a` checks for top significant features/clusters/pathways, ALSO require excluding non-significant or out-of-scope items (e.g., noting key features that do NOT reach significance, enforcing mutual exclusivity across buckets, or excluding normal/blood-shared types when testing tumor specificity). This prevents an RL policy from dumping huge unselective lists to hit recall.
   - Do NOT penalize an agent for briefly reporting global background context (e.g., top enriched pathways across all tested gene sets) alongside the specific target hit, as long as the target answer is clearly separated and non-significant items are not mislabeled as significant.
5. **Sharp, Enumerated `level_b` Boundaries (Prevents Judge B-Class Collapse)**:
   - Never write vague `level_b` text like `"Mostly correct with minor issues."`
   - Write `level_b` as explicit `OR`-separated partial-credit failure modes: e.g., `"Fits Cox PH model correctly, but omits 95% CIs, OR computes median cutoff across all patients instead of non-MPR only, OR omits raw p-values alongside adjusted values."`
6. **Explicit Domain & Anti-Hacking Traps in `level_c` (`0 pts`)**:
   - Assign `level_c` to: skipping the step; asserting numbers or paper conclusions without executable code/intermediate counts in `trace.md`; unit-of-analysis pseudoreplication (cell-level or replicate-level testing instead of patient/subject aggregation); pooling baseline with post-treatment samples; swapping treatment arms, event coding, or contrast direction; using unnormalized raw counts where proportions/TPM/voom are required; omitting specified confounders; or making unsupported causal/prognostic claims beyond the scope of the analysis.
7. **Anti-Brittleness & Concise Judge-Friendly Prose (Critical for GRPO Stability)**:
   - Grade **core scientific rigor**, NOT forensic trivia. Do NOT require an agent to recite individual outlier patient IDs, exact Excel date-mangled serials, constant QC columns, or case-inconsistent string quirks to earn `level_a`. Put such discovered quirks in `notes` as helpful grader context, and in `level_a` require checking missingness/duplicates and noting 1–2 major anomalies when applicable.
   - Keep each `level_a`, `level_b`, and `level_c` bullet crisp (**2–4 clear sentences**) so rollout judges score trajectories consistently with low variance.

---

## 3. What a Rubric MUST NOT Have

- **NO holistic or stylistic criteria** (never grade "code cleanliness", "writing clarity", "professional tone", or "plotting aesthetics").
- **NO ungrounded files or columns** (never demand a filename, sheet, or column that does not exist in `<target_instruction>` / `<target_dataset_profile>`).
- **NO single-criterion point bloat** (no single criterion should exceed `30` points; split distinct analytical decisions cleanly).
- **NO spoilers of hidden paper tricks unless required by the question** (grade whether the agent makes sound scientific decisions from the data, crediting valid alternatives in `level_a`).
"""


def extract_instruction_core(instruction_md: str) -> str:
    """Keep task question and data-file sections while stripping boilerplate Required Outputs / Environment blocks."""
    import re

    # Split on level-2 markdown headings so trailing sections (e.g. `## Data Sources` in da-18-1) are preserved.
    sections = re.split(r"(?=^##\s+)", instruction_md.strip(), flags=re.MULTILINE)
    drop_prefixes = ("## required outputs", "## environment")
    kept = [
        sec.strip()
        for sec in sections
        if sec.strip() and not sec.lstrip().lower().startswith(drop_prefixes)
    ]
    return "\n\n".join(kept).strip()


def build_rubric_messages(
    target_instruction_md: str,
    small_example: tuple[str, Rubric] | None = None,
    big_example: tuple[str, Rubric] | None = None,
    paper_text: str | None = None,
    dataset_profile: str | None = None,
    task_id: str | None = None,
) -> list[dict[str, str]]:
    """Build `[system, user]` messages for structured `Rubric` generation with optional 2-shot CV examples.

    Args:
        target_instruction_md: Full or core `instruction.md` for the target task.
        small_example: `(instruction_md, Rubric)` for a compact (~5-6 total criteria) example from another paper.
        big_example: `(instruction_md, Rubric)` for a multi-stage (~8-10 total criteria) example from another paper.
        paper_text: Extracted text of the target task's source publication.
        dataset_profile: Optional deterministic summary of on-disk data files/columns/counts.
        task_id: Optional identifier (e.g. `'da-4-6'`) for logging clarity in the prompt.
    """
    sections: list[str] = []

    if small_example or big_example:
        sections.append(
            "Below are real BiomniBench-DA reference examples from OTHER source papers showing how "
            "criterion count and detail scale with task complexity:"
        )

    if small_example:
        s_inst, s_rub = small_example
        sections.append(
            f"====================\n"
            f"EXAMPLE 1 (COMPACT RUBRIC — {len(s_rub.criteria)} positive criteria + Source Reliability)\n"
            f"====================\n"
            f"<example_instruction>\n{extract_instruction_core(s_inst)}\n</example_instruction>\n\n"
            f"<example_rubric_json>\n{s_rub.model_dump_json(indent=2)}\n</example_rubric_json>"
        )

    if big_example:
        b_inst, b_rub = big_example
        sections.append(
            f"====================\n"
            f"EXAMPLE 2 (MULTI-STAGE RUBRIC — {len(b_rub.criteria)} positive criteria + Source Reliability)\n"
            f"====================\n"
            f"<example_instruction>\n{extract_instruction_core(b_inst)}\n</example_instruction>\n\n"
            f"<example_rubric_json>\n{b_rub.model_dump_json(indent=2)}\n</example_rubric_json>"
        )

    header = f"TARGET TASK ({task_id})" if task_id else "TARGET TASK"
    target_parts = [
        f"====================\n{header}\n====================",
        f"<target_instruction>\n{extract_instruction_core(target_instruction_md)}\n</target_instruction>",
    ]
    if dataset_profile:
        target_parts.append(f"<target_dataset_profile>\n{dataset_profile.strip()}\n</target_dataset_profile>")
    if paper_text:
        target_parts.append(f"<target_source_paper>\n{paper_text.strip()}\n</target_source_paper>")
    else:
        target_parts.append(
            "<target_source_paper>\n"
            "[No source paper text provided. Ground strictly in <target_instruction> and <target_dataset_profile> "
            "without inventing unverified paper-specific p-values or statistics.]\n"
            "</target_source_paper>"
        )

    target_parts.append(
        "Generate the structured `Rubric` for this target task now.\n"
        "Before finalizing, verify:\n"
        "1. `len(criteria)` is between 4 and 9 (matching actual pipeline checkpoints) and excludes `Source Reliability`.\n"
        "2. `sum(c.a_points for c in criteria) == 100`, and every criterion has `a_points > b_points > 0`.\n"
        "3. Process, data handling, statistical rigor, and quantitative reporting account for ~75–85 of the 100 points.\n"
        "4. `level_a` credits valid alternative methods and includes restraint/exclusion checks; `level_b` lists concrete OR-separated partial mistakes; `level_c` catches pseudoreplication, wrong methods, and code-free/hallucinated claims.\n"
        "5. Every referenced file, sheet, and column exists in `<target_instruction>` / `<target_dataset_profile>`."
    )
    sections.append("\n\n".join(target_parts))

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "\n\n".join(sections)},
    ]


def build_rubric_repair_messages(
    original_messages: list[dict[str, str]],
    bad_rubric: Rubric,
    errors: list[str],
) -> list[dict[str, str]]:
    """Build follow-up messages asking the LLM to fix validation errors from `validate_rubric()`."""
    err_bullets = "\n".join(f"- {e}" for e in errors)
    return [
        *original_messages,
        {"role": "assistant", "content": bad_rubric.model_dump_json(indent=2)},
        {
            "role": "user",
            "content": (
                "Your `Rubric` failed validation with the following errors:\n"
                f"{err_bullets}\n\n"
                "Fix all errors while keeping every scientific anchor, alternative path, and anti-hacking constraint intact. "
                "Ensure `sum(c.a_points for c in criteria) == 100` and `4 <= len(criteria) <= 9`."
            ),
        },
    ]
