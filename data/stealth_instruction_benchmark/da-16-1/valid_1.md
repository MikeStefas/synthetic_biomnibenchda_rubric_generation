# Task: Unsupervised Transcriptomic Subtyping of NAFLD

## Question

To support patient stratification for clinical-trial enrichment in non-alcoholic fatty liver disease (NAFLD), can unsupervised analysis of hepatic RNA-seq profiles distinguish molecular subtypes that align with histological disease severity?

Apply appropriate expression normalization and dimensionality reduction / unsupervised clustering (hierarchical clustering and/or PCA) to the NAFLD disease samples from GSE135251, excluding healthy controls unless clearly justified. Evaluate whether the discovered clusters differ across available clinical and histological severity attributes (such as fibrosis stage, NAS score, NASH status, or early/moderate disease grouping), and report cluster distributions alongside suitable statistical tests and biological interpretation.

## Data Files

- `GSE135251/` — Directory of 216 per-sample HTSeq count files (`GSM*.counts.txt.gz`). Each file is a headerless, tab-delimited, two-column table (Ensembl gene ID and raw integer count; 64,257 rows). Trailing HTSeq summary rows (`__no_feature`, `__ambiguous`, `__too_low_aQual`, `__not_aligned`, `__alignment_not_unique`) must be removed prior to downstream gene-level analysis.
- `geo/GSE135251_family.soft.gz` — GEO SOFT family metadata file (9,336 lines) containing per-sample titles and `characteristics_ch1` fields (e.g., disease status, fibrosis stage, NAS score, group/stage annotations).
- `geo/GSE135251_series_matrix.txt.gz` — Series matrix representation of the same sample metadata (73 rows), often convenient for tabular parsing.
