# Experiment 1.5 — Reference-Free Dual Rubric Judge

## Background (Lessons from Experiment 1)
- **Reference-free:** Experiment 1 compared generated rubrics against the real human rubric, which we will not have in production/GRPO. Experiment 1.5 judges rubrics using only `instruction.md` and `dataset_profile.txt`.
- **Two calls beat one:** Splitting the audit into **2 separate API calls** — **Auditor A** (rubric engineering, fairness, anti-hacking, 60/40 exec/prose balance) and **Auditor B** (science, math, data-schema grounding, completeness) — worked much better than a single combined call.
- **Low reasoning beats high/max:** DeepSeek at `high`/`max` effort overthought and falsely flagged good rubrics as wrong. Running both auditors at **`low`** effort (`deepseek/deepseek-v4.1-flash-1214`) gave better precision and stability.
- **Weighted quality scoring:** Weighting each criterion's quality score by its `[A]` points (and giving small `<10 pt` criteria slightly more slack than major criteria) stopped otherwise solid rubrics from failing for minor reasons.
- **Majority vote for final prod pipeline:** We take the majority vote of the two auditors for the final verdict on each rubric as even at temperature = 0 , there is still some variability in the output of the models 

## Judge Prompts
- The prompt has been crafted to be able to generalise and avoid overfitting in our current rubrics

## Evaluation Protocol
- Fitted prompts and thresholds strictly on a **25-task Dev split** (`150` rubrics: `25 real`, `50 valid`, `25 flawed_1fatal`, `25 flawed_30pct`, `25 flawed_50pct`).
- Tested generalization on a disjoint **25-task Unseen split** (`150` rubrics) from `data/stealth_benchmark` (see `BENCHMARK_GENERATION.md` for how the benchmark was generated).

## Results (2-of-3 Majority Vote)

| Split | `real` | `valid` | `flawed_1fatal` | `flawed_30pct` | `flawed_50pct` | `flawed_all` |
|---|---|---|---|---|---|---|
| **Dev (150)** | `18/25` (`72%`) | `48/50` (`96%`) | `23/25` (`92%`) | `25/25` (`100%`) | `25/25` (`100%`) | `73/75` (`97.3%`) |
| **Unseen (150)** | `21/25` (`84%`) | `50/50` (`100%`) | `19/25` (`76%`) | `25/25` (`100%`) | `25/25` (`100%`) | `69/75` (`92.0%`) |
