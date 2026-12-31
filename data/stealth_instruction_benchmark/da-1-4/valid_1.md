# Task: Baseline Cell Subtype Proportions and Tumor Regression Correlation in CRC Immunotherapy

## Question

Across patients in the colorectal cancer anti-PD-1 cohort, evaluate the association between the clinical tumor regression ratio and the baseline (pre-treatment) proportion of cell subtypes. Determine the direction of the correlation (positive or negative) for associated subtypes and interpret what these relationships imply about baseline immune or microenvironmental states prior to PD-1 blockade.

## Data Files

Single-cell RNA-seq dataset from a longitudinal colorectal cancer anti-PD-1 cohort (GEO: GSE236581) profiling pre- and on-treatment tumor, adjacent normal, and peripheral blood specimens.

- `GSE236581_counts.mtx` — Sparse raw UMI count matrix in Matrix Market format (genes × cells).
- `GSE236581_barcodes.tsv` — Headerless single-column file of 975,275 cell barcodes ordered to match matrix columns (`{SampleID}_{CellBarcode}`).
- `GSE236581_features.tsv` — Headerless 3-column gene annotation table (36,026 rows: gene ID, gene symbol, feature type) ordered to match matrix rows.
- `GSE236581_CRC-ICB_metadata.txt` — Space-separated cell-level metadata table (975,275 cells) with fields `orig.ident`, `nCount_RNA`, `nFeature_RNA`, `Ident`, `Patient`, `Treatment` (`I` = pre-treatment; `II`–`IV` = on-treatment), `Tissue` (`Tumor`, `Normal`, `Blood`, `LN`, `TN`), `MajorCellType` (`B`, `Epi`, `ILC`, `Mye`, `Stromal`, `T`), and `SubCellType`. Note that the file includes row-name tokens that can shift column headers by one position if parsed without accounting for them.
- `clinical.xlsx` — Excel workbook with three sheets (column headers are on row 2):
  - `scRNA-seq patient meta`: patient-level clinical attributes including `Patient ID`, `Tumor Regression Ratio`, `Response` (`CR`/`PR`/`SD`), `TRG status`, `MSI/MSS`, `dMMR/pMMR`, `TMB (Muts/Mb)`, and `Treatment Regimen`.
  - `scRNA-seq sample meta`: sample-level collection metadata (`Sample ID`, `Patient ID`, `Biopsy Site`, `Sampling Stage`, `Treatment Stage`, `Treatment point`, `Sampling approach`).
  - `Validation patient meta`: metadata for an external validation cohort (`Patient ID`, `Age`, `Gender`, `Response`, `Sample Type`, `Related Figure`).
