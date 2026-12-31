# Task: Distribution of Immune Dysregulation Subgroups in Critical Illness

## Question

What proportion of critically ill patients fall into each immune dysregulation subgroup? Using a z-score threshold of 1.65 relative to healthy controls, classify critically ill patients into the four framework quadrants and match the subgroup breakdown shown in Fig. 4g–h of the SUBSPACE study—where system-wide dysregulation is the largest subgroup (n = 1,050), followed by lymphoid dysregulation (n = 615), balanced (n = 564), and myeloid dysregulation (n = 133), yielding an odds ratio of 7.1 (95% CI 5.6–8.9) for severe illness when either axis is dysregulated.

## Data Files

- `subspace_score_table.csv` — Comma-delimited patient-level score table (3,948 data rows × 69 columns, ~2.2 MB).
  - Key columns: `accession` (patient identifier), myeloid/lymphoid subspace and SoM module scores (`mod1_score`, `mod2_score`, `mod3_score`, `mod4_score`, `detrimental_score`, `protective_score`, `som_score`), Sweeney scores and class probabilities (`inflammopathic_score`, `adaptive_score`, `coagulopathic_score`, `inflammopathic_prob`, `adaptive_prob`, `coagulopathic_prob`, `sweeney_endotype`), Yao scores (`yao_IA_score`, `yao_IC_score`, `yao_IN_score`), Wong score (`wong_score`), Davenport and Cano-Gamez SRS scores and class assignments (`davenport_endotype`, `davenport_SRSq`, `davenport_SRS1_prob`, `davenport_SRS2_prob`, `davenport_SRS3_prob`, `cano_endotype`, and related SRS fields), MARS signature scores, plus clinical covariates (severity/critical-illness status, cohort, age, sex, and mortality).
  - Known categorical values: `sweeney_endotype` = `['adaptive', 'coagulopathic', 'inflammopathic']`; `davenport_endotype` = `['SRS1', 'SRS2', 'SRS3']`; `cano_endotype` = `['SRS1', 'SRS2', 'SRS3']`.
