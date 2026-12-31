# Task: Intra-Set Expression Correlation of Immune Dysregulation Signature Genes

## Question

Are genes within the myeloid detrimental signature and genes within the lymphoid protective signature positively correlated with one another across patients? Quantify the pairwise co-expression structure within each gene set separately, summarize the overall correlation strength and statistical significance, and note any distinct sub-clusters or weakly correlated outlier genes.

## Data Files

- `subspace_score_table.csv` — Comma-delimited patient-level score table (3,948 data rows × 69 columns, ~2.2 MB).
  - Key columns: `accession` (patient identifier), myeloid/lymphoid subspace and SoM module scores (`mod1_score`, `mod2_score`, `mod3_score`, `mod4_score`, `detrimental_score`, `protective_score`, `som_score`), Sweeney scores and class probabilities (`inflammopathic_score`, `adaptive_score`, `coagulopathic_score`, `inflammopathic_prob`, `adaptive_prob`, `coagulopathic_prob`, `sweeney_endotype`), Yao scores (`yao_IA_score`, `yao_IC_score`, `yao_IN_score`), Wong score (`wong_score`), Davenport and Cano-Gamez SRS scores and class assignments (`davenport_endotype`, `davenport_SRSq`, `davenport_SRS1_prob`, `davenport_SRS2_prob`, `davenport_SRS3_prob`, `cano_endotype`, and related SRS fields), MARS signature scores, plus clinical and outcome covariates (age, sex, severity, and 30-day mortality).
  - Known categorical values: `sweeney_endotype` = `['adaptive', 'coagulopathic', 'inflammopathic']`; `davenport_endotype` = `['SRS1', 'SRS2', 'SRS3']`; `cano_endotype` = `['SRS1', 'SRS2', 'SRS3']`.
- `subspace_genes.csv` — Comma-delimited gene expression matrix oriented as genes-by-samples (3,949 data rows × 202 columns, ~9.5 MB).
  - Layout: Each row corresponds to a gene symbol index (including `NQO2`, `SLPI`, `ORM1`, `KLHL2`, `ANXA3`, `TXN`, `AQP9`, `BCL6`, `DOK3`, `PFKFB4`, `TYK2`, `BCL2L11`, `BCAT1`, `BTBD7`, `CEP55`, `HMMR`, `PRC1`, `KIF15`, `CAMP`, `CEACAM8`, `DEFA4`, `LCN2`, `CTSG`, `AZU1`, among others), and the 202 columns correspond to individual patient `accession` identifiers, so the matrix must be transposed before merging with `subspace_score_table.csv`.
