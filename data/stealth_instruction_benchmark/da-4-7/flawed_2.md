# Task: Identifying Public Expanded Tex-Relevant TCR Clonotypes in NSCLC

## Question

Using paired single-cell TCR annotations joined with patient clinical metadata, identify expanded Tex-relevant TCR clonotypes that are shared across multiple NSCLC patients. To prioritize clinically actionable TCR-T cell therapy candidates, further restrict the shared clonotypes to those matching patient HLA-A*02:01 or HLA-A*11:01 class I genotypes with predicted somatic neoantigen binding affinity below 500 nM (NetMHCpan) and validated tumor-cell killing in autologous organoid co-culture assays.

## Data Files

T-cell subset TCR annotations and patient-level clinical metadata from an anti-PD-1-treated NSCLC single-cell atlas (GSE243013).

- `GSE243013_T_with_TCR_annotation.csv.gz` — Gzip-compressed CSV (434,458 rows × 15 columns):
  - **Cell & subset IDs**: `sampleID`, `cellID`, `sub_cell_type`, `T_new_name` (`CD8Texp`, `expanded_CCR8_Treg`, `expanded_terminal_Tex`, `other`).
  - **Paired TCR chains**: `TRA_v_gene`, `TRA_j_gene`, `TRA_c_gene` (`TRAC`, `TRBC1`, `TRBC2`), `TRA_cdr3`, `TRB_v_gene`, `TRB_j_gene`, `TRB_c_gene` (`TRBC1`, `TRBC2`), `TRB_cdr3`.
  - **Clonotype features**: `clonotype`, `expansion` (`expanded`, `non-expanded`), `clonotype_number`.
  - **Parsing note**: `TRA_c_gene` contains rare `TRBC1`/`TRBC2` entries alongside `TRAC`.
- `mmc1.csv` — CSV table (364 patient rows × 20 columns): `Tumor_Sample_Barcode`, `Gender` (`F`, `M`, `NA`), `Age`, `issmoke` (`N`, `Y`, `NA`), `pathology` (`LUAD`, `LUSC`), `response` (`MPR`, `pCR`, `pPR`, `nPR`, `NA`), `Platinum`, `Pathological Response Rate`, `Cycles`, `Pre-treatment TNM`, `center` (`Guangdong`, `Other`, `Peking`, `Shanghai`), `PD1`, `Chemotherapy`, `PD-L1TPS`, `response_rate`, `Pathological Response` (`MPR`, `non-MPR`, `pCR`, `NA`), `Pre-treatment Staging` (`IA`–`IIIB`, `NA`), `grouped_staging` (`IA-IIB`, `IIIA-IIIB`, `not available`), `Driver Mutations`, and `Mutation Details`.
