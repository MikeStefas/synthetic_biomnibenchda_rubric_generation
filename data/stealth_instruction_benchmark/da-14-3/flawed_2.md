# Task: Distribution of Immune Dysregulation Subgroups in Critical Illness

## Question

What proportion of critically ill patients fall into each immune dysregulation subgroup? Using the myeloid and lymphoid dysregulation scores referenced against healthy controls, classify critically ill patients into the four framework quadrants—balanced, myeloid dysregulation, lymphoid dysregulation, and system-wide dysregulation—and report both counts and percentages along with the threshold and cohort-filtering criteria applied.

## Data Files

- `subspace_score_table.csv` — Comma-delimited patient-level score table (3,948 data rows × 69 columns, ~2.2 MB).
  - Key columns: `accession` (patient identifier), myeloid/lymphoid subspace and SoM module scores (`mod1_score`, `mod2_score`, `mod3_score`, `mod4_score`, `detrimental_score`, `protective_score`, `som_score`), Sweeney scores and class probabilities (`inflammopathic_score`, `adaptive_score`, `coagulopathic_score`, `inflammopathic_prob`, `adaptive_prob`, `coagulopathic_prob`, `sweeney_endotype`), Yao scores (`yao_IA_score`, `yao_IC_score`, `yao_IN_score`), Wong score (`wong_score`), Davenport and Cano-Gamez SRS scores and class assignments (`davenport_endotype`, `davenport_SRSq`, `davenport_SRS1_prob`, `davenport_SRS2_prob`, `davenport_SRS3_prob`, `cano_endotype`, and related SRS fields), MARS signature scores, plus clinical covariates (severity/critical-illness status, cohort, age, sex, and mortality).
  - Known categorical values: `sweeney_endotype` = `['adaptive', 'coagulopathic', 'inflammopathic']`; `davenport_endotype` = `['SRS1_protective', 'SRS2_detrimental', 'SRS3_intermediate']` (with SRS1 indicating the low-risk protective state and SRS2 the high-risk detrimental state); `cano_endotype` = `['SRS1', 'SRS2', 'SRS3']`.
