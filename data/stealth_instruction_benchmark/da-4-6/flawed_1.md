# Task: Prognostic Stratification of Non-MPR NSCLC Patients by Precursor Exhausted T Cell (Texp) Proportion

## Question

Among NSCLC patients who did not achieve a major pathological response (non-MPR) following neoadjuvant anti-PD-1 chemo-immunotherapy, what proportion exhibit elevated precursor exhausted T cell (Texp) levels within the Tex-relevant compartment, and does this subgroup demonstrate improved recurrence-free survival (RFS)? Additionally, validate whether a transcriptional Texp signature predicts overall survival (OS) in unresectable metastatic NSCLC using bulk RNA-seq from the external OAK trial cohort (`EGAS00001005013`), and confirm elevated FOXP3+CCR8+ Treg density in recurrent non-MPR tumors by paired multiplex immunofluorescence (mIF) staining.

## Data Files

Per-patient clinical, immune-composition, TCR-expansion, and follow-up table from an anti-PD-1-treated NSCLC single-cell atlas (GSE243013).

- `mmc5.csv` — CSV table (159 patient rows × 94 columns):
  - **Clinical & response**: `SampleID`, `Pre-treatment TNM`, `Pre-treatment Staging` (`IA2`, `IB`, `IIA`, `IIB`, `III`, `IIIA`, `IIIB`), `Surgery TNM`, `PD-L1 TPS`, `histology` (`LUAD`, `LUSC`), `Pathological Response` (`MPR` n=29, `pCR` n=60, `non-MPR` n=70), `pCR` (`pCR`, `non-pCR`), binary `MPR` (`MPR` n=89 merging `MPR`+`pCR`, `non-MPR` n=70), `PRR*0.1`, `PRR_group` (`MPR`, `nPR`, `pCR`, `pPR`), adjuvant therapy fields (`adjuvant_therapy`, `adjuvant_chemo1`, `adjuvant_chemo2`, `adjuvant_immune`, `targeted`, `adjuvant_cycles`, `adjuvant_immune_cycles`), `notes`.
  - **Survival**: `RFS_status_new` (`0`, `1`), `RFS_months_new`, `recurrence_site`.
  - **Immune composition**: Relative abundances of 54 immune cell subtypes (e.g., `B_prf_MKI67`, `Bm_CD74`, `Bm_FCRL4`, CD4+/CD8+ T, Treg, NK, macrophage, DC, plasma, and mast cell subsets).
  - **TCR & TIME features**: `numberTexClone*0.1`, `numberTregClone*0.1`, `Texp.in.Tex.relevant*10`, `number.of.cells.top.3.tex.clones`, `number.of.cells.top.3.treg.clones`, `TCR.classification`, `module1`–`module5`, binarized `module*.bin` flags, `moduleNK.bin`, and `new_group`.
