# Task: Co-Expression Network Analysis of the ALS Spinal Cord

## Question

Does weighted gene co-expression network analysis (WGCNA) of ALS spinal cord transcriptomes identify coordinated gene modules that capture cell-type composition, biological pathways, and clinical heterogeneity?

Construct a co-expression network across ALS samples spanning cervical, lumbar, and thoracic spinal cord levels after accounting for region and technical covariates. Characterize the resulting modules using the supplied CNS single-nucleus reference markers and pathway/gene-ontology annotations. To assess genetic dose effects on the network, correlate every module eigengene continuously against the `c9orf72_repeat_size` column and formally compare module expression between expanded repeat carriers (`c9orf72_repeat_size > 30`) and non-expanded ALS cases (`c9orf72_repeat_size <= 30`), alongside associations with disease duration, site of motor onset, and sex.

## Data Files

- `Cervical_Spinal_Cord_gene_counts.tsv.gz` — Raw integer gene × sample read counts for cervical spinal cord (58,884 genes × 176 cols: `ensembl_id`, `gene_name`, plus 174 sample IDs).
- `Cervical_Spinal_Cord_gene_tpm.tsv.gz` — TPM-normalized expression matrix matching the counts layout (58,884 × 176).
- `Cervical_Spinal_Cord_metadata.tsv.gz` — Cervical metadata (174 rows × 43 cols). Key columns: `rna_id`, `dna_id`, `site_id` (`site_1`–`site_8`), `tissue`, `age_rounded`, `sex` (`Female`, `Male`), `subject_group` (`ALS Spectrum MND`, `Non-Neurological Control`), `disease` (`ALS`, `Control`), `site_of_motor_onset`, `disease_duration`, `mutations` (`ANG`, `C9orf72`, `FUS`, `None`, `OPTN`, `SOD1`), `library_prep`, `seq_platform`, `rin`, `c9orf72_repeat_size` (all `NA`), `gPC1`–`gPC5`, and RNA-seq QC metrics.
- `Lumbar_Spinal_Cord_gene_counts.tsv.gz` — Raw integer read counts for lumbar spinal cord (58,884 × 156: `ensembl_id`, `gene_name`, plus 154 samples).
- `Lumbar_Spinal_Cord_gene_tpm.tsv.gz` — TPM-normalized expression matrix for lumbar spinal cord (58,884 × 156).
- `Lumbar_Spinal_Cord_metadata.tsv.gz` — Lumbar metadata (154 rows × 43 cols), same schema as cervical; `disease` includes `ALS`, `Control`, `ALS-AD`, and `ALS-FTD`.
- `Thoracic_Spinal_Cord_gene_counts.tsv.gz` — Raw integer read counts for thoracic spinal cord (58,884 × 54: `ensembl_id`, `gene_name`, plus 52 samples).
- `Thoracic_Spinal_Cord_gene_tpm.tsv.gz` — TPM-normalized expression matrix for thoracic spinal cord (58,884 × 54).
- `Thoracic_Spinal_Cord_metadata.tsv.gz` — Thoracic metadata (52 rows × 43 cols), same schema as cervical; `mutations` contains `C9orf72`, `None`, and `SOD1`, and `disease_duration` ranges from `1` to `9` (with `NA` entries).
- `gencode.v30.gene_meta.tsv.gz` — GENCODE v30 gene-symbol to Ensembl-ID lookup (58,870 × 2: `genename`, `geneid`).
- `gencode.v30.annotation.gtf.gz` — Full GENCODE v30 GTF annotation (2,774,299 headerless rows × 9 cols, 5 `#` comment lines).
- `Mathys_single_nucleus.RData` — R data object containing Mathys et al. 2019 single-nucleus RNA-seq CNS cell-type marker references.
