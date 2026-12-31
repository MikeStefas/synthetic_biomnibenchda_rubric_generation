# Task: NMF Stratification of NSCLC Tumor Immune Microenvironments Under Anti-PD-1 Therapy

## Question

Using cell-level immune annotations from post-neoadjuvant NSCLC tumors, construct a patient-by-immune-subtype proportion matrix and apply column-wise min–max scaling prior to Non-Negative Matrix Factorization (NMF). Determine the optimal factorization rank for stratifying patients into distinct tumor immune microenvironment (TIME) subtypes, and evaluate how the resulting subtypes differ in immune composition and pathological response rates.

## Data Files

Multi-patient immune scRNA-seq cohort from an anti-PD-1-treated NSCLC study (GSE243013) containing cell-level annotations and clinical response metadata.

- `GSE243013_NSCLC_immune_scRNA_metadata.csv.gz` — Gzip-compressed CSV (1,254,749 rows × 23 columns) with one row per tumor-infiltrating immune cell:
  - **Identifiers & QC**: `sampleID`, `cellID`, `sample_timepoint` (`pre_treatment`, `post_treatment` — restrict NMF input to `pre_treatment` baseline biopsies), `n_genes`, `n_genes_by_counts`, `total_counts`, `total_counts_mt`, `pct_counts_mt`, `total_counts_rb`, `pct_counts_rb`.
  - **Cell-type annotations**: `major_cell_type` (`B cell`, `Myeloid cell`, `T/NK cell`), `sub_cell_type`.
  - **Clinical & response variables**: `gender` (`F`, `M`), `age`, `smoking_history` (`N`, `Y`, `unknowm`), `cancer_type` (`LUAD`, `LUSC`), `pre_treatment_staging` (`IA2`–`IVB`, `unknowm`), `anti-PD1_therapy`, `chemotherapy`, `targeted_therapy`, `cycles` (`2`–`8`, `15`, `unknowm`), `pathological_response` (`MPR`, `non-MPR`, `pCR`, `unknowm`), `pathological_response_rate`, `radiological_response` (`CR`, `PD`, `PR`, `SD`, `unknowm`, plus Chinese-language annotations for non-evaluable atypical masses or marked remission).
  - **Parsing note**: Several missing categorical entries are spelled `'unknowm'` rather than `'unknown'` or `NA`.
