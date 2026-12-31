# Task: Transcriptomic Correlates of ALS Disease Duration

## Question

Explore the postmortem ALS spinal cord gene expression matrices and accompanying clinical metadata files across the available tissue regions. Summarize any interesting patterns, trends, or associations you notice between gene expression profiles and donor metadata variables, and present your observations clearly with supporting figures or tables.

## Data Files

- `Cervical_Spinal_Cord_gene_counts.tsv.gz` — Raw integer gene × sample read counts for cervical spinal cord (58,884 × 176: `ensembl_id`, `gene_name`, plus 174 sample IDs).
- `Cervical_Spinal_Cord_gene_tpm.tsv.gz` — TPM-normalized expression matrix matching the counts layout (58,884 × 176).
- `Cervical_Spinal_Cord_metadata.tsv.gz` — Cervical metadata (174 rows × 43 cols). Key columns: `rna_id`, `dna_id`, `site_id` (`site_1`–`site_8`), `tissue`, `age_rounded`, `sex` (`Female`, `Male`), `subject_group` (`ALS Spectrum MND`, n=138; `Non-Neurological Control`, n=36), `disease` (`ALS`, `Control`), `site_of_motor_onset`, `disease_duration`, `mutations` (`ANG`, `C9orf72`, `FUS`, `None`, `OPTN`, `SOD1`), `library_prep`, `seq_platform`, `rin`, `c9orf72_repeat_size` (all `NA`), `gPC1`–`gPC5`, and RNA-seq QC metrics.
- `Lumbar_Spinal_Cord_gene_counts.tsv.gz` — Raw integer read counts for lumbar spinal cord (58,884 × 156: `ensembl_id`, `gene_name`, plus 154 sample IDs).
- `Lumbar_Spinal_Cord_gene_tpm.tsv.gz` — TPM-normalized expression matrix for lumbar spinal cord (58,884 × 156).
- `Lumbar_Spinal_Cord_metadata.tsv.gz` — Lumbar metadata (154 rows × 43 cols); `disease` comprises `ALS` (n=119), `Control` (n=33), `ALS-AD` (n=1), and `ALS-FTD` (n=1).
- `Thoracic_Spinal_Cord_gene_counts.tsv.gz` — Raw integer read counts for thoracic spinal cord (58,884 × 54: `ensembl_id`, `gene_name`, plus 52 sample IDs).
- `Thoracic_Spinal_Cord_gene_tpm.tsv.gz` — TPM-normalized expression matrix for thoracic spinal cord (58,884 × 54).
- `Thoracic_Spinal_Cord_metadata.tsv.gz` — Thoracic metadata (52 rows × 43 cols); `disease` comprises `ALS` (n=41) and `Control` (n=11), with `disease_duration` values `1`–`9` (plus `NA`).
- `gencode.v30.gene_meta.tsv.gz` — GENCODE v30 gene-symbol to Ensembl-ID lookup (58,870 × 2: `genename`, `geneid`).
