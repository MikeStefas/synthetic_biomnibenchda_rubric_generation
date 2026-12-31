# Task: Global Chromatin Accessibility Shifts Under CBFβ-SMMHC Inhibition

## Question

Does pharmacologic inhibition of CBFβ-SMMHC with AI-10-49 induce global changes in chromatin accessibility in ME-1 inv(16) AML cells compared with DMSO vehicle control, and does CRISPR/Cas9 deletion of the distal E3 enhancer similarly reduce open chromatin at the MYC promoter and neighboring enhancers by ATAC-qPCR alongside depletion of active marks (H3K27ac/H3K4me1) and gain of repressive H3K27me3 in both ME-1 cells and primary human inv(16) AML CD34+ blasts?

## Data Files

Multi-omics cohort profiling human inv(16) AML cells (ME-1) treated with AI-10-49 or vehicle control (DMSO) across RNA-seq, ChIP-seq (H3K27ac and RUNX1), and ATAC-seq (GSE101788/GSE101789/GSE101790).

**Sample-to-condition mapping** across the cohort:
- **RNA-seq**: `GSM2715529`–`GSM2715531` (DMSO, replicates 1–3); `GSM2715532`–`GSM2715534` (AI-10-49, replicates 1–3).
- **ChIP-seq H3K27ac**: `GSM2715535` (DMSO), `GSM2715536` (AI-10-49); **Input DNA**: `GSM2715539` (DMSO), `GSM2715540` (AI-10-49).
- **ChIP-seq RUNX1**: `GSM2715537` (DMSO), `GSM2715538` (AI-10-49).
- **ATAC-seq**: `GSM2715541`–`GSM2715542` (DMSO, replicates 1–2); `GSM2715543`–`GSM2715544` (AI-10-49, replicates 1–2).

On-disk files for this analysis:
- `data/sample_sheet_all.tsv` (3.79 KB, 16 rows × 16 columns) — Cohort master sample sheet. Columns: `gse`, `run_accession`, `experiment_accession`, `biosample_accession`, `geo_sample_accession`, `geo_sample_title`, `assay` (`RNA-Seq`, `ChIP-Seq`, `ATAC-seq`), `library_layout` (`PAIRED`, `SINGLE`), `condition` (`DMSO`, `AI-10-49`), `treated_with` (`DMSO`, `AI-10-49`), `chip_antibody`, `cell_type`, `fastq_r1`, `fastq_r2`, `fastq_r1_exists`, `fastq_r2_exists`.
- `processed_data/atacseq/peaks/GSM27155{41,42,43,44}_atac_peaks.narrowPeak` — MACS2 narrowPeak calls for the four ATAC-seq replicates (4.04–5.54 MB each), accompanied by corresponding `_atac_peaks.xls` (MACS2 verbose output) and `_atac_summits.bed` (summit coordinates).
- `processed_data/atacseq/peaks/atacseq_peak_calls.tsv` (1.08 KB, 4 rows × 8 columns) — ATAC-seq peak-calling manifest. Columns: `sample_id` (`GSM2715541`–`GSM2715544`), `run_accession` (`SRR5861512`–`SRR5861515`), `condition` (`DMSO`, `AI-10-49`), `filtered_bam_noMT`, `nucfree_bam`, `bigwig`, `peak_prefix`, `narrowpeak`.
