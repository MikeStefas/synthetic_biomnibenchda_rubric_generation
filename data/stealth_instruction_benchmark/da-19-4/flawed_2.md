# Task: Enhancer H3K27ac Depletion Following CBFβ-SMMHC Inhibition

## Question

Which genomic regions show the global decrease in H3K27ac enrichment upon AI-10-49 treatment in ME-1 inv(16) AML cells, and specifically quantify the mild H3K27ac reduction alongside strong RUNX1 gain at the three downstream MYC enhancers identified in Figure 5A (ME1 at +0.18 Mb, ME2 at +0.5 Mb, and BDME element E3 at +1.7 Mb downstream of the MYC TSS, while confirming the absence of RUNX1 induction at the MYC promoter and the +1.4 Mb T-cell-associated N-ME enhancer)?

## Data Files

Multi-omics cohort profiling human inv(16) AML cells (ME-1) treated with AI-10-49 or vehicle control (DMSO) across RNA-seq, ChIP-seq (H3K27ac and RUNX1), and ATAC-seq (GSE101788/GSE101789/GSE101790).

**Sample-to-condition mapping** across the cohort:
- **RNA-seq**: `GSM2715529`–`GSM2715531` (DMSO, replicates 1–3); `GSM2715532`–`GSM2715534` (AI-10-49, replicates 1–3).
- **ChIP-seq H3K27ac**: `GSM2715535` (DMSO), `GSM2715536` (AI-10-49); **Input DNA**: `GSM2715539` (DMSO), `GSM2715540` (AI-10-49).
- **ChIP-seq RUNX1**: `GSM2715537` (DMSO), `GSM2715538` (AI-10-49).
- **ATAC-seq**: `GSM2715541`–`GSM2715542` (DMSO, replicates 1–2); `GSM2715543`–`GSM2715544` (AI-10-49, replicates 1–2).

On-disk files for this analysis:
- `data/genes.gtf` (1.18 GB) — Gene annotation GTF (hg19/GRCh37 reference) for peak-to-gene and genomic feature annotation.
- `processed_data/chipseq/bam/GSM2715535.q20.rmdup.bam` (+ `.bai`, 1.15 GB) — Duplicate-removed, MAPQ≥20 aligned H3K27ac ChIP-seq reads for DMSO-treated ME-1 cells.
- `processed_data/chipseq/bam/GSM2715536.q20.rmdup.bam` (+ `.bai`, 1.28 GB) — Duplicate-removed, MAPQ≥20 aligned H3K27ac ChIP-seq reads for AI-10-49-treated ME-1 cells.
- `processed_data/chipseq/peaks/GSM2715535_vs_input_peaks.narrowPeak` (5.10 MB) — MACS2 narrowPeak calls for H3K27ac (DMSO vs input).
- `processed_data/chipseq/peaks/GSM2715536_vs_input_peaks.narrowPeak` (4.95 MB) — MACS2 narrowPeak calls for H3K27ac (AI-10-49 vs input).
- `processed_data/chipseq/peaks/GSM2715537_vs_input_peaks.narrowPeak` (114.2 KB) — MACS2 narrowPeak calls for RUNX1 (DMSO vs input).
- `processed_data/chipseq/peaks/GSM2715538_vs_input_peaks.narrowPeak` (796.3 KB) — MACS2 narrowPeak calls for RUNX1 (AI-10-49 vs input).
- `processed_data/chipseq/peaks/chipseq_peak_calls.tsv` (1.23 KB, 4 rows × 10 columns) — ChIP-seq peak-calling manifest. Columns: `sample_id` (`GSM2715535`–`GSM2715538`), `run_accession` (`SRR5861500`–`SRR5861503`), `condition` (`DMSO`, `AI-10-49`), `chip_antibody` (`Anti-Histone H3 (acetyl K27) antibody`, `Anti-RUNX1/AML1 antibody`), `ip_bam`, `control_bam`, `peak_prefix`, `narrowpeak`, `fe_bdg`, `fe_bigwig`.
