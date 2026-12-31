# Task: Patient-Specific Dependency Biomarkers in Breast Cancer

## Question

Using CCLE cancer cell-line gene expression profiles together with cell-line and patient-level predicted DepMap dependency scores, identify and characterize which gene-dependency biomarkers show statistically significant signals in BRCA when modeling TCGA patient-level DepMap scores. Focus specifically on selective dependencies and associated biomarkers that emerge in the TCGA breast cancer patient cohort yet are absent or markedly attenuated in cultured BRCA cell-line models—in particular confirming that `PTPN11` (SHP2) displays far stronger selective essentiality in a subset of BRCA patient tumors (where `TP53` mutations and `HER2`/`ERBB2` amplifications are enriched while `FAT3` deletions and `GATA3` mutations are depleted) than in 2D BRCA cell lines.

## Data Files

All files are located in the working directory and represent a focused subset (`sub_`) of the translational cancer dependency map dataset covering breast, lung, and blood lineages:

- `sub_CCLE_TCGA_ID_meta.csv` — Comma-separated sample metadata and ID mapping table (3,818 rows × 8 columns: unnamed index column, `sampleID`, `sampleID_CCLE_Name`, `lineage` [`blood`, `breast`, `lung`], `type` [`CL`, `tumor`], `disease` [`Breast Cancer`, `Leukemia`, `Lung Cancer`], `age`, `sex` [`Female`, `Male`, `Unknown`]).
- `sub_CCLE_depmapscore.txt` — Tab-separated CCLE cell-line DepMap gene essentiality matrix (195 rows × 18,120 columns; `DepMap_ID` plus gene columns formatted as `SYMBOL..ENTREZ.`). More negative values indicate stronger gene dependency.
- `sub_CCLE_exp.Rdata` — R data object containing CCLE cancer cell-line gene expression profiles (genes × cell lines).
- `sub_TCGA_depmapscore.txt` — Tab-separated predicted patient-level DepMap essentiality scores for TCGA tumors (1,966 gene rows × 2,372 sample-barcode columns). More negative values indicate stronger predicted dependency.
- `sub_TCGA_exp.txt` — Tab-separated TCGA patient gene expression matrix (529 rows × 12,237 columns; `Gene` plus sample ID columns).
