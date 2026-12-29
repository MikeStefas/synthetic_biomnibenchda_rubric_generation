<!-- TASK_ID: da-25-1 -->

# Background
In real world setting, we would like to leverage as many datasets as possible to address biology questions. Combining datasets from different sources are always very challenging. We picked 4 mRNA datasets of different disease state (TCGA primary prostate cancer, GSE120741 primary prostate cancer, GSE126078 castration-resistant prostate cancer, GSE118435 castration-resistant prostate cancer) and 1 DNA-seq dataset from TCGA which are from the same samples in TCGA mRNA dataset.

# Question
For TCGA dataset, if we want to focus on only Pathogenic/Oncogenic alterations, what are the top mutated genes? Is there any way to visualize the results? Are any gene alterations associated with T stage? Use pathological T stage as the primary endpoint and clinical T stage as a secondary analysis.

For this task, use functional non-silent mutations in the union of CGC-annotated and MUTSIG_Published_Results genes in the supplied mutation file as a proxy for pathogenic/oncogenic alterations.

## Data Files

Prostate-cancer transcriptome + mutation cohort from the "Dynamic prostate cancer transcriptome analysis delineates the trajectory to disease" paper (Nature Communications). Four independent mRNA datasets spanning primary prostate cancer and castration-resistant prostate cancer (CRPC) plus matched TCGA mutation calls.

- `GSE118435_RAW.tar` — GEO raw tarball for GSE118435 (castration-resistant prostate cancer bulk RNA-seq). Contains per-sample count/expression files.
- `GSE120741_Porto_ge_table.txt.gz` — GSE120741 primary prostate cancer gene-expression table (tab-separated, genes × samples).
- `GSE126078_CRPC.zip` — Zipped archive of GSE126078 CRPC gene-expression data.
- `data_clinical_patient_TCGA.txt` — TCGA prostate cancer (PRAD) patient-level clinical file in cBioPortal format. **Rows 1-4 are comment-prefixed header lines; actual column header is on row 5.** Columns include `PATIENT_ID`, demographics, clinical T/N/M stage, Gleason score, and outcome fields.
- `data_mrna_seq_v2_rsem_TCGA.txt` — TCGA PRAD mRNA expression (RSEM-normalized). Tab-separated gene × sample matrix. First two columns: `Hugo_Symbol`, `Entrez_Gene_Id`; remaining columns are TCGA sample IDs.
- `data_mutations_TCGA.txt` — TCGA PRAD somatic mutations in MAF format (tab-separated). Key columns: `Hugo_Symbol`, `Variant_Classification`, `Variant_Type`, `HGVSp_Short`, `Tumor_Sample_Barcode`. Functional annotations include CGC and MUTSIG gene-level annotations.

## Required Outputs

You must produce the following files:

1. **`/app/trace.md`** — A Markdown file documenting your analysis process. Include:
   - Your overall approach and reasoning
   - Key steps taken (data loading, exploration, analysis)
   - Important findings or intermediate results
   - Any assumptions made

2. **`/app/answer.txt`** — A plain text file containing your final answer to the research question. Be specific and quantitative where possible.

## Environment

- **Python 3** and **R** are pre-installed.
- You have internet access and can install additional packages as needed (e.g., `pip install pandas`, `install.packages("ggplot2")`).
- Working directory is `/app`.
- **Do not search for or read the specific source paper, figures, or supplementary materials** that the dataset comes from. Solve the task directly from the provided data and domain knowledge.
