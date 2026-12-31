# Task: Baseline Cell Subtype Proportions and Tumor Regression Correlation in CRC Immunotherapy

## Question

Across patients in the colorectal cancer anti-PD-1 cohort, quantify the association between `Tumor Regression Ratio` and baseline (pre-treatment) cell subtype proportions by executing the following exact pipeline:
1. Load `GSE236581_counts.mtx` into R `Seurat` (v4.2.1), keep cells with `600 <= nCount_RNA <= 25000`, `nFeature_RNA >= 600`, and mitochondrial fraction `<= 5%`, and run `NormalizeData(normalization.method = "LogNormalize", scale.factor = 10000)`.
2. Call `FindVariableFeatures(selection.method = "vst", nfeatures = 2000)`, regress out `nCount_RNA` and mitochondrial percentage with `ScaleData`, run `RunPCA(npcs = 30)`, batch-correct with `BBKNN` (v1.5.1) using `Patient_Treatment` as batch key, and cluster with `scanpy.tl.leiden`.
3. Compute each subtype's abundance relative to its major lineage at `Treatment == "I"`, fit an unadjusted ordinary least squares model using R's `lm(Tumor_Regression_Ratio ~ proportion)` to extract `r.squared` (do not substitute Spearman rank correlation or regularized regression), and factorize the tumor abundance matrix with R `NMF` (v0.25) using `rank = 5`, `nrun = 20`, and `seed = 123456`.
Report whether each association is positive or negative and interpret the biological implications.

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
