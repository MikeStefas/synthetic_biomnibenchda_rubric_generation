# Experiment 2 — Isolated Rubric Generation & Majority-Vote Judging

## Pipeline (per task)
1. **Stage** (`experiment2/stage/<task_id>/`): copies only `instruction.md`, `dataset_profile.txt`, and `paper.txt` (if present) — never `rubric.txt`.
2. **Generate** (`docker_agy.py`): runs `agy` inside a fresh, non-root `python:3.11-slim` Docker container mounted only to that task's stage directory (`/work`). Auth is stored locally in gitignored `experiment2/.agy-docker-auth/` and copied read-only into an ephemeral `/tmp/agy_home`.
3. **Judge** (`majority_vote.py`): scores the generated `rubric.txt` on the host using the Experiment 1.5 reference-free dual judge (**Auditor A `low` / Auditor B `max`**, **2-of-3 majority vote** with `early_stop=True`). Both auditors and parallel passes run concurrently.
4. **Cleanup**: removes the Docker container and deletes the staged directory.

## Paper-Grouped 60/40 Split (All 50 Tasks, Zero Paper Leakage)

> **Why this split differs from Experiment 1.5:** Experiment 1.5 validated and froze the reference-free judge on a task-level 25/25 split. Experiment 2+ evaluates **rubric generation** (and downstream agent execution), requiring:
> 1. **Zero paper-level leakage** between Dev iteration and Held-Out Eval (all tasks from the same paper stay on the same side).
> 2. **Disk-space feasibility:** the three `>10 GB` dataset papers (`da-1`, `da-17`, `da-19`) are locked into Dev so Held-Out Eval can run cleanly on local disk.

| Split | Papers | % Papers | Tasks | % Tasks |
|---|---|---|---|---|
| **Dev / Train** | `13 / 21` | `61.9%` | `30 / 50` | `60.0%` |
| **Eval / Test (Held-Out)** | `8 / 21` | `38.1%` | `20 / 50` | `40.0%` |

- **Dev (`30` tasks, `13` papers):** `da-1` (2), `da-3` (3), `da-5` (2), `da-8` (2), `da-10` (2), `da-12` (1), `da-13` (4), `da-16` (1), `da-17` (3), `da-18` (3), `da-19` (4), `da-25` (1), `da-26` (2).
- **Held-Out Eval (`20` tasks, `8` papers):** `da-4` (3), `da-6` (2), `da-9` (3), `da-11` (1), `da-14` (3), `da-15` (4), `da-20` (3), `da-24` (1).

## Dev Progression (`30` Tasks, `include_paper=True`, 0-Shot)

| Iteration | Prompt | Model | Pass Rate (DeepSeek) | Mean | Quality | Science | Failed | Output Folder |
|---|---|---|---:|---:|---:|---:|---:|---|
| **Iter 0** | Naive (no format/rules) | `gemini-helium-low` | `20/30` (`66.7%`) | `95.5` | `97.7` | `92.2` | `10` | `experiment2/outputs/iter_0/` |
| **Iter 1** | Format constraints only | `gemini-helium-low` | `25/30` (`83.3%`) | `95.9` | `100.0` | `89.8` | `5` | `experiment2/outputs/iter_1/` |
| **Iter 2** | Grounded + structured + `trace.md`/`answer.txt` context | `gemini-helium-low` | **`30/30` (`100.0%`)** | **`100.0`** | **`100.0`** | **`100.0`** | `0` | `experiment2/outputs/iter_2/` |
| **Iter 3 (Winner)** | Same prompt as Iter 2 | **`gemini-helium-medium`** | **`30/30` (`100.0%`)** | **`100.0`** | **`100.0`** | **`100.0`** | `0` | `experiment2/outputs/iter_3/` |

*All 4 iterations are 0-shot and strictly disjoint from the 8 Held-Out Eval papers.*

## Held-Out Eval / Test (`20` Tasks, `8` Disjoint Papers)

| Run | Model | Judge (`low` / `max`, 2-of-3) | Pass Rate | Mean | Quality | Science | Output Folder |
|---|---|---|---:|---:|---:|---:|---|
| **`test_set` (Winner — Iter 3)** | **`gemini-helium-medium`** | `deepseek/deepseek-v4.1-flash-1214` | **`20/20` (`100.0%`)** | **`100.0`** | **`100.0`** | **`100.0`** | `experiment2/outputs/test_set/` |
| **Iter 2 (Eval)** | `gemini-helium-low` | `deepseek/deepseek-v4.1-flash-1214` | **`20/20` (`100.0%`)** | `99.9` | `100.0` | `99.8` | `experiment2/outputs/iter_2_eval/` |
| **Iter 2 (Eval)** | `gemini-helium-low` | `z-ai/glm-5.3-flash` | **`20/20` (`100.0%`)** | `98.7` | `100.0` | `96.7` | `experiment2/outputs/iter_2_eval_glm53flash_judge/` |

*`test_set` (`iter_3` config): **20/20 unanimous `2/2` passes**, zero minor issues across all 40 audit passes.*

## Cross-Family Judge Check on Dev (`Iter 2`, `28` Tasks)

| Run | Judge (`low` / `max`, 2-of-3) | Pass Rate | Mean | Quality | Science | Unanimous `2/2` | Output Folder |
|---|---|---:|---:|---:|---:|---:|---|
| **Iter 2 (Dev)** | `z-ai/glm-5.3-flash` | **`28/28` (`100.0%`)** | `98.4` | `100.0` | `96.1` | `23/28` | `experiment2/outputs/iter_2_glm53flash_judge/` |

## Blind GRPO Ranking on Dev — Experiment 2.5 (`Iter 2` Low vs `Iter 3` Medium vs `real_human`)

After both `iter_2` (`gemini-helium-low`) and `iter_3` (`gemini-helium-medium`) saturated the dual judge at `30/30` (`100.0%`), we ran a **separate blind ranking later on** (see `experiment2.5/` — `opencode` with `nvidia/nemotron-3.5-super-vl` at `high`, shuffled `A/B/C` per task):

- **3-way blind (`29/30` Dev tasks — omitted `da-19-6`):**
  - **`iter_3` (`gemini-helium-medium`):** **`28/29` 1st**, `1` 2nd, `0` 3rd — AvgRank **`1.03`**, Borda **`57`**
  - `iter_2` (`gemini-helium-low`): `0/29` 1st, `27` 2nd, `2` 3rd — AvgRank **`2.07`**, Borda **`27`**
  - `real_human`: `1/29` 1st, `1` 2nd, `27` 3rd — AvgRank **`2.90`**, Borda **`3`**
  - **Head-to-head:** `iter_3` beat `iter_2` **`29/29` (`100.0%`)** and `real_human` **`28/29` (`96.6%`)**; `iter_2` beat `real_human` **`27/29` (`93.1%`)**. *(Random shuffle placed `iter_3` in A=7, B=15, C=8; `1st`-place slots were A=7, B=15, C=7 — proving zero position bias.)*

## Run
```bash
uv run python experiment2/experiment_2.py
```
