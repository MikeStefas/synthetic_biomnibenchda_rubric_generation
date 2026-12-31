# Task: Differential Gene Expression in the ALS Cervical Spinal Cord

## Question

Which genes are differentially expressed between ALS patients and non-neurological controls in postmortem cervical spinal cord tissue, and how consistent are their fold changes with the lumbar and thoracic spinal cord segments?

In addition, determine whether the length of the `C9orf72` hexanucleotide repeat expansion drives differential expression between `C9orf72`-ALS (>30 repeats) and sporadic ALS patients across the three spinal cord levels, and orthogonally validate the top upregulated candidates at the protein level using matched ALS versus control CSF proteomics abundances.

## Data Files

- `Cervical_Spinal_Cord_gene_counts.tsv.gz` — Raw integer gene × sample read counts for the cervical spinal cord (58,884 genes × 176 columns). First two columns: `ensembl_id`, `gene_name`; remaining 174 columns are sample IDs (e.g., `sample_124`).
- `Cervical_Spinal_Cord_gene_tpm.tsv.gz` — TPM-normalized gene expression matrix with the same dimensions and column layout as the counts file.
- `Cervical_Spinal_Cord_metadata.tsv.gz` — Sample-level clinical and technical metadata (174 rows × 43 columns). Key columns include: `rna_id` (matches count/TPM column headers), `dna_id`, `site_id` (`site_1`–`site_8`), `tissue` (`Cervical_Spinal_Cord`), `age_rounded` (`20`–`90`), `sex` (`Female`, `Male`), `subject_group` (`ALS Spectrum MND`, n=138; `Non-Neurological Control`, n=36), `disease` (`ALS`, n=138; `Control`, n=36), `site_of_motor_onset`, `disease_duration`, `mutations` (`ANG`, `C9orf72`, `FUS`, `None`, `OPTN`, `SOD1`), `library_prep` (`Automated KAPA Total`, `Manual KAPA Total`), `seq_platform` (`HiSeq 2500`, `NovaSeq V1`), `rin`, `c9orf72_repeat_size` (all `NA`), genotype PCs (`gPC1`–`gPC5`), and RNA-seq QC metrics (`pct_ribosomal_bases`, `pct_coding_bases`, `pct_utr_bases`, etc.; note `pct_correct_strand_reads` is `0` for all samples).
- `gencode.v30.gene_meta.tsv.gz` — GENCODE v30 gene annotation lookup (58,870 rows × 2 columns: `genename`, `geneid`).
