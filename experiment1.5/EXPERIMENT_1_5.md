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

## Evaluation Protocol
- Fitted prompts and thresholds strictly on a **25-task Dev split** (`150` rubrics: `25 real`, `50 valid`, `25 flawed_1fatal`, `25 flawed_30pct`, `25 flawed_50pct`).
- Tested generalization on a disjoint **25-task Unseen split** (`150` rubrics) from `data/stealth_benchmark` (see `BENCHMARK_GENERATION.md` for how the benchmark was generated).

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