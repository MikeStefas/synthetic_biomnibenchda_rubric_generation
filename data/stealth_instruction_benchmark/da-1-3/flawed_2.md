# Task: Cross-Tissue Distribution and Tumor-Specific Enrichment of CRC Immune and Stromal Subsets

## Question

Quantify how cell lineages and fine-grained cell subsets are distributed across tumor tissue, adjacent normal mucosa, and peripheral blood in colorectal cancer patients undergoing anti-PD-1 immunotherapy. Identify which cell populations are specifically enriched in the tumor microenvironment relative to adjacent normal tissue and blood, confirming that the tumor-enriched subsets recover the study's NMF4 tumor-enriched program—including `c23_CD8_Tex_LAYN`, `c13_CD4_Treg_TNFRSF9`, `c07_CD4_Th17_CTSH`, `c60_cDC_LAMP3`, `c47_PlasmaB_IGHG1`, and `c70_Endo_COL4A1`—and reproduce the tissue-enrichment patterns reported in Table S3 and Figure S2A of the study.

## Data Files

Single-cell RNA-seq dataset from a longitudinal colorectal cancer anti-PD-1 cohort (GEO: GSE236581) profiling pre- and on-treatment tumor, adjacent normal, and peripheral blood specimens (note: the metadata table also contains smaller numbers of `LN` and `TN` annotations).

- `GSE236581_counts.mtx` — Sparse raw UMI count matrix in Matrix Market format (genes × cells).
- `GSE236581_barcodes.tsv` — Headerless single-column file of 975,275 cell barcodes ordered to match matrix columns (`{SampleID}_{CellBarcode}`).
- `GSE236581_features.tsv` — Headerless 3-column gene annotation table (36,026 rows: gene ID, gene symbol, feature type) ordered to match matrix rows.
- `GSE236581_CRC-ICB_metadata.txt` — Space-separated cell-level metadata table (975,275 cells) with fields `orig.ident`, `nCount_RNA`, `nFeature_RNA`, `Ident`, `Patient`, `Treatment` (`I` = pre-treatment; `II`–`IV` = on-treatment), `Tissue` (`Tumor`, `Normal`, `Blood`, `LN`, `TN`), `MajorCellType` (`B`, `Epi`, `ILC`, `Mye`, `Stromal`, `T`), and `SubCellType`. Note that the file includes row-name tokens that can shift column headers by one position if parsed without accounting for them.
- `clinical.xlsx` — Excel workbook with three sheets (column headers are on row 2):
  - `scRNA-seq patient meta`: patient-level clinical attributes (e.g., `Patient ID`, `Age`, `Gender`, `Cancer Type`, `Tumor Location`, `TNM`, `Tumor stage`, `dMMR/pMMR`, `MSI/MSS`, `POLE Mutation`, `TMB (Muts/Mb)`, `Tumor Regression Ratio`, `Response` [`CR`/`PR`/`SD`], `TRG status`, `Treatment Regimen`).
  - `scRNA-seq sample meta`: sample-level collection metadata (`Sample ID`, `Patient ID`, `Biopsy Site`, `Sampling Stage`, `Treatment Stage`, `Treatment point`, `Sampling approach`).
  - `Validation patient meta`: metadata for an external validation cohort (`Patient ID`, `Age`, `Gender`, `Response`, `Sample Type`, `Related Figure`).
