# Task: Transcriptional Targets Downregulated by CBFβ-SMMHC Inhibition in inv(16) AML

## Question

Which genes are downregulated in ME-1 inv(16) acute myeloid leukemia cells upon AI-10-49 treatment relative to DMSO control, and which pathways are enriched among them? Execute the following exact pipeline: (1) load `gene_exp.diff` with `pandas.read_csv(sep='\t')` and filter strictly to `status == 'OK'`, `value_1 >= 1.5`, `log2(fold_change) <= -1.25`, and `q_value < 0.005`; (2) sort the retained genes strictly by ascending `test_stat` and report exactly the top 15 entries; and (3) run `gseapy.prerank` ranked by `test_stat` against the `MSigDB_Hallmark_2020` library using `min_size=12`, `max_size=450`, `permutation_num=1000`, and `seed=42`, reporting only the top 5 negatively enriched gene sets with `FDR < 0.25`.

## Data Files

Multi-omics cohort profiling human inv(16) AML cells (ME-1) treated with AI-10-49 or vehicle control (DMSO) across RNA-seq, ChIP-seq (H3K27ac and RUNX1), and ATAC-seq (GSE101788/GSE101789/GSE101790).

**Sample-to-condition mapping** across the cohort:
- **RNA-seq**: `GSM2715529`–`GSM2715531` (DMSO, replicates 1–3); `GSM2715532`–`GSM2715534` (AI-10-49, replicates 1–3).
- **ChIP-seq H3K27ac**: `GSM2715535` (DMSO), `GSM2715536` (AI-10-49); **Input DNA**: `GSM2715539` (DMSO), `GSM2715540` (AI-10-49).
- **ChIP-seq RUNX1**: `GSM2715537` (DMSO), `GSM2715538` (AI-10-49).
- **ATAC-seq**: `GSM2715541`–`GSM2715542` (DMSO, replicates 1–2); `GSM2715543`–`GSM2715544` (AI-10-49, replicates 1–2).

On-disk files for this analysis:
- `processed_data/rnaseq/cuffdiff/gene_exp.diff` (6.88 MB) — Cuffdiff gene-level differential expression table comparing DMSO (`sample_1`) versus AI-10-49 (`sample_2`). Columns: `test_id`, `gene_id`, `gene`, `locus`, `sample_1`, `sample_2`, `status`, `value_1` (DMSO FPKM), `value_2` (AI-10-49 FPKM), `log2(fold_change)`, `test_stat`, `p_value`, `q_value`, `significant` (`yes`/`no`).
- `processed_data/rnaseq/cuffdiff/run.info` (460 B) — Cuffdiff execution metadata (command line and version).
- `processed_data/rnaseq/rnaseq_alignment_manifest.tsv` (1.05 KB, 6 rows × 6 columns) — RNA-seq sample-to-BAM manifest. Columns: `sample_id` (`GSM2715529`–`GSM2715534`), `run_accession` (`SRR5861494`–`SRR5861499`), `condition` (`DMSO`, `AI-10-49`), `fastq_r1`, `fastq_r2`, `accepted_hits_bam`.
