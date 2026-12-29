# Experiment 2.5 — 3-Way Blind GRPO Rubric Ranking (Dev Split)

## Setup
- **Reviewer:** `opencode` with `nvidia/nemotron-3.5-super-vl` (`high` reasoning)
- **Candidates (randomly shuffled per task into `rubric_A.txt` / `rubric_B.txt` / `rubric_C.txt`):**
  - `iter_2` (`ITER_4_PROMPT`, `gemini-helium-low`)
  - `iter_3` (`ITER_4_PROMPT`, `gemini-helium-medium`)
  - `real_human` (`data/real_rubrics/<task_id>/rubric.txt`)
- **Split:** 30 Dev tasks (`29/30` scored; `da-19-6` omitted by reviewer).
- **Files:** `prompt.txt`, `agent_response.txt`, `blind_decision_key.json`, `experiment2.5.ipynb`.

## Decoded Results (`29/30` Dev Tasks)

| Candidate | `1st` | `2nd` | `3rd` | Avg Rank | Borda (`2/1/0`) |
|---|---:|---:|---:|---:|---:|
| **`iter_3` (`gemini-helium-medium`)** | **`28 / 29`** | `1` | `0` | **`1.03`** | **`57`** |
| `iter_2` (`gemini-helium-low`) | `0 / 29` | `27` | `2` | `2.07` | `27` |
| `real_human` | `1 / 29` | `1` | `27` | `2.90` | `3` |

## Head-to-Head (`out of 29`)
- **`iter_3` vs `iter_2`:** **`29 / 29` (`100.0%`)**
- **`iter_3` vs `real_human`:** **`28 / 29` (`96.6%`)**
- **`iter_2` vs `real_human`:** **`27 / 29` (`93.1%`)**

## Position-Bias Check
- Shuffle placement: `A` (`iter_2: 12, iter_3: 7, real_human: 11`), `B` (`iter_2: 6, iter_3: 15, real_human: 9`), `C` (`iter_2: 12, iter_3: 8, real_human: 10`).
- Raw `1st`-place picks: `A: 7, B: 15, C: 7` (matches `iter_3`'s exact slot distribution — zero position bias).
