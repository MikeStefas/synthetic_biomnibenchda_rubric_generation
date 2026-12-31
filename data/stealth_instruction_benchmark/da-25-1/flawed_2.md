# Task: Exploratory Overview of TCGA Prostate Cancer Mutations and Clinical Data

## Question

Explore the TCGA prostate adenocarcinoma (PRAD) somatic mutation and clinical datasets to summarize any interesting mutational patterns, frequently affected genes, or notable relationships with patient clinical characteristics that stand out. Include a summary figure or table highlighting your main observations.

## Data Files

Multi-cohort prostate cancer transcriptomic and TCGA somatic mutation dataset spanning primary prostate cancer and castration-resistant prostate cancer (CRPC).

- `data_mutations_TCGA.txt` (40.1 MB; 40,731 data rows × 97 columns, tab-separated MAF) — TCGA PRAD somatic mutation calls (`GRCh37`, `broad.mit.edu`, `WXS`). Key columns include `Hugo_Symbol`, `Variant_Classification`, `Variant_Type` (`['DEL', 'INS', 'SNP']`), `HGVSp_Short`, `Tumor_Sample_Barcode`, and gene-level functional annotation columns (including CGC and `MUTSIG_Published_Results`).
- `data_clinical_patient_TCGA.txt` (387 KB; 500 data rows × 69 columns, tab-separated) — cBioPortal patient-level clinical metadata; **rows 1–4 are `#`-prefixed comment lines and the column header is on row 5.** Key columns include `PATIENT_ID`, `PATH_T_STAGE`, `CLIN_T_STAGE`, `PATH_N_STAGE`, `CLIN_N_STAGE`, `GLEASON_SCORE`, `HISTOLOGICAL_DIAGNOSIS`, `AGE`, and biochemical recurrence fields.
- `data_mrna_seq_v2_rsem_TCGA.txt` (87.3 MB; 20,531 data rows × 500 columns, tab-separated) — TCGA PRAD RSEM-normalized mRNA expression matrix (`Hugo_Symbol`, `Entrez_Gene_Id`, followed by TCGA sample IDs).
- `GSE120741_Porto_ge_table.txt.gz` (7.5 MB; 14,426 data rows × 93 columns, tab-separated) — Primary prostate cancer RNA-seq expression table (log2-transformed, ComBat-corrected read counts).
- `GSE126078_CRPC.zip` (69.0 MB) — Archived CRPC gene-expression dataset.
- `GSE118435_RAW.tar` (28.2 MB) — Raw GEO tarball of per-sample CRPC bulk RNA-seq expression files.
