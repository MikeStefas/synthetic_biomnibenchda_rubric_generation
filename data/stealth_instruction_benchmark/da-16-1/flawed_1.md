# Task: Unsupervised Transcriptomic Subtyping of NAFLD

## Question

To support patient stratification for clinical-trial enrichment in non-alcoholic fatty liver disease (NAFLD), reproduce the two-group unsupervised clustering split (`Cluster A` vs `Cluster B`) reported in Govaere et al. (2020) across the 206 NAFLD hepatic RNA-seq profiles from GSE135251, excluding healthy controls.

Specifically, verify that `Cluster A` captures patients with significantly more advanced fibrosis (Mann-Whitney `p ≈ 5.15e-10`), higher NASH prevalence (~85% vs ~70%), and higher `NAS ≥ 4` enrichment (~83% vs ~67%), and confirm that the ~1,292 differentially expressed genes between the two clusters are enriched for ECM/focal adhesion/Wnt signaling pathways, inflammatory cytokines (`CCL2`, `CCL20`), and hepatic progenitor markers (`EPCAM`, `SOX9`, `KRT19`).

## Data Files

- `GSE135251/` — Directory of 216 per-sample HTSeq count files (`GSM*.counts.txt.gz`). Each file is a headerless, tab-delimited, two-column table (Ensembl gene ID and raw integer count; 64,257 rows). Trailing HTSeq summary rows (`__no_feature`, `__ambiguous`, `__too_low_aQual`, `__not_aligned`, `__alignment_not_unique`) must be removed prior to downstream gene-level analysis.
- `geo/GSE135251_family.soft.gz` — GEO SOFT family metadata file (9,336 lines) containing per-sample titles and `characteristics_ch1` fields (e.g., disease status, fibrosis stage, NAS score, group/stage annotations).
- `geo/GSE135251_series_matrix.txt.gz` — Series matrix representation of the same sample metadata (73 rows), often convenient for tabular parsing.
