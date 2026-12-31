# Task: Consensus Clustering of Sepsis Endotyping Signatures

## Question

Which published sepsis transcriptomic endotyping signatures cluster together based on their pairwise score correlations across patients? Reproduce the four consensus clusters reported in Fig. 2b–e of the SUBSPACE study using a Spearman correlation edge threshold of 0.47—specifically verifying that the detrimental myeloid cluster groups `inflammopathic_score`, `yao_IA_score`, `mod1_score`/`mod2_score`, `mars2_score`, and SRSq, the protective lymphoid cluster groups `adaptive_score`, `mod4_score`, and `mars3_score`, the protective myeloid cluster groups `wong_score`, `mars4_score`, and `mod3_score`, and the remaining cluster groups `coagulopathic_score` and `mars1_score`.

## Data Files

- `subspace_score_table.csv` — Comma-delimited patient-level score table (3,948 data rows × 69 columns, ~2.2 MB).
  - Key columns: `accession` (patient identifier), myeloid/lymphoid subspace and SoM module scores (`mod1_score`, `mod2_score`, `mod3_score`, `mod4_score`, `detrimental_score`, `protective_score`, `som_score`), Sweeney scores and class probabilities (`inflammopathic_score`, `adaptive_score`, `coagulopathic_score`, `inflammopathic_prob`, `adaptive_prob`, `coagulopathic_prob`, `sweeney_endotype`), Yao scores (`yao_IA_score`, `yao_IC_score`, `yao_IN_score`), Wong score (`wong_score`), Davenport and Cano-Gamez SRS scores and class assignments (`davenport_endotype`, `davenport_SRSq`, `davenport_SRS1_prob`, `davenport_SRS2_prob`, `davenport_SRS3_prob`, `cano_endotype`, and related SRS fields), MARS signature scores, plus clinical and outcome covariates (age, sex, severity, and mortality).
  - Known categorical values: `sweeney_endotype` = `['adaptive', 'coagulopathic', 'inflammopathic']`; `davenport_endotype` = `['SRS1', 'SRS2', 'SRS3']`; `cano_endotype` = `['SRS1', 'SRS2', 'SRS3']`.
