# Task: Consensus Clustering of Sepsis Endotyping Signatures

## Question

Which published sepsis transcriptomic endotyping signatures cluster together based on their pairwise score correlations across patients? Evaluate the correlation structure across the continuous endotyping scores from the available frameworks (including the Sweeney, Yao, Wong, Davenport/Cano SRS, MARS, and SoM module scores), identify the resulting signature clusters, and assess how consistently those groupings hold across alternative clustering or network representations.

## Data Files

- `subspace_score_table.csv` — Tab-delimited patient-level score table (3,948 data rows × 69 columns, ~2.2 MB). Note that despite the `.csv` extension, fields are separated by tabs and the first two lines contain study provenance comments, so column headers begin on line 3 (`sep='\t', header=2`).
  - Key columns: `accession` (patient identifier), myeloid/lymphoid subspace and SoM module scores (`mod1_score`, `mod2_score`, `mod3_score`, `mod4_score`, `detrimental_score`, `protective_score`, `som_score`), Sweeney scores and class probabilities (`inflammopathic_score`, `adaptive_score`, `coagulopathic_score`, `inflammopathic_prob`, `adaptive_prob`, `coagulopathic_prob`, `sweeney_endotype`), Yao scores (`yao_IA_score`, `yao_IC_score`, `yao_IN_score`), Wong score (`wong_score`), Davenport and Cano-Gamez SRS scores and class assignments (`davenport_endotype`, `davenport_SRSq`, `davenport_SRS1_prob`, `davenport_SRS2_prob`, `davenport_SRS3_prob`, `cano_endotype`, and related SRS fields), MARS signature scores, plus clinical and outcome covariates (age, sex, severity, and mortality).
  - Known categorical values: `sweeney_endotype` = `['adaptive', 'coagulopathic', 'inflammopathic']`; `davenport_endotype` = `['SRS1', 'SRS2', 'SRS3']`; `cano_endotype` = `['SRS1', 'SRS2', 'SRS3']`.
