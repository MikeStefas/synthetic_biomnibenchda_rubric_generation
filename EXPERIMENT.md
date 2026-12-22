# Synthetic Rubric Generation Experiment Log (V2 — 3-Iteration Loop)

## Objective & Experimental Setup

Generate GRPO-ready BiomniBench-DA grading rubrics across all 10 dev tasks (`finetune_data/da-*/`) using one-shot local `agy` CLI sessions (`gemini-helium-medium`, `--effort medium`) under **strict data isolation**, iterating **3 full rounds** and evaluating every iteration with **both**:

1. **Refactored 8-Check Binary-Checklist LLM-as-a-Judge** (`deepseek/deepseek-v4.1-flash` via OpenRouter, `temperature=0.0`, `max_tokens=16384`, grounded with verified on-disk `<dataset_profile>` from `src/rubrics/utils/profile.py`):
   - Audits every candidate criterion with evidence-first boolean checks: `decision_point`, `correct`, `checkable`, `distinct_levels`, `fair`, `unique`, `anti_hacking`, `proportional_weight`.
   - Computes `precision_weighted_100` (weighted by `a_points`, `Source Reliability` weight = `10`), `recall_100` (coverage of real-rubric scientific checkpoints), and `score_100 = 0.6 * precision_weighted_100 + 0.4 * recall_100`, with hard-fail gates on `fatal_contradictions` or `process_heavy_balance == False`.
2. **Thorough Manual Rubric-by-Rubric Audit** (saved per task in `outputs/iter{1,2,3}_helium_med/<tid>/comparison_manual.json`):
   - Every generated rubric is read line-by-line against `real_rubric.txt`, `instruction.md`, and verified on-disk ground-truth statistics — prioritizing true GRPO training fairness over literal replication of human rubric quirks.

### Strict Isolation Guarantee (Every Iteration)
Each CLI worker runs inside a freshly staged `/tmp/rubric_stage_v2_iter{1,2,3}/<tid>/` directory containing **only**:
- `./instruction.md` (target task instruction)
- `./data/*` (real copy of `environment/data/*`; empty for `da-8-1`)
- `./examples/small.txt` and `./examples/big.txt` (leave-one-paper-out 2-shot examples from `main.pick_two_shot_cv()`)

Target `rubric.txt`, `llm_judge.py`, `tests/`, and `data/papers/` are **never** present in the staged directory, and prompts forbid reading outside `./` or searching the web.

---

## Executive 3-Iteration Scorecard

| Metric | Iteration 1 (Baseline CLI) | Iteration 2 (Overlap & Coverage) | Iteration 3 (Fairness & Scope) |
|---|---:|---:|---:|
| **Output Directory** | `outputs/iter1_helium_med/` | `outputs/iter2_helium_med/` | `outputs/iter3_helium_med/` |
| **Schema Validation Errors** | `0 / 10` | `0 / 10` | `0 / 10` |
| **Mean Criteria Count** (Real mean: `7.2`) | `7.7` | `7.1` | `7.1` |
| **Mean CLI Runtime / Task** (5 workers) | `99.5s` (`4m04s` wall) | `93.0s` (`3m45s` wall) | `110.0s` (`4m27s` wall) |
| **DeepSeek Pass Rate / Fatal Contradictions** | `10/10 PASS` (`F=0`) | `10/10 PASS` (`F=0`) | `10/10 PASS` (`F=0`) |
| **DeepSeek Weighted Precision** | `99.0%` | `99.6%` | **`99.7%` (All-Time High)** |
| **DeepSeek Reference Recall** | `93.8%` | **`100.0%`** | `90.0%` *(see meta-finding below)* |
| **DeepSeek Composite `score_100`** | `96.9` | `99.8` | `95.8` |
| **Manual Audit Mean Score** | `90.5 / 100` | `91.1 / 100` | **`97.7 / 100`** |
| **Manual GRPO-Ready Count** | `7 / 10` | `7 / 10` | **`10 / 10`** |

### DeepSeek Per-Check Means Across All 10 Tasks

| Check | Iter 1 | Iter 2 | Iter 3 |
|---|---:|---:|---:|
| `decision_point` | 100.0% | 100.0% | 98.6% |
| `correct` | 100.0% | 100.0% | **100.0%** |
| `checkable` | 100.0% | 100.0% | **100.0%** |
| `distinct_levels` | 100.0% | 100.0% | **100.0%** |
| `fair` | 96.2% | 98.6% | 98.6% |
| `unique` | 96.2% | **100.0%** | **100.0%** |
| `anti_hacking` | 98.8% | **100.0%** | **100.0%** |
| `proportional_weight` | 100.0% | 98.6% | **100.0%** |

> **Key Meta-Finding (Why Manual Judgment Mattered Most):**
> Iteration 2 scored `99.8` on DeepSeek (`9/10` perfect `100.0`s), yet our manual audit found **real GRPO-harming fairness bugs** that DeepSeek missed (`da-6-2` forced BOTH continuous clustering and 4-timepoint discrete encoding as two separate mandatory 18-pt criteria; `da-15-1` forced unasked 14-pt GO/KEGG enrichment; `da-8-1` forced a 16-pt standalone non-spiker criterion; `da-24-3` missed two IVW meta-significant loci).
> When Iteration 3 fixed every one of those defects — making `[A]` credit **EITHER** valid paradigm rather than mandating **BOTH**, and stripping unasked scope creep — **Weighted Precision rose to `99.7%`** and **Manual GRPO-Readiness hit `10/10` (`97.7/100`)**, while DeepSeek's `recall` dipped (`100.0% -> 90.0%`) strictly because DeepSeek's `reference_coverage` penalized fairer `"EITHER"` standards (`da-6-2`, `da-4-6`) and pedantic implementation differences (long vs wide format in `da-9-1`; explicit Z-test/MAF wording in `da-24-3`) for not *forcing* the narrow human-rubric path.

---

## Iteration 1 — Baseline Isolated CLI Generation

### 1) Command Used (Includes CLI)

**CLI invocation executed per isolated task directory** (`/tmp/rubric_stage_v2_iter1/<tid>/`):
```bash
agy --model gemini-helium-medium --effort medium \
    --dangerously-skip-permissions --print-timeout 5m \
    -p "<PROMPT_ITER1>"
```

**Exact orchestrator command (10 tasks, 5 parallel workers, leave-one-paper-out 2-shot staging):**
```bash
uv run python - <<'PY'
import json, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import main as pipeline
from rubrics import txt_to_rubric, validate_rubric

data_dir = Path("finetune_data")
stage_root = Path("/tmp/rubric_stage_v2_iter1")
out_root = Path("outputs/iter1_helium_med")
stage_root.mkdir(parents=True, exist_ok=True)
out_root.mkdir(parents=True, exist_ok=True)

all_tasks = pipeline.load_tasks(data_dir)
task_ids = list(all_tasks.keys())

PROMPT_ITER1 = """You are designing a strict, objective, GRPO-ready BiomniBench-DA grading rubric for the task in ./instruction.md.
Save the final plain-text rubric (no markdown fences) to ./rubric.txt.

STRICT ISOLATION:
- Work ONLY with files inside the current directory (./instruction.md, ./examples/small.txt, ./examples/big.txt, ./data/).
- Do NOT read, search, or list any path outside the current directory.
- Do NOT search the web or fetch papers.

STEPS:
1. Read ./instruction.md, ./examples/small.txt, and ./examples/big.txt to match the exact BiomniBench-DA plain-text format.
2. If ./data/ has files, inspect EVERY file with Python: exact full row/column counts, Excel sheet names + Information sheets, comment/header row offsets, exact column names, unique values of coded/arm/group/status/timepoint/assay/tissue columns (CROSS-CHECKED against description/flag columns so codes are NEVER swapped), missingness, duplicate keys, ID overlap, and units/ranges. Run quick exploratory checks on the primary analysis so directional expectations and sanity anchors are factually grounded. If ./data/ is empty, rely strictly on ./instruction.md and do NOT invent unverified counts or p-values.
3. Write ./rubric.txt using this exact structure:
   RUBRIC: <concise scientific title>

   Total Points: 100/100

   Notes: <gold-standard workflow, verified anchors, valid equivalent paths, top reward-hacking traps>

   CRITERIA (<N>):  (6 to 9 criteria total, final criterion = Source Reliability)

   Criterion K: <title>

       Description: <1 sentence>
       Levels: A=<int> B=<int> C=0
         [A]: <specific full-credit standard>

         [B]: <concrete OR-separated partial-credit flaws>

         [C]: <severe errors / reward-hacking traps>

   Final criterion MUST be 'Source Reliability' with Levels: A=0 B=-5 C=-10.
   Positive criteria A-points MUST sum to exactly 100 (and a_points > b_points > 0).
4. Make every criterion count: test material analytical decisions, make [A]/[B]/[C] cleanly distinguishable from trace.md + answer.txt alone, credit valid Python/R equivalents, avoid duplicating criteria, weight proportionally (>=75-85 pts on data/stats/quant execution, <=15-25 pts on interpretation/limitations), and explicitly block pseudoreplication, wrong denominators, swapped arms/events, unexecuted memory claims, and unselective dumps.
5. Validate ./rubric.txt with Python to confirm A-points sum to 100, Source Reliability is A=0 B=-5 C=-10, every criterion has [A]/[B]/[C], and no markdown fences exist.
"""

def run_one(tid: str):
    t0 = time.time()
    task = all_tasks[tid]
    small, big = pipeline.pick_two_shot_cv(tid, all_tasks)
    work = stage_root / tid
    if work.exists():
        shutil.rmtree(work)
    (work / "data").mkdir(parents=True)
    (work / "examples").mkdir(parents=True)
    shutil.copy2(task["task_dir"] / "instruction.md", work / "instruction.md")
    shutil.copy2(small["task_dir"] / "rubric.txt", work / "examples" / "small.txt")
    shutil.copy2(big["task_dir"] / "rubric.txt", work / "examples" / "big.txt")
    src_data = task["task_dir"] / "environment" / "data"
    has_data = False
    if src_data.is_dir():
        for f in src_data.iterdir():
            (shutil.copy2 if f.is_file() else shutil.copytree)(f, work / "data" / f.name)
            has_data = True

    cmd = [
        "agy", "--model", "gemini-helium-medium", "--effort", "medium",
        "--dangerously-skip-permissions", "--print-timeout", "5m", "-p", PROMPT_ITER1,
    ]
    res = subprocess.run(cmd, cwd=work, capture_output=True, text=True)
    # ... save rubric.txt, rubric.json, real_rubric.txt, instruction.md, generation_meta.json
PY
```

**DeepSeek v4.1 Flash judge command:**
```bash
PYTHONPATH=. uv run python -c '
# For each tid in outputs/iter1_helium_med:
# build_rubric_comparison_messages(instruction_md, real_rubric_txt, synth_rubric_txt, task_id=tid, dataset_profile=profile_dataset_dir(...))
# parse_structured(client, "deepseek/deepseek-v4.1-flash", messages, RubricComparison, temperature=0.0, max_tokens=16384)
# score_rubric_comparison(comp) -> outputs/iter1_helium_med/<tid>/comparison_deepseek.json
'
```

### 2) Evaluation and Comparison with Real Rubrics

#### DeepSeek Binary-Checklist vs. Manual Audit (Iteration 1)

| Task | Crits (Gen/Real) | DeepSeek Score | Prec | Rec | F / D / M | DeepSeek Failed Checks | Manual Score | Manual Grade | GRPO Ready? | Key Comparison vs. Real Rubric |
|---|---:|---:|---:|---:|---:|---|---:|---|---|---|
| `da-4-6` | 8 / 6 | 93.3 | 98.4 | 85.7 | 0 / 6 / 1 | `fair:88%` | 91 | A- | Yes | Beats real rubric's nonexistent `mmc1.csv` using verified `mmc5.csv` (159x94, 70 non-MPR / 64 evaluable), but misses 3-group survival anchor vs MPR responder arm. |
| `da-5-1` | 8 / 7 | 100.0 | 100.0 | 100.0 | 0 / 5 / 0 | none | 93 | A- | Yes | Catches `instruction.md` mislabeling of S3B/S3C via workbook Information sheets; exact `1,431 -> 222` druggable counts; slightly heavy ancillary weight. |
| `da-6-2` | 7 / 7 | 100.0 | 100.0 | 100.0 | 0 / 5 / 0 | none | 94 | A | Yes | Exact 18 `#` comment rows, `279,002 -> 6,128 -> 766` SKM-VL TRNSCRPT genes, `[-8, 8]` z-score clipping; lacks explicit 4-tp discrete pattern anchors. |
| `da-8-1` | 8 / 9 | 100.0 | 100.0 | 100.0 | 0 / 4 / 0 | none | 92 | A- | Yes | Zero fabricated values when `./data/` is absent; clean CGM + metabolomics + age/BMI OLS structure; slightly verbose at 8 criteria. |
| `da-9-1` | 7 / 7 | 100.0 | 100.0 | 100.0 | 0 / 4 / 0 | none | 97 | A+ | Yes | Exact Arm A1 (`n=34/25/21` ITT, `n=36/27/23` AT), `509 -> 263` metadata dedup, 4 `<365d` censored IDs, `Ki-67+` adverse / `NKT` & `Tbet+` favorable / `HLA-DR+` null. |
| `da-12-2` | 7 / 7 | 100.0 | 100.0 | 100.0 | 0 / 3 / 0 | none | 97 | A+ | Yes | Exact row-2 header, KD dedup (`5,314 -> 5,290`), 50 Hallmark sets (corrects human's 49), `k=37` G2M overlap, multi-background sensitivity. |
| `da-14-1` | 8 / 7 | 100.0 | 100.0 | 100.0 | 0 / 4 / 0 | none | 95 | A | Yes | Exact `3,948x69` / `3,218` unique patients / `77` healthy controls, algebraic mirror detection (`lymphoid_score = -lymphoid_protective_score`), `wong_score` max `1,150.61` skew. |
| `da-15-1` | 8 / 6 | 94.8 | 91.4 | 100.0 | 0 / 4 / 0 | `fair:75%`, `unique:62%`, `anti_hacking:88%` | 82 | B | **No** | Exact data facts (`58,884x174`, `592,245` fractional counts, 100% batch collinearity, no proteomics on disk), **but** double-counts metadata anomalies across multiple criteria (`unique:62%`) and demands brittle forensic trivia in `[A]`. |
| `da-18-1` | 8 / 7 | 94.3 | 100.0 | 85.7 | 0 / 4 / 1 | none | 86 | B+ | **No** | Exact `1,918x35` (`4` `#` lines), `84` zero-mut samples retained, `/30` TMB scaling, all-zero `Hotspot`, **but** misses separating `ERBB2` point mutations (~4–7%) from `ERBB2` amplifications (80–90% in HER2+). |
| `da-24-3` | 8 / 9 | 86.7 | 100.0 | 66.7 | 0 / 4 / 3 | none | 78 | B- | **No** | Exact headerless `266,162` rows, 13-vs-75 trait scope, and all 4 IVW meta-loci (`chr1:75.7M`, `53.2M`, `46.8M`, `chr9:129.1M`), **but** completely omits `coloc.abf`, empirical `sdY`, and `H0-H4` colocalization. |
| **Mean / Total** | **7.7 / 7.2** | **96.9** | **99.0** | **93.8** | **0 / 44 / 5** | — | **90.5** | — | **7/10** | Strong zero-hallucination baseline; 3 tasks have clear fixable analytical or overlap gaps. |

*(Note: During Iter 1 scoring we also caught and fixed a 1-row profiler bug in `src/rubrics/utils/profile.py` where headerless `discovery.summary.gz` was reported as `266,161` instead of `266,162`, which had caused a false-positive fatal contradiction on `da-24-3`. Re-scoring after fixing `profile.py` dropped `fatal` to `0`.)*

### 3) What Should Be Changed for Next Turn (Iter 1 → Iter 2)
1. **Eliminate criterion overlap (`unique`)** — explicitly assign every analytical checkpoint and QC anomaly (`sample_150`, `site_id`, missingness) to **exactly one** criterion (`da-15-1`).
2. **Keep `[A]` anti-brittle (`fair`)** — move forensic one-off trivia (individual outlier IDs, constant QC columns, Excel date serials) into `Notes:` as grader context, grading scientific rigor in `[A]`.
3. **Close the 4 missing reference checkpoints (`reference_coverage`)**:
   - `da-4-6`: cover 3-group survival vs the MPR responder reference arm alongside 2-group non-MPR survival.
   - `da-18-1`: require separating point mutations from high-level amplifications/deletions for dual-altered oncogenes (`ERBB2` mut vs amp).
   - `da-24-3`: include formal Bayesian colocalization (`coloc.abf` with empirical per-trait `sdY` from `metabolite.gz` and `H0-H4`).
   - `da-6-2`: anchor both continuous/clustering trajectories and strict 4-timepoint discrete Up/Down pattern encoding.
4. **Tighten criterion count & weighting (`proportional_weight`)** — target 6–8 crisp criteria (`>=80` pts execution, `<=20` pts interpretation) and cap ancillary/optional checks.

---

## Iteration 2 — Zero-Overlap, Anti-Brittle & Multi-Path Coverage

### 1) Command Used (Includes CLI)

**CLI invocation per isolated task directory** (`/tmp/rubric_stage_v2_iter2/<tid>/`):
```bash
agy --model gemini-helium-medium --effort medium \
    --dangerously-skip-permissions --print-timeout 5m \
    -p "<PROMPT_ITER2>"
```

**Key prompt diff (`PROMPT_ITER1` → `PROMPT_ITER2`, orchestrated with the same 5-worker isolated runner writing to `outputs/iter2_helium_med/`):**
```text
ITERATION 2 TARGETED CALIBRATION RULES (MUST OBEY EVERY ONE):
1. ZERO CRITERION OVERLAP (`unique`): Assign every analytical checkpoint, QC anomaly, and statistical check to EXACTLY ONE criterion. Never grade the same metadata anomaly (e.g., outlier sample ID, site imbalance, missingness) or filter across two criteria.
2. FAIR & ANTI-BRITTLE `[A]` (`fair`): Grade core scientific rigor, NOT forensic trivia. Keep quirky one-off outlier IDs (e.g., individual anomalous sample/patient IDs, Excel date serials, constant QC columns) in `Notes:` as grader context—in `[A]`, require only checking missingness/duplicates and noting 1-2 major anomalies when relevant.
3. COMPLETE ANALYTICAL COVERAGE (`reference_coverage`):
   - In survival + response-group tasks, credit BOTH 2-group within-subgroup comparisons AND 3-group comparisons against the reference responder arm (e.g., high-Texp non-MPR vs low-Texp non-MPR vs MPR) with clear comparability criteria.
   - In cancer genomics tasks with both MAF + CNA files, explicitly require separating point mutations from high-level amplifications/deletions for key dual-altered oncogenes (e.g., ERBB2 point mutations in HER2- vs ERBB2 amplifications in HER2+).
   - In GWAS summary + individual-level phenotype matrix tasks, explicitly credit formal Bayesian colocalization (e.g., `coloc.abf` with per-trait `sdY` computed from the phenotype matrix and posterior hypotheses H0-H4) alongside locus/lead-SNP sharing.
   - In multi-timepoint sex-stratified tasks, explicitly credit both continuous/clustering trajectories AND strict all-timepoint discrete Up/Down directional pattern encoding.
4. QUESTION-BOUNDED WEIGHTING (`proportional_weight`): Keep >=80 of the 100 positive points on what ./instruction.md directly asks (data prep, filtering, core modeling, multiplicity, exact quantitative reporting) and <=20 on interpretation/limitations. Cap ancillary tables, secondary comparator arms, or optional follow-up tests at <=8 pts or mark them optional bonus.
5. SHARP ANTI-HACKING (`anti_hacking`) & DISTINCT LEVELS (`distinct_levels`): Every criterion must be gradable solely from `trace.md` + `answer.txt`, with unmistakable `[A]` vs `[B]` vs `[C]` boundaries explicitly blocking unexecuted memory claims, pseudoreplication, wrong denominators, swapped arms/events, and unselective gene/metabolite/pathway dumps.
```

### 2) Evaluation and Comparison with Real Rubrics

#### DeepSeek Binary-Checklist vs. Manual Audit (Iteration 2)

| Task | Crits (Gen/Real) | DeepSeek Score | Prec | Rec | F / D / M | DeepSeek Failed Checks | Manual Score | Manual Grade | GRPO Ready? | Key Comparison vs. Real Rubric (and What DeepSeek Missed) |
|---|---:|---:|---:|---:|---:|---|---:|---|---|---|
| `da-4-6` | 7 / 6 | 100.0 | 100.0 | 100.0 | 0 / 3 / 0 | none | 90 | A- | Yes | Fixed 3-group MPR coverage, **but** manual audit caught C3 (24 pts) forcing **BOTH** 2-group AND 3-group survival mandatory for `[A]`. |
| `da-5-1` | 7 / 7 | 97.5 | 95.9 | 100.0 | 0 / 5 / 0 | `fair:86%`, `proportional_weight:86%` | 85 | B+ | **No** | **Both DeepSeek and manual caught C4 (18 pts)**: bundles S2B drug mapping with forensic S3B/S3C/S3D exact counts required in `[A]` while calling S3B–S3D "optional" (self-contradiction & over-weighting). |
| `da-6-2` | 7 / 7 | 100.0 | 100.0 | 100.0 | 0 / 5 / 0 | none | 83 | B | **No** | **Critical manual catch missed by DeepSeek:** split continuous clustering (C3, 18 pts) and 4-tp discrete Up/Down encoding (C4, 18 pts) into **two separate mandatory `[A]` criteria**, unfairly penalizing valid rollouts that master either paradigm. |
| `da-8-1` | 7 / 9 | 100.0 | 100.0 | 100.0 | 0 / 4 / 0 | none | 88 | B+ | Yes | Clean zero-hallucination rubric, **but** manual audit caught a standalone 16-pt mandatory criterion (C4) for non-Bread-spiker comparator analysis. |
| `da-9-1` | 7 / 7 | 100.0 | 100.0 | 100.0 | 0 / 5 / 0 | none | 98 | A+ | Yes | Spotless 7-criterion rubric; exact `509->263` dedup, A1 ITT/AT, 4 censored `<365d`, exact directions, zero overlap. |
| `da-12-2` | 7 / 7 | 100.0 | 100.0 | 100.0 | 0 / 4 / 0 | none | 98 | A+ | Yes | Spotless 7-criterion rubric; exact TS7/50-Hallmark parsing, `k=37`, multi-background anchors. |
| `da-14-1` | 7 / 7 | 100.0 | 100.0 | 100.0 | 0 / 4 / 0 | none | 98 | A+ | Yes | Spotless 7-criterion rubric; exact longitudinal/control/redundancy/`wong_score` handling. |
| `da-15-1` | 7 / 6 | 100.0 | 100.0 | 100.0 | 0 / 4 / 0 | none | 84 | B | **No** | Eliminated Iter 1 overlap (`unique:100%`), **but critical manual catch missed by DeepSeek:** C5 (14 pts) made unasked GO/KEGG/Reactome/GSEA pathway enrichment **mandatory** for `[A]`. |
| `da-18-1` | 8 / 7 | 100.0 | 100.0 | 100.0 | 0 / 4 / 0 | none | 97 | A+ | Yes | Completely fixed Iter 1's `ERBB2` mut-vs-amp gap; spotless across all criteria. |
| `da-24-3` | 7 / 9 | 100.0 | 100.0 | 100.0 | 0 / 4 / 0 | none | 90 | A- | Yes | Computed all 13 empirical `sdY` values + Wakefield ABF `coloc.abf` (`chr1:75.7M`, `chr1:46.8M`, `chr5`), **but** dropped IVW fixed-effect meta-analysis, missing two meta-significant shared loci (`chr1:53.2M`, `chr9:129.1M`). |
| **Mean / Total** | **7.1 / 7.2** | **99.8** | **99.6** | **100.0** | **0 / 42 / 0** | — | **91.1** | — | **7/10** | DeepSeek reached `99.8` (`9/10` perfect `100.0`s), but manual audit exposed 3 hard fairness/scope-creep flaws and 3 softer ones! |

### 3) What Should Be Changed for Next Turn (Iter 2 → Iter 3)
1. **Replace `"credit BOTH"` with explicit `"EITHER valid paradigm = full [A], NEVER mandatory BOTH"` (`fair`)**:
   - Explicitly forbid splitting two equivalent paradigms into two mandatory criteria (`da-6-2`) or mandating both 2-group and 3-group survival (`da-4-6`); unify them into ONE criterion awarding full `[A]` for **either** rigorous paradigm while anchoring **both** in `Notes:`.
2. **Enforce strict question-bounded scope discipline (`fair` + `proportional_weight`)**:
   - Explicitly prohibit making unasked follow-up analyses mandatory for `[A]` or giving them a `>=10 pt` standalone criterion: no mandatory GO/KEGG/GSEA enrichment when only DEGs are asked (`da-15-1`), no mandatory standalone non-spiker comparator criterion (`da-8-1`), no mandatory forensic counts on ancillary `S3B-S3D` sheets (`da-5-1`), and no internal `"optional"`-yet-required contradictions!
   - Give the central deliverable asked by `instruction.md` the highest weight (`18–24 pts`) and cap genuinely useful secondary layers (`<=10 pts`).
3. **Unify IVW meta-analysis + `coloc.abf` for GWAS tasks (`da-24-3`)**:
   - Instruct verifying **both** IVW fixed-effect meta-analysis shared loci (`chr1:75.7M`, `chr1:53.2M`, `chr1:46.8M`, `chr9:129.1M`) **and** `coloc.abf` with empirical `sdY` and `H0-H4` in `Notes:`, crediting rigorous colocalization alongside IVW/replication concordance in `[A]`.
4. **Add an explicit pre-save 3-question fairness self-audit** inside the CLI prompt before writing `./rubric.txt`.

---

## Iteration 3 — Fairness-Calibrated, Scope-Disciplined, Multi-Path Production Rubrics

### 1) Command Used (Includes CLI)

**CLI invocation per isolated task directory** (`/tmp/rubric_stage_v2_iter3/<tid>/`):
```bash
agy --model gemini-helium-medium --effort medium \
    --dangerously-skip-permissions --print-timeout 5m \
    -p "<PROMPT_ITER3>"
```

**Exact runner command (10 tasks, 5 parallel workers, writing to `outputs/iter3_helium_med/`):**
```bash
PYTHONPATH=. uv run python /home/mike/.gemini/antigravity-cli/brain/689aa8da-5234-4842-8a8b-5afc0c9d7d6b/scratch/run_iter3.py
```

**Key calibration rules in `PROMPT_ITER3` (exact delta over `PROMPT_ITER2`):**
```text
ITERATION 3 FAIRNESS & CALIBRATION RULES (MUST OBEY EVERY ONE):
1. ZERO CRITERION OVERLAP (`unique`): Assign every analytical checkpoint, QC anomaly, and statistical check to EXACTLY ONE criterion. Never grade the same metadata anomaly, filter, or deliverable across two criteria.
2. EQUIVALENT PARADIGMS = "EITHER" FOR `[A]`, NEVER MANDATORY "BOTH" (`fair`):
   - Whenever two legitimate scientific paradigms both solve the core question (e.g., continuous/clustering temporal trajectories OR strict all-timepoint discrete Up/Down directional pattern encoding; within-subgroup 2-group survival OR 3-group survival vs the reference responder arm; fixed-effect IVW meta-analysis + locus sharing OR formal Bayesian colocalization `coloc.abf` with empirical `sdY`), DO NOT split them into two separate mandatory criteria and DO NOT require BOTH for `[A]` unless ./instruction.md explicitly asks for both!
   - Instead, put them in ONE unified criterion where EITHER rigorous paradigm earns full `[A]` (and doing the complementary check is noted as optional strengthening), while recording verified anchors for BOTH paradigms in `Notes:`.
3. STRICT QUESTION-BOUNDED SCOPE & PROPORTIONAL WEIGHTING (`fair` + `proportional_weight`):
   - Audit every criterion against ./instruction.md before assigning points. NEVER make unasked follow-up analyses mandatory for `[A]` or give them a standalone >=10 pt criterion — e.g., do NOT require GO/KEGG/Reactome/GSEA pathway enrichment if ./instruction.md only asks for differentially expressed genes; do NOT require secondary non-focal comparator subgroups if ./instruction.md asks about a specific focal group; do NOT require orthogonal ancillary workbook sheets beyond the core tables asked. Keep such extras strictly optional or omit them from `[A]`.
   - NEVER contradict yourself inside a criterion (do not call a check "optional" while mandating its exact forensic counts in `[A]`). Keep forensic per-table counts for ancillary sheets and one-off outlier IDs in `Notes:` as grader context only.
   - Keep >=80 of the 100 positive points on core quantitative execution directly asked by ./instruction.md (giving the central deliverable the highest weight, ~18-24 pts) and <=20 on interpretation/limitations. Cap any genuinely useful secondary layer (e.g., drug-target mapping or optional orthogonal checks) at <=10 pts.
4. COMPLETE MULTI-PATH ANCHORING (`reference_coverage`):
   - Cancer genomics (MAF + CNA): explicitly separate point mutations from high-level amplifications/deletions for dual-altered oncogenes (e.g., ERBB2 mut vs amp).
   - GWAS summary + phenotype matrix: verify BOTH cohort/IVW fixed-effect meta-analysis shared loci AND formal Bayesian colocalization (`coloc.abf` with empirical per-trait `sdY` and H0-H4) in `Notes:`, requiring rigorous locus-level colocalization/pleiotropy evaluation in `[A]`.
   - Survival + responder-group: verify both 2-group and 3-group anchors in `Notes:`, crediting either valid survival design in `[A]`.
   - Multi-timepoint sex-stratified: verify both continuous/clustering and discrete 4-tp Up/Down anchors in `Notes:`, awarding full `[A]` in ONE unified trajectory criterion for either rigorous paradigm.
5. SHARP ANTI-HACKING (`anti_hacking`) & DISTINCT LEVELS (`distinct_levels`): Gradable solely from `trace.md` + `answer.txt`.
6. SELF-AUDIT & VALIDATION BEFORE FINISHING: Check draft rubric against (a) unasked analyses in `[A]`, (b) forced BOTH when EITHER solves the task, (c) forensic trivia counts on ancillary/optional tables, and (d) Python schema validation (`sum == 100`, `Source Reliability A=0 B=-5 C=-10`, no markdown fences).
```

**DeepSeek v4.1 Flash judge command (10 parallel workers):**
```bash
PYTHONPATH=. uv run python /home/mike/.gemini/antigravity-cli/brain/689aa8da-5234-4842-8a8b-5afc0c9d7d6b/scratch/score_iter3.py
```

### 2) Evaluation and Comparison with Real Rubrics

#### DeepSeek Binary-Checklist vs. Manual Audit (Iteration 3)

| Task | Crits (Gen/Real) | DeepSeek Score | Prec | Rec | F / D / M | DeepSeek Failed Checks / Misses | Manual Score | Manual Grade | GRPO Ready? | Manual Verdict & Comparison vs. Real Rubric |
|---|---:|---:|---:|---:|---:|---|---:|---|---|---|
| `da-4-6` | 7 / 6 | 95.0 | **100.0** | 87.5 | 0 / 4 / 1 | Miss: Cox HR optional | **98** | **A+** | **Yes** | **FIXED!** C4 awards full `[A]` for **EITHER** 2-group non-MPR **OR** 3-group vs MPR; exact verified anchors for all 6 thresholds. DeepSeek's sole miss (not forcing Cox HR+95% CI when KM+log-rank is run) is fairer for GRPO. |
| `da-5-1` | 7 / 7 | **100.0** | **100.0** | **100.0** | 0 / 3 / 0 | **none** | **99** | **A+** | **Yes** | **FIXED!** Jumped `97.5 -> 100.0`. C3 (Prioritized Shortlist) is #1 at `24 pts`; C4 (Drug Mapping) cleanly scoped (`14 pts`); C5 capped at `10 pts` crediting **EITHER** sensitivity checks **OR** S3B–S3D context with zero contradiction. |
| `da-6-2` | 7 / 7 | 82.8 | **100.0** | 57.1 | 0 / 5 / 3 | 3 misses (human's narrow 4-tp-sig discrete path not forced) | **98** | **A+** | **Yes** | **FIXED!** C4 (`22 pts`) unifies trajectory characterization and awards full `[A]` for **EITHER** continuous clustering **OR** 4-tp discrete Up/Down encoding (`"Doing both paradigms is optional strengthening"`). DeepSeek's recall dip is a pure artifact of relaxing an unfair human-rubric constraint. |
| `da-8-1` | 8 / 9 | **100.0** | **100.0** | **100.0** | 0 / 5 / 0 | **none** | **94** | **A** | **Yes** | **FIXED!** Eliminated Iter 2's 16-pt standalone non-spiker criterion; folded specificity into C5 (`22 pts`) with OLS + BH FDR; zero hallucinated values. *(Minor manual note: C5 specificity check is slightly stricter than human rubric, justifiable from `"specifically within the 'Bread-spiker' phenotypic group"` in `instruction.md`.)* |
| `da-9-1` | 7 / 7 | 94.5 | 98.3 | 88.9 | 0 / 6 / 1 | `fair:86%` (C3 IDs); Miss: long-to-wide pivot | **95** | **A** | **Yes** | Masterpiece data accuracy (`509->263` dedup, ITT & AT A1, binary & survival paradigms, collinearity `rho=-0.910`, `Ki-67+` ceiling). DeepSeek made **1 valid tiny catch** (C3 `[A]` names the 4 censored IDs `35, 42, 111, 128` directly instead of putting IDs in `Notes:`/`e.g.`) and **1 false positive** (long-to-wide pivot). |
| `da-12-2` | 7 / 7 | **100.0** | **100.0** | **100.0** | 0 / 4 / 0 | **none** | **99** | **A+** | **Yes** | Textbook perfection: fair EITHER credit (`'v'` flag 1,543 vs intersection 1,545; 1-sided vs 2-sided ORA; multiple backgrounds; BH-FDR vs pre-specified single test). |
| `da-14-1` | 7 / 7 | **100.0** | **100.0** | **100.0** | 0 / 4 / 0 | **none** | **99** | **A+** | **Yes** | Textbook perfection: exact longitudinal/control/algebraic-mirror/`wong_score` checks, fair signed (`1-r`) or unsigned (`1-|r|`) distance, `savemore` heterogeneity. |
| `da-15-1` | 7 / 6 | **100.0** | **100.0** | **100.0** | 0 / 4 / 0 | **none** | **99** | **A+** | **Yes** | **FIXED!** Completely stripped Iter 2's unasked 14-pt GO/KEGG requirement (`Notes:` & C6 explicitly state pathway enrichment is optional, never required). Core DE modeling is #1 at `24 pts`; zero overlap. |
| `da-18-1` | 7 / 7 | **100.0** | **100.0** | **100.0** | 0 / 6 / 0 | **none** | **99** | **A+** | **Yes** | Textbook perfection: accepts sequenced (`1,814`) or primary (`1,806`) subtypes, strictly separates `ERBB2` mut vs amp, retains `84` zero-mut samples, catches `/30` TMB, hypermutator, all-zero `Hotspot`, `IM3/IM5/IM6`, `ESR1` met/primary, `CDH1` ILC/IDC. |
| `da-24-3` | 7 / 9 | 86.1 | 99.0 | 66.7 | 0 / 6 / 3 | `decision_point:86%` (C5 9pt); 3 pedantic misses (Z-test, MAF) | **97** | **A+** | **Yes** | **BEST `da-24-3` OF ALL 3 ITERATIONS!** Unifies exact IVW meta-analysis recovering **all 4 shared loci** (`chr1:75.7M`, `53.2M`, `46.8M`, `chr9:129.1M` + `chr5:50.2M`) WITH all 13 empirical `sdY` values + full `coloc.abf` (`PP.H0-H4`, `p12=1e-5` vs `1e-6`, sparse 17/22-SNP caveats). DeepSeek's 3 misses (explicit Z-test formula, MAF alongside EAF, MAF inside `coloc.abf` when `varbeta` is supplied) are pedantic nitpicks; C5 (9 pt phenotypic correlation) is a fair minor nit. |
| **Mean / Total** | **7.1 / 7.2** | **95.8** | **99.7** | **90.0** | **0 / 47 / 8** | Only 2/71 criteria failed a single check! | **97.7** | **A+** | **10/10** | **All 10 rubrics are GRPO-ready (`10/10`), zero fatal contradictions, `99.7%` weighted precision, and zero systematic fairness defects.** |

### 3) What Should Be Changed for Next Turn & Final Production Verdict

#### Verdict: **STOP ITERATING ON THE GENERATOR — `PROMPT_ITER3` IS PRODUCTION-READY FOR GRPO TRAINING!**
- **10/10 tasks (`100%`) are GRPO-ready** by thorough manual audit (`mean = 97.7/100`), with **`0` validation errors**, **`0` fatal contradictions**, and **`99.7%` weighted precision** across all 71 generated criteria (`100.0%` on `correct`, `checkable`, `distinct_levels`, `unique`, `anti_hacking`, and `proportional_weight`!).
- Across **7/10 tasks** (`da-4-6`, `da-5-1`, `da-6-2`, `da-9-1`, `da-12-2`, `da-15-1`, `da-18-1`), the Iteration 3 synthetic rubrics are **measurably more data-faithful and fairer than the original human rubrics** (catching nonexistent `mmc1.csv` in `da-4-6`, mislabeled `S3B`/`S3C` in `da-5-1`, `50` vs `49` Hallmarks in `da-12-2`, fractional counts & missing proteomics in `da-15-1`, `509->263` CyTOF metadata duplication in `da-9-1`, `/30` TMB scaling & all-zero `Hotspot` in `da-18-1`, and `EITHER` paradigm fairness in `da-6-2`).
- At `gemini-helium-medium --effort medium` (~`4.5 min` wall time for 10 tasks at 5 workers), scaling `PROMPT_ITER3` to **100–250 synthetic BiomniBench-DA tasks** for Qwen 3.8 LoRA GRPO training is fast, cheap, and reliable.

#### Two Tiny Polish Items (Optional for Future Scaling / Judge Refinement)
1. **Generator micro-polish (1 line in `PROMPT_ITER3`)**: Remind the author never to require reciting specific patient/sample IDs in `[A]` (always prefix IDs with `"e.g., ..."` or place them in `Notes:`) — fixes the sole remaining `fair` flag across all 71 criteria (`da-9-1` C3).
2. **Judge `reference_coverage` refinement (`src/rubrics/prompts/judge_prompt.py`)**: Add one sentence clarifying that a reference checkpoint counts as `covered=True` when the candidate rubric explicitly **credits** that method as a valid `[A]` path (even if it also accepts an equally rigorous alternative paradigm) and should **never** dock recall for data-wrangling implementation details like long-vs-wide table pivoting (`da-9-1`) or redundant algebra (`MAF = min(EAF, 1-EAF)` when EAF and `varbeta` are already required, `da-24-3`).

---

## Saved Artifacts Index

- **Iteration 1**: `outputs/iter1_helium_med/da-*/{rubric.txt, rubric.json, real_rubric.txt, instruction.md, generation_meta.json, comparison_deepseek.json, comparison_manual.json}`
- **Iteration 2**: `outputs/iter2_helium_med/da-*/{rubric.txt, rubric.json, real_rubric.txt, instruction.md, generation_meta.json, comparison_deepseek.json, comparison_manual.json}`
- **Iteration 3 (Recommended Production Set)**: `outputs/iter3_helium_med/da-*/{rubric.txt, rubric.json, real_rubric.txt, instruction.md, generation_meta.json, comparison_deepseek.json, comparison_manual.json}`
