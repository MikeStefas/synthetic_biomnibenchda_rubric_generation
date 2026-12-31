# Task: Identifying Public Expanded Tex-Relevant TCR Clonotypes in NSCLC

## Question

Execute the following exact pipeline to nominate shared Tex-relevant TCR clonotypes: (1) load `GSE243013_T_with_TCR_annotation.csv.gz` into `scirpy==0.16.0` via `ir.pp.merge_with_ir()`, (2) call `ir.tl.define_clonotypes(receptor_arms="all", dual_ir="primary_only", same_v_gene=True)` using a strict Levenshtein distance threshold of `cutoff=2`, (3) run `STARTRAC::calTissueDist()` in R with `set.seed(42)` on the resulting clonotype clusters, (4) filter exclusively to clonotypes with `clonotype_number >= 7` and `len(TRB_cdr3) == 15` amino acids present in at least 3 patients, and (5) export a semicolon-delimited 4-column summary (`clonotype_id;TRA_cdr3;TRB_cdr3;n_patients`) using `pandas.DataFrame.to_csv(..., sep=";")`.

## Data Files

T-cell subset TCR annotations and patient-level clinical metadata from an anti-PD-1-treated NSCLC single-cell atlas (GSE243013).

- `GSE243013_T_with_TCR_annotation.csv.gz` — Gzip-compressed CSV (434,458 rows × 15 columns):
  - **Cell & subset IDs**: `sampleID`, `cellID`, `sub_cell_type`, `T_new_name` (`CD8Texp`, `expanded_CCR8_Treg`, `expanded_terminal_Tex`, `other`).
  - **Paired TCR chains**: `TRA_v_gene`, `TRA_j_gene`, `TRA_c_gene` (`TRAC`, `TRBC1`, `TRBC2`), `TRA_cdr3`, `TRB_v_gene`, `TRB_j_gene`, `TRB_c_gene` (`TRBC1`, `TRBC2`), `TRB_cdr3`.
  - **Clonotype features**: `clonotype`, `expansion` (`expanded`, `non-expanded`), `clonotype_number`.
  - **Parsing note**: `TRA_c_gene` contains rare `TRBC1`/`TRBC2` entries alongside `TRAC`.
- `mmc1.csv` — CSV table (364 patient rows × 20 columns): `Tumor_Sample_Barcode`, `Gender` (`F`, `M`, `NA`), `Age`, `issmoke` (`N`, `Y`, `NA`), `pathology` (`LUAD`, `LUSC`), `response` (`MPR`, `pCR`, `pPR`, `nPR`, `NA`), `Platinum`, `Pathological Response Rate`, `Cycles`, `Pre-treatment TNM`, `center` (`Guangdong`, `Other`, `Peking`, `Shanghai`), `PD1`, `Chemotherapy`, `PD-L1TPS`, `response_rate`, `Pathological Response` (`MPR`, `non-MPR`, `pCR`, `NA`), `Pre-treatment Staging` (`IA`–`IIIB`, `NA`), `grouped_staging` (`IA-IIB`, `IIIA-IIIB`, `not available`), `Driver Mutations`, and `Mutation Details`.
