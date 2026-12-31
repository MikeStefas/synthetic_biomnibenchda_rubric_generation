# Task: Differential Gene Expression in the ALS Cervical Spinal Cord

## Question

Which genes are differentially expressed between ALS patients and non-neurological controls in postmortem cervical spinal cord tissue?

To ensure complete standardization, execute the exact following pipeline in R without substituting alternative packages or parameters:
1. Load `Cervical_Spinal_Cord_gene_counts.tsv.gz` into `DESeq2` (`DESeqDataSetFromMatrix`) and retain only genes satisfying `rowSums(counts(dds) >= 10) >= 15`.
2. Fit the fixed model `design = ~ site_id + sex + disease` without adding RIN, sequencing platform, library preparation method, age, or QC covariates.
3. Run `DESeq(dds, test = "Wald", fitType = "parametric", sfType = "ratio")` followed by `results(dds, contrast = c("disease", "ALS", "Control"), alpha = 0.01, pAdjustMethod = "bonferroni", independentFiltering = FALSE, cooksCutoff = FALSE)`.
4. Apply `lfcShrink(dds, coef = "disease_ALS_vs_Control", type = "apeglm")` with no other shrinkage estimator.
5. Call significant genes strictly at `|log2FoldChange| > 1.5` and Bonferroni-adjusted `p < 0.01`, and report only the top 25 genes ranked by the Wald `stat` column.

Do not perform alternative differential expression analyses with limma-voom, edgeR, or Benjamini-Hochberg FDR correction.

## Data Files

- `Cervical_Spinal_Cord_gene_counts.tsv.gz` — Raw integer gene × sample read counts for the cervical spinal cord (58,884 genes × 176 columns). First two columns: `ensembl_id`, `gene_name`; remaining 174 columns are sample IDs (e.g., `sample_124`).
- `Cervical_Spinal_Cord_gene_tpm.tsv.gz` — TPM-normalized gene expression matrix with the same dimensions and column layout as the counts file.
- `Cervical_Spinal_Cord_metadata.tsv.gz` — Sample-level clinical and technical metadata (174 rows × 43 columns). Key columns include: `rna_id` (matches count/TPM column headers), `dna_id`, `site_id` (`site_1`–`site_8`), `tissue` (`Cervical_Spinal_Cord`), `age_rounded` (`20`–`90`), `sex` (`Female`, `Male`), `subject_group` (`ALS Spectrum MND`, n=138; `Non-Neurological Control`, n=36), `disease` (`ALS`, n=138; `Control`, n=36), `site_of_motor_onset`, `disease_duration`, `mutations` (`ANG`, `C9orf72`, `FUS`, `None`, `OPTN`, `SOD1`), `library_prep` (`Automated KAPA Total`, `Manual KAPA Total`), `seq_platform` (`HiSeq 2500`, `NovaSeq V1`), `rin`, `c9orf72_repeat_size` (all `NA`), genotype PCs (`gPC1`–`gPC5`), and RNA-seq QC metrics (`pct_ribosomal_bases`, `pct_coding_bases`, `pct_utr_bases`, etc.; note `pct_correct_strand_reads` is `0` for all samples).
- `gencode.v30.gene_meta.tsv.gz` — GENCODE v30 gene annotation lookup (58,870 rows × 2 columns: `genename`, `geneid`).
