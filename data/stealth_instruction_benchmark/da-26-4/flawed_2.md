# Task: Predicting Synthetic Lethalities from BRCA Cell-Line Loss-of-Function Events

## Question

Using the breast cancer cell-line multi-omics, damaging-mutation, and CRISPR dependency datasets, apply lasso regression to predict and rank candidate synthetic lethal interactions associated with gene loss-of-function events, verifying whether the model recovers canonical paralog pairs (`STAG1`/`STAG2`, `SMARCA2`/`SMARCA4`, `EP300`/`CREBBP`) as well as the validated `CNOT7`/`CNOT8` and `PAPSS1`/`PAPSS2` interactions (driven by collateral loss of `PAPSS2` with `PTEN`). Evaluate the potential translational relevance of the top-ranked candidates in patient tumors using the provided TCGA patient-level predicted DepMap dependency scores.

## Data Files

All files are located in the working directory and represent a focused subset (`sub_`) of the translational cancer dependency map dataset together with BRCA damaging-mutation calls:

- `BRCA_damaging_mut.csv` — Comma-separated damaging-mutation matrix for breast cancer cell-line models (128 rows × 19,623 columns; unnamed index, `V1`, `SequencingID`, `ModelID` [`ACH-...`], `ModelConditionID`, `IsDefaultEntryForModel` [`No`, `Yes`], `IsDefaultEntryForMC` [`No`, `Yes`], followed by gene-level binary columns formatted as `SYMBOL (ENTREZ)`).
- `sub_CCLE_TCGA_ID_meta.csv` — Comma-separated sample metadata and ID mapping table (3,818 rows × 8 columns: unnamed index column, `sampleID`, `sampleID_CCLE_Name`, `lineage` [`blood`, `breast`, `lung`], `type` [`CL`, `tumor`], `disease` [`Breast Cancer`, `Leukemia`, `Lung Cancer`], `age`, `sex` [`Female`, `Male`, `Unknown`]).
- `sub_CCLE_depmapscore.txt` — Tab-separated CCLE cell-line DepMap gene essentiality matrix (195 rows × 18,120 columns; `DepMap_ID` plus gene columns formatted as `SYMBOL..ENTREZ.`). More negative values indicate stronger gene dependency.
- `sub_CCLE_exp.Rdata` — R data object containing CCLE cancer cell-line gene expression profiles (genes × cell lines).
- `sub_TCGA_depmapscore.txt` — Tab-separated predicted patient-level DepMap essentiality scores for TCGA tumors (1,966 gene rows × 2,372 sample-barcode columns). More negative values indicate stronger predicted dependency.
- `sub_TCGA_exp.txt` — Tab-separated TCGA patient gene expression matrix (529 rows × 12,237 columns; `Gene` plus sample ID columns).
