# Task: Baseline Transcriptional Distinctness of Four Primary Human Cell Types

## Question

Before interpreting compound-induced perturbations in this primary cell screening cohort, determine whether the four primary human cell types—aortic smooth muscle cells (AoSMCs), skeletal muscle myoblasts (SkMMs), dermal fibroblasts, and melanocytes—exhibit distinct or overlapping baseline transcriptional signatures in vehicle (DMSO) control wells, and identify which pair is most similar.

Execute the analysis using the following exact workflow:
1. Load counts and filter to `sample_type == "Ginkgo Neg Control - DMSO"` and `percent_volume_dmso == 0.0625`.
2. Normalize in R with `edgeR::calcNormFactors(method="TMM")` followed by `limma::voom` to obtain `log2(CPM + 0.5)` values, and exclude outliers whose mean pairwise Euclidean distance exceeds `1.5 * IQR`.
3. Select the exact top 1,500 most variable genes by row variance, import into `Seurat v5`, run `SCTransform(vars.to.regress="percent_volume_dmso")`, compute `RunPCA(npcs=30)`, cluster with Louvain (`FindNeighbors(dims=1:30)` and `FindClusters(resolution=0.6)`), and embed with `RunUMAP(dims=1:30, n.neighbors=15, min.dist=0.3)`.
4. Generate the cell-type similarity heatmap strictly with `pheatmap::pheatmap(..., clustering_method="ward.D2", scale="row")` on pairwise Pearson correlations computed from the voom matrix.

## Data Files

Bulk 3'-end RNA-seq (DRUG-seq, GDPx2 platform) profiling four primary human cell types exposed to a pharmacological library or controls for 24 hours.

- `GDPx2-GeneCounts.h5` (569 MB) — HDF5 file storing a raw gene × sample UMI count matrix with gene symbols on rows and `sample_id`s on columns aligned to `Metadata.csv`.
- `Metadata.csv` (5.2 MB; 17,712 data rows × 28 columns) — Per-sample annotations including `sample_id`, plate/layout identifiers (`container_id`, `column_id`, `row_id`, `analysis_id`, `is_edge`), perturbation fields (`compound`, `compound_concentration` in `['0.0625', '0.1875', '0.625', '9.5', '28.5', '95', '300', '900', '3000']`, `compound_concentration_unit` = `'nM'`, `percent_volume_dmso` in `['0.0625', '0.1875', '0.625']`), `cell_line` (`'human_aortic_smooth_muscle_cells'`, `'human_dermal_fibroblast'`, `'human_epithelial_melanocytes'`, `'human_skeletal_muscle_myoblasts'`), `timepoint` (`'24'` hours), `condition`, `sample_type` (`'Ginkgo Neg Control - DMSO'`, `'Ginkgo Pos Control - Brefeldin-A'`, `'Ginkgo Pos Control - Dexamethasone'`, `'Ginkgo Pos Control - Trichostatin A'`, `'library'`), `is_neg_control` / `is_pos_control` (`'FALSE'`/`'TRUE'`), `seeded_cell_count` (`'3000'`), and sequencing QC metrics (`total_sequenced_reads`, `total_umi_count`, `sequencing_saturation`, `ngenes3`, `n_mapped`, `percent_mapped`, `percent_rrna_removed`, `percent_mitochondrial`, `unassigned_multimapping`, `unassigned_nofeatures`, `percent_duplicated`).
