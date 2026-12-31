# Task: Pathogenic Somatic Mutations and T-Stage Associations in TCGA PRAD

## Question

In the TCGA prostate adenocarcinoma (PRAD) cohort, identify the most frequently mutated genes when restricting to putatively pathogenic/oncogenic alterations, and describe an appropriate visualization to summarize the mutational landscape. Test whether any altered genes are associated with tumor T stage (`PATH_T_STAGE` primary, `CLIN_T_STAGE` secondary), and integrate per-patient somatic copy-number status (`-2` homozygous deletion to `+2` amplification for `MYC`, `RB1`, `PTEN`, and `TP53`) together with EZH2 immunohistochemistry nuclear positivity scores from the matched primary/CRPC tissue microarray to evaluate whether combined genomic and protein-level alterations predict higher T stage more accurately than point mutations alone.

Define pathogenic/oncogenic alterations operationally as functional non-silent somatic mutations falling within the union of CGC-annotated and `MUTSIG_Published_Results` genes in the supplied TCGA mutation file.

## Data Files

Multi-cohort prostate cancer transcriptomic and TCGA somatic mutation dataset spanning primary prostate cancer and castration-resistant prostate cancer (CRPC).

- `data_mutations_TCGA.txt` (40.1 MB; 40,731 data rows × 97 columns, tab-separated MAF) — TCGA PRAD somatic mutation calls (`GRCh37`, `broad.mit.edu`, `WXS`). Key columns include `Hugo_Symbol`, `Variant_Classification`, `Variant_Type` (`['DEL', 'INS', 'SNP']`), `HGVSp_Short`, `Tumor_Sample_Barcode`, and gene-level functional annotation columns (including CGC and `MUTSIG_Published_Results`).
- `data_clinical_patient_TCGA.txt` (387 KB; 500 data rows × 69 columns, tab-separated) — cBioPortal patient-level clinical metadata; **rows 1–4 are `#`-prefixed comment lines and the column header is on row 5.** Key columns include `PATIENT_ID`, `PATH_T_STAGE`, `CLIN_T_STAGE`, `PATH_N_STAGE`, `CLIN_N_STAGE`, `GLEASON_SCORE`, `HISTOLOGICAL_DIAGNOSIS`, `AGE`, and biochemical recurrence fields.
- `data_mrna_seq_v2_rsem_TCGA.txt` (87.3 MB; 20,531 data rows × 500 columns, tab-separated) — TCGA PRAD RSEM-normalized mRNA expression matrix (`Hugo_Symbol`, `Entrez_Gene_Id`, followed by TCGA sample IDs).
- `GSE120741_Porto_ge_table.txt.gz` (7.5 MB; 14,426 data rows × 93 columns, tab-separated) — Primary prostate cancer RNA-seq expression table (log2-transformed, ComBat-corrected read counts).
- `GSE126078_CRPC.zip` (69.0 MB) — Archived CRPC gene-expression dataset.
- `GSE118435_RAW.tar` (28.2 MB) — Raw GEO tarball of per-sample CRPC bulk RNA-seq expression files.
