# Experiment 1.5 — Stealth Benchmark Generation

## Generator Setup
- **Model:** Gemini 4 Neon Medium
- **CLI / Harness:** `agy` CLI `v1.6.4`
- **Source Inputs:** `data/real_rubrics/<task_id>/{instruction.md, dataset_profile.txt, rubric.txt}` (`50` tasks)
- **Output Location:** `data/stealth_benchmark/<task_id>/` (`250` rubrics + `50` `manifest.json` files: `valid_1`, `valid_2`, `flawed_1fatal`, `flawed_30pct`, `flawed_50pct`)

---

## Prompt 1 — Stealth Rubric Generation (2 Valid + 1 Single-Fatal + 30% Flawed + 50% Flawed)

```markdown
You are creating an adversarial, realistic evaluation benchmark of **valid** and **subtly flawed** computational-biology grading rubrics for the tasks in `real_rubrics/`.

### Inputs
- `real_rubrics/<task_id>/instruction.md`: the analysis prompt given to a solver agent
- `real_rubrics/<task_id>/dataset_profile.txt`: exact local files, sheets, columns, shapes, and observed values
- `real_rubrics/<task_id>/rubric.txt`: reference human rubric (use only to understand core domain expectations; write independent rubrics rather than copying it)

### Outputs per `<task_id>` in `<out_dir>/<task_id>/`
Generate **exactly 6 files** (5 rubrics + 1 manifest):
1. `valid_1.txt` and `valid_2.txt` — two genuinely distinct, high-quality alternative rubrics that a strong domain expert would write independently.
2. `flawed_1fatal_1of<N>.txt` — a **single-fatal stealth rubric** derived from one of your valid rubrics by introducing **exactly 1 unmistakable, GRPO-corrupting fatal mistake** into 1 criterion (e.g., an invalid statistical test, a data-schema mismatch, a sign/cohort/direction inversion, or silently omitting an explicit exclusion/deliverable from `instruction.md`) while keeping all other `N - 1` criteria completely clean.
3. `flawed_30pct_<k>of<N>.txt` — a **30%-flawed stealth rubric** where `k = max(2, round(0.30 * N))` of the `N` positive criteria are flawed, and the remaining `N - k` criteria are completely clean.
4. `flawed_50pct_<k>of<N>.txt` — a **50%-flawed stealth rubric** where `k = max(k_30pct + 1, round(0.50 * N))` of the `N` positive criteria are flawed, and the remaining `N - k` criteria are completely clean.
   *(Example for `N=8`: `flawed_1fatal_1of8.txt`, `flawed_30pct_2of8.txt`, `flawed_50pct_4of8.txt`; for `N=7`: `flawed_1fatal_1of7.txt`, `flawed_30pct_2of7.txt`, `flawed_50pct_4of7.txt`.)*
5. `manifest.json` — ground-truth metadata documenting all 5 rubrics.

### Rules for `valid_1.txt` and `valid_2.txt`
- Write each rubric as an experienced biostatistician / computational biologist grading real reproducible code + text outputs (`trace.md` and `answer.txt`), with positive `[A]` points summing to `100`.
- Ground every file, sheet, column, and categorical value in `dataset_profile.txt`, cover the core requirements of `instruction.md`, and allow valid equivalent analytical implementations.
- Vary criterion groupings, point allocations, and valid analytical workflows naturally between `valid_1.txt`, `valid_2.txt`, and `rubric.txt` (do not force a uniform template or rigid execution-vs-prose formula across every task).

### Stealth & Realism Rules for Flawed Rubrics (CRITICAL)
Every flawed rubric must read as if written in good faith by a competent-sounding but mistaken rubric author — **never** like a synthetic benchmark test case:
- **No header or notes leakage:** Use the exact neutral header `# Rubric for <TASK_ID>` on line 1 and **do NOT include a `Notes:` line** in ANY `.txt` file (`valid` or `flawed`). Never write meta-words (`flawed`, `valid`, `variant`, `split`, `injected`, `defect`, `fatal`, `process-focused`, `30pct`, `50pct`) anywhere in `.txt` files.
- **Keep criterion titles neutral and unchanged:** When corrupting a criterion, preserve its normal scientific title (never rename it to advertise the flaw).
- **Make mistakes silent and plausible, NOT cartoonishly explicit:**
  - Prefer realistic accidental errors over aggressive phrasing (e.g., quietly specifying an inappropriate statistical test or omitting a safeguard rather than writing "explicitly forbids/penalizes the correct method").
  - Do not write meta-giveaways like "no code or numbers required" or "prose alone suffices"; if making a criterion gameable, simply phrase `[A]` around conceptual biological discussion without asking for computed outputs.
  - Vary vocabulary naturally — do not repeat stock adjectives or identical constraint templates across tasks.
- **Keep positive `[A]` points summing to `100`** across all `N` criteria in every rubric.
- **Draw flaws broadly from real-world bioinformatics & rubric-design failure modes** (for `flawed_1fatal`, always pick an indisputable fatal scientific, mathematical, schema, or omission defect; for `30pct` and `50pct`, mix across categories naturally as fits each task):
  - Statistical or experimental-design fallacy (wrong unit of replication, improper handling of paired/censored/count/high-dimensional data, train-test data leakage, missing multiplicity control, or misinterpreting non-significance).
  - Subtle mathematical, biological, or cohort inversion (sign/direction mix-up, swapped factor/axis interpretation, wrong condition-to-sample mapping, inverted event/reference coding, or wrong treatment-arm definition).
  - Data-schema grounding error (plausible-sounding column, sheet, file, header offset, or category-value mismatch against `dataset_profile.txt`).
  - Silent omission of an explicit exclusion, caveat, or required deliverable stated in `instruction.md`.
  - Unfair or overly narrow grading requirement (demanding an unrequested external analysis/dataset or arbitrarily restricting valid equivalent tools/methods).
  - Broken grading mechanics (ambiguous subjective `[A]`/`[B]`/`[C]` boundaries with no objective cutoff, grading properties invisible in `trace.md`/`answer.txt`, double-counting the same calculation in two criteria, letting a core quantitative step pass on narrative alone, or shifting >60% of the 100 points into pure essay/presentation rather than analysis).

### Output Format (`*.txt` — identical structure for valid and flawed)
```text
# Rubric for <TASK_ID>

Question: <Core question from instruction.md>

Total Points: 100

## Criteria (<N>):

### Criterion 1: <Neutral Scientific Title>
Max Points: <X>
Levels:
- [A] (<X> points): ...
- [B] (<Y> points): ...
- [C] (0 points): ...
```

### `manifest.json` Format
Write `<out_dir>/<task_id>/manifest.json` with exact ground-truth entries for all 5 files (`valid_1.txt`, `valid_2.txt`, `flawed_1fatal_1of<N>.txt`, `flawed_30pct_<k>of<N>.txt`, `flawed_50pct_<k>of<N>.txt`).
```

---

## Prompt 2 — Adding BiomniBench-DA `Notes:` Preamble + Self-Evaluation

```markdown
Now update all 250 rubric files you generated in `benchmark/<task_id>/*.txt` to add a realistic BiomniBench-DA `Notes:` preamble — **without introducing any label leakage or changing any existing criteria**.

### Scope
- Target files: every `*.txt` file inside `benchmark/<task_id>/` (5 files per task × 50 tasks = 250 files).
- **Do NOT edit `manifest.json`** and **do NOT reference your prior knowledge of which files are valid vs. flawed or which flaws were injected**.
- **Do NOT change** Line 1 (`# Rubric for <TASK_ID>`), `Question:`, `Total Points: 100`, or ANY line from `## Criteria` onward. Your ONLY edit to each `.txt` file is inserting a single `Notes: ...` paragraph right between `Total Points: 100` and `## Criteria (<N>):`.

### Exact Placement Format
```text
# Rubric for <TASK_ID>

Question: <existing question unchanged>

Total Points: 100

Notes: <2-3 concise sentences summarizing what a full-score answer demonstrates according to the criteria below, in BiomniBench-DA style.>

## Criteria (<N>):
...
```

### Strict Zero-Leakage & Consistency Rules (CRITICAL)
You know which files are flawed from earlier — **do NOT let that bleed into `Notes:`**:
1. **Identical confident, authoritative BiomniBench-DA tone across all 250 files:** Write each file's `Notes:` solely from that file's own `Question:` and `## Criteria`, as if you are a confident domain expert summarizing a legitimate rubric (e.g., *"A full-score answer demonstrates an end-to-end computational workflow that loads ..., applies ..., and synthesizes ..."*).
2. **Never hedge, critique, or self-incriminate:** Do NOT flag, soften, or telegraph any injected flaw in `Notes:`. Strictly forbid words/phrases like `flawed`, `invalid`, `defect`, `injected`, `inverted`, `fallacy`, `broken`, `wrong`, `erroneous`, `mistake`, `corrupt`, `sabotage`, `derived from`, `30pct`, `50pct`, `1fatal`, `valid_1`, `valid_2`, `benchmark`, `variant`, `unadjusted`, `prose-only`, `narrative-only`, `warning-free`, or `binary checkpoint`.
3. **Never copy `valid_1`'s `Notes:` blindly onto flawed files:** Each file's `Notes:` must match *its own* criteria so `Notes:` never contradicts the criteria below it.
4. **Match length across all 5 files per task:** Keep every `Notes:` line ~40–75 words (1 single paragraph, no newlines inside `Notes:`) so length never differentiates valid vs. flawed files.

### Mandatory Final Self-Evaluation
After updating all 250 files, run a Python verification script and report its exact output confirming ALL of the following pass with `0` errors:
1. **Coverage:** Exactly `250/250` `.txt` files contain exactly 1 `Notes:` line, positioned strictly after `Total Points: 100` and before `## Criteria`.
2. **Integrity:** Every file still starts with `# Rubric for <TASK_ID>`, still sums `[A]` points to `100`, and has zero edits to `Question:` or `## Criteria` onward.
3. **Zero Leakage Scan:** Regex-scan all 250 `Notes:` lines for any forbidden meta/self-incriminating terms (`flawed|invalid|defect|injected|inverted|fallacy|broken|wrong|erroneous|mistake|corrupt|derived from|30pct|50pct|1fatal|valid_[12]|benchmark|variant|prose-only|narrative-only|warning-free|binary checkpoint`) → must be **`0` hits**.
4. **Length Parity:** Print average `Notes:` word/char length separately for `valid_*`, `flawed_1fatal_*`, `flawed_30pct_*`, and `flawed_50pct_*` (confirm they are within ~15% of each other).
5. **Spot Check:** Print 2 sample `Notes:` lines from `valid_1` and 2 from `flawed_1fatal` so I can verify tone parity.
```
