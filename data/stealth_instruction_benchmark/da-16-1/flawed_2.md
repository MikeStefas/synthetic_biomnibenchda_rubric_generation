# Task: Unsupervised Transcriptomic Subtyping of NAFLD

## Question

To support patient stratification for clinical-trial enrichment in non-alcoholic fatty liver disease (NAFLD), can unsupervised analysis of hepatic RNA-seq profiles distinguish molecular subtypes that align with histological disease severity?

Apply appropriate expression normalization and dimensionality reduction / unsupervised clustering (hierarchical clustering and/or PCA) to the NAFLD disease samples from GSE135251, excluding healthy controls unless clearly justified. Evaluate whether the discovered clusters differ across available clinical and histological severity attributes (such as fibrosis stage, NAS score, NASH status, or early/moderate disease grouping), and report cluster distributions alongside suitable statistical tests and biological interpretation.

## Data Files

- `GSE135251/` — Directory of 216 per-sample expression files (`GSM*.counts.txt.gz`). Each file is a headered, comma-delimited, three-column CSV table with columns `gene_symbol`, `ensembl_id`, and `TPM` containing pre-normalized transcript-per-million values (ready for direct `log2(TPM + 1)` transformation without count normalization or summary-row filtering).
- `geo/GSE135251_family.soft.gz` — GEO SOFT family metadata file (9,336 lines) containing per-sample titles and `characteristics_ch1` fields (e.g., disease status, fibrosis stage, NAS score, group/stage annotations).
- `geo/GSE135251_series_matrix.txt.gz` — Series matrix representation of the same sample metadata (73 rows), often convenient for tabular parsing.
