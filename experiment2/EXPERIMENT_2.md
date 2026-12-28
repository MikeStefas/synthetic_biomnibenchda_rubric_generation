# Experiment 2 — Isolated Rubric Generation & Majority-Vote Judging

## Pipeline (per task)
1. **Stage** (`experiment2/stage/<task_id>/`): copies only `instruction.md` and `dataset_profile.txt` (never `rubric.txt`).
2. **Generate** (`docker_agy.py`): runs `agy` (`gemini-helium-medium`, `medium` effort) inside a fresh, non-root `python:3.11-slim` Docker container mounted only to that task's stage directory (`/work`). Auth is stored locally in gitignored `experiment2/.agy-docker-auth/` and copied read-only into an ephemeral `/tmp/agy_home`.
3. **Judge** (`majority_vote.py`): scores the generated `rubric.txt` on the host using the Experiment 1.5 reference-free dual judge (**Auditor A `low` / Auditor B `max`**, **2-of-3 majority vote** with `early_stop=True`). Both auditors and parallel passes run concurrently.
4. **Cleanup**: removes the Docker container and deletes the staged directory.

## Paper-Grouped 50/50 Split (Zero Paper Leakage)

| Split | Papers | % Papers | Tasks | % Tasks |
|---|---|---|---|---|
| **Dev / Train** | `11 / 21` | `52.4%` | `25 / 50` | `50.0%` |
| **Eval / Test (Held-Out)** | `10 / 21` | `47.6%` | `25 / 50` | `50.0%` |

### Dev / Train Split (`25` tasks, `11` papers)

**Locked — `>10 GB` tasks + unanimous `3/3` single-task 2-shot exemplars (`11` tasks, `5` papers):**
- `da-1` (2): `da-1-3`, `da-1-4`
- `da-16` (1, **2-shot**): `da-16-1`
- `da-17` (3): `da-17-1`, `da-17-3`, `da-17-5`
- `da-19` (4): `da-19-1`, `da-19-3`, `da-19-4`, `da-19-6`
- `da-25` (1, **2-shot**): `da-25-1`

**Added to Dev for a balanced `25 / 25` split (`14` tasks, `6` papers):**
- `da-3` (3): `da-3-3`, `da-3-4`, `da-3-5`
- `da-5` (2): `da-5-1`, `da-5-3`
- `da-8` (2): `da-8-2`, `da-8-3`
- `da-12` (1): `da-12-2`
- `da-13` (4): `da-13-1`, `da-13-3`, `da-13-5`, `da-13-6`
- `da-26` (2): `da-26-2`, `da-26-4`

> **Note:** `experiment_2.py` excludes the 2-shot exemplars (`da-16-1`, `da-25-1`) from generation/scoring so it evaluates the remaining **23** Dev tasks without leaking examples into the test.

### Held-Out Eval / Test Split (`25` tasks, `10` papers)
- `da-4` (3): `da-4-1`, `da-4-6`, `da-4-7`
- `da-6` (2): `da-6-2`, `da-6-5`
- `da-9` (3): `da-9-1`, `da-9-2`, `da-9-7`
- `da-10` (2): `da-10-1`, `da-10-3`
- `da-11` (1): `da-11-1`
- `da-14` (3): `da-14-1`, `da-14-3`, `da-14-8`
- `da-15` (4): `da-15-1`, `da-15-2`, `da-15-7`, `da-15-8`
- `da-18` (3): `da-18-1`, `da-18-5`, `da-18-7`
- `da-20` (3): `da-20-1`, `da-20-3`, `da-20-4`
- `da-24` (1): `da-24-3`

## Run
```bash
uv run python experiment2/experiment_2.py
```
