# Experiment 1.5 — Reference-Free Dual Rubric Judge

## Background (Lessons from Experiment 1)
- **Reference-free:** Experiment 1 compared generated rubrics against the real human rubric, which we will not have in production/GRPO. Experiment 1.5 judges rubrics using only `instruction.md` and `dataset_profile.txt`.
- **Two calls beat one:** Splitting the audit into **2 separate API calls** — **Auditor A** (rubric engineering, fairness, anti-hacking, 60/40 exec/prose balance) and **Auditor B** (science, math, data-schema grounding, completeness) — worked much better than a single combined call.
- **Auditor reasoning effort (`low` / `max`):** Max hurt performance so early experiments only use low
- **Weighted quality scoring:** Weighting each criterion's quality score by its `[A]` points (and giving small `<10 pt` criteria slightly more slack than major criteria) stopped otherwise solid rubrics from failing for minor reasons.
- **Majority vote for final prod pipeline:** We take a 2-of-3 majority vote for the final verdict on each rubric because even at `temperature = 0`, there is still slight run-to-run variability.

## Judge Prompts & `Notes:` Handling
- The prompts are crafted to generalize and avoid overfitting to specific tasks.
- **Independent Verification:** Instructing Auditor B not to trust confident-sounding rubric text at face value and to verify every claim from first principles against `<task_instruction>` and `<dataset_profile>`. When `Notes:` sat inline at the top of `<candidate_rubric>`, a smooth-sounding `Notes:` preamble primed Auditor B into missing fatal errors in the criteria (`Dev 1fatal` dropped to `72%`).
- **Dedicated `Notes:` schema + separate handling + Auditor B `max` thinking gave the best results:** Moving `Notes:` into a separate `<rubric_notes>` block **after** `</candidate_rubric>`, giving both auditors dedicated structured-output fields (`NotesQualityAudit` / `NotesScienceAudit`), explicitly instructing the model to judge `Notes:` differently from scored criteria, and raising Auditor B's thinking effort to `max` produced the strongest overall accuracy on both Dev and Unseen.

## Evaluation Protocol (Original 50/50 Task-Level Split — Judge Calibration & Generalization)
- Fitted judge prompts and scoring thresholds strictly on a **25-task Dev split** (`150` rubrics: `25 real`, `50 valid`, `25 flawed_1fatal`, `25 flawed_30pct`, `25 flawed_50pct`).
- Tested judge generalization on a strictly disjoint **25-task Unseen split** (`150` rubrics) from `data/stealth_benchmark` (see `BENCHMARK_GENERATION.md` for how the benchmark was generated), then **froze** the judge for all downstream experiments.
- **Exp 1.5 Dev (25 tasks):** `da-1-3`, `da-3-3`, `da-3-5`, `da-4-6`, `da-5-1`, `da-6-2`, `da-8-2`, `da-9-1`, `da-9-7`, `da-10-3`, `da-12-2`, `da-13-3`, `da-13-6`, `da-14-3`, `da-15-1`, `da-15-7`, `da-16-1`, `da-17-3`, `da-18-1`, `da-18-7`, `da-19-3`, `da-19-6`, `da-20-3`, `da-24-3`, `da-26-2`
- **Exp 1.5 Unseen (25 tasks):** `da-1-4`, `da-3-4`, `da-4-1`, `da-4-7`, `da-5-3`, `da-6-5`, `da-8-3`, `da-9-2`, `da-10-1`, `da-11-1`, `da-13-1`, `da-13-5`, `da-14-1`, `da-14-8`, `da-15-2`, `da-15-8`, `da-17-1`, `da-17-5`, `da-18-5`, `da-19-1`, `da-19-4`, `da-20-1`, `da-20-4`, `da-25-1`, `da-26-4`

## Results (2-of-3 Majority Vote — `notes_schema`, `low` / `max`)

| Split | `real` | `valid` | `flawed_1fatal` | `flawed_30pct` | `flawed_50pct` | `flawed_all` | **Overall** |
|---|---|---|---|---|---|---|---|
| **Dev (150)** | `20/25` (`80%`) | `48/50` (`96%`) | `23/25` (`92%`) | `25/25` (`100%`) | `25/25` (`100%`) | `73/75` (`97.3%`) | `141/150` (`94.0%`) |
| **Unseen (150)** | `19/25` (`76%`) | `48/50` (`96%`) | `19/25` (`76%`) | `25/25` (`100%`) | `25/25` (`100%`) | `69/75` (`92.0%`) | `136/150` (`90.7%`) |

### Full Run Progression (2-of-3 Majority Vote)

#### Dev (`150` rubrics)

| Setup | Effort (A / B) | `real` | `valid` | `1fatal` | `30pct` | `50pct` | `flawed_all` | **Overall** |
|---|---|---|---|---|---|---|---|---|
| `notes_inline_baseline` (`Notes:` inline, no Notes schema) | `low` / `low` | 19/25 (76%) | 49/50 (98%) | 18/25 (72%) | 25/25 | 25/25 | 68/75 (90.7%) | 136/150 (90.7%) |
| `notes_inline_notes_prompt` (`Notes:` inline + extra Notes line) | `low` / `low` | 20/25 (80%) | 50/50 (100%) | 19/25 (76%) | 25/25 | 24/25 | 68/75 (90.7%) | 138/150 (92.0%) |
| `notes_inline_reverted_antisyco` (`Notes:` inline, original Anti-Syco) | `low` / `low` | 17/25 (68%) | 48/50 (96%) | 20/25 (80%) | 25/25 | 25/25 | 70/75 (93.3%) | 135/150 (90.0%) |
| `notes_schema` (dedicated Notes schema + `<rubric_notes>` at end) | `low` / `low` | 18/25 (72%) | 48/50 (96%) | 20/25 (80%) | 25/25 | 25/25 | 70/75 (93.3%) | 136/150 (90.7%) |
| `notes_schema` *(from run logs)* | `low` / `high` | ~20/25 | ~48/50 | 21/25 (84%) | 25/25 | 25/25 | 71/75 (94.7%) | — |
| **`notes_schema` (`dev__notes_schema__low_max__run1..3`)** | **`low` / `max`** | **20/25 (80%)** | **48/50 (96%)** | **23/25 (92%)** | **25/25** | **25/25** | **73/75 (97.3%)** | **141/150 (94.0%)** |

#### Unseen (`150` rubrics)

| Setup | Effort (A / B) | `real` | `valid` | `1fatal` | `30pct` | `50pct` | `flawed_all` | **Overall** |
|---|---|---|---|---|---|---|---|---|
| **`notes_schema` (`unseen__notes_schema__low_max__run1..3`)** | **`low` / `max`** | **19/25 (76%)** | **48/50 (96%)** | **19/25 (76%)** | **25/25** | **25/25** | **69/75 (92.0%)** | **136/150 (90.7%)** |

This is the best it can go. Though unseen 1fatal would be higher but it is acceptable

### Sensitivity Check (Excluded Unrevised Tasks)
Excluding the 7 unrevised tasks (`da-6-2`, `da-18-7`, `da-20-1`, `da-13-5`, `da-13-3`, `da-17-3`, `da-20-3`; `da-12-4` was already removed in BiomniBench-DA `v2.0.0`) leaves **43 tasks / 258 rubrics**:

| Split | Tasks | `real` | `valid` | `1fatal` | `30pct` | `50pct` | `flawed_all` | **Overall** |
|---|---:|---|---|---|---|---|---|---|
| **Dev** | 20 | `16/20` (`80.0%`) | `38/40` (`95.0%`) | `18/20` (`90.0%`) | `20/20` | `20/20` | `58/60` (`96.7%`) | **`112/120` (`93.3%`)** |
| **Unseen** | 23 | `18/23` (`78.3%`) | `45/46` (`97.8%`) | `17/23` (`73.9%`) | `23/23` | `23/23` | `63/69` (`91.3%`) | **`126/138` (`91.3%`)** |
| **All** | 43 | `34/43` (`79.1%`) | `83/86` (`96.5%`) | `35/43` (`81.4%`) | `43/43` | `43/43` | `121/129` (`93.8%`) | **`238/258` (`92.2%`)** |

### Post-Hoc Breakdown on Experiment 2's Paper-Grouped 60/40 Split (Frozen Judge Reference Only)
> **Note:** This table re-groups the already-frozen judge's saved outputs onto Experiment 2's paper-grouped 60/40 split (`experiment2/experiment_2.py`) solely to verify judge reliability on Experiment 2's Dev vs. Held-Out Eval partitions. It is **not** a fresh unseen test of the judge (9 of the 20 tasks in Exp 2's Eval papers belonged to Exp 1.5's original 25-task Dev split above; true unseen judge generalization is the `25/25` split reported earlier).

- **Exp 2 Dev (13 papers — `30` tasks / `180` rubrics):** `da-1`, `da-3`, `da-5`, `da-8`, `da-10`, `da-12`, `da-13`, `da-16`, `da-17`, `da-18`, `da-19`, `da-25`, `da-26`
- **Exp 2 Held-Out Eval (8 papers — `20` tasks / `120` rubrics):** `da-4`, `da-6`, `da-9`, `da-11`, `da-14`, `da-15`, `da-20`, `da-24`

#### Full 50 Tasks (`300` rubrics)

| Exp 2 Partition | Tasks | `real` | `valid` | `1fatal` | `30pct` | `50pct` | `flawed_all` | **Overall** |
|---|---:|---|---|---|---|---|---|---|
| **Exp 2 Dev (60/40)** | 30 | `22/30` (`73.3%`) | `57/60` (`95.0%`) | `26/30` (`86.7%`) | `30/30` | `30/30` | `86/90` (`95.6%`) | **`165/180` (`91.7%`)** |
| **Exp 2 Held-Out Eval (60/40)** | 20 | `17/20` (`85.0%`) | `39/40` (`97.5%`) | `16/20` (`80.0%`) | `20/20` | `20/20` | `56/60` (`93.3%`) | **`112/120` (`93.3%`)** |
| **All** | 50 | `39/50` (`78.0%`) | `96/100` (`96.0%`) | `42/50` (`84.0%`) | `50/50` | `50/50` | `142/150` (`94.7%`) | **`277/300` (`92.3%`)** |

#### Sensitivity Check (Excluding 7 Unrevised Tasks — `43` Tasks / `258` Rubrics)

| Exp 2 Partition | Tasks | `real` | `valid` | `1fatal` | `30pct` | `50pct` | `flawed_all` | **Overall** |
|---|---:|---|---|---|---|---|---|---|
| **Exp 2 Dev (60/40)** | 26 | `20/26` (`76.9%`) | `50/52` (`96.2%`) | `22/26` (`84.6%`) | `26/26` | `26/26` | `74/78` (`94.9%`) | **`144/156` (`92.3%`)** |
| **Exp 2 Held-Out Eval (60/40)** | 17 | `14/17` (`82.4%`) | `33/34` (`97.1%`) | `13/17` (`76.5%`) | `17/17` | `17/17` | `47/51` (`92.2%`) | **`94/102` (`92.2%`)** |
| **All** | 43 | `34/43` (`79.1%`) | `83/86` (`96.5%`) | `35/43` (`81.4%`) | `43/43` | `43/43` | `121/129` (`93.8%`) | **`238/258` (`92.2%`)** |