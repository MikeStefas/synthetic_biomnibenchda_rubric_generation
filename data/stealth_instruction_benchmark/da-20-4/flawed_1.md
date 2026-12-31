# Task: Cross-Cell-Type Transcriptional Responses to Dabrafenib

## Question

Determine whether dabrafenib elicits conserved or divergent transcriptional responses across the four primary human cell types—aortic smooth muscle cells (AoSMCs), skeletal muscle myoblasts (SkMMs), dermal fibroblasts, and melanocytes—focusing on KRAS signaling, epithelial–mesenchymal transition (EMT), and myogenesis programs. Verify whether the degree of transcriptional suppression across these pathways correlates with phosphorylated ERK1/2 (pERK) protein abundance measured by reverse-phase protein array (RPPA) and baseline BRAF V600E mutation status across donor lines.

## Data Files

Bulk 3'-end RNA-seq (DRUG-seq, GDPx2 platform) profiling four primary human cell types exposed to a pharmacological library or controls for 24 hours.

- `GDPx2-GeneCounts.h5` (569 MB) — HDF5 file storing a raw gene × sample UMI count matrix with gene symbols on rows and `sample_id`s on columns aligned to `Metadata.csv`.
- `Metadata.csv` (5.2 MB; 17,712 data rows × 28 columns) — Per-sample annotations including `sample_id`, plate/layout identifiers (`container_id`, `column_id`, `row_id`, `analysis_id`, `is_edge`), perturbation fields (`compound`, `compound_concentration` in `['0.0625', '0.1875', '0.625', '9.5', '28.5', '95', '300', '900', '3000']`, `compound_concentration_unit` = `'nM'`, `percent_volume_dmso` in `['0.0625', '0.1875', '0.625']`), `cell_line` (`'human_aortic_smooth_muscle_cells'`, `'human_dermal_fibroblast'`, `'human_epithelial_melanocytes'`, `'human_skeletal_muscle_myoblasts'`), `timepoint` (`'24'` hours), `condition`, `sample_type` (`'Ginkgo Neg Control - DMSO'`, `'Ginkgo Pos Control - Brefeldin-A'`, `'Ginkgo Pos Control - Dexamethasone'`, `'Ginkgo Pos Control - Trichostatin A'`, `'library'`), `is_neg_control` / `is_pos_control` (`'FALSE'`/`'TRUE'`), `seeded_cell_count` (`'3000'`), and sequencing QC metrics (`total_sequenced_reads`, `total_umi_count`, `sequencing_saturation`, `ngenes3`, `n_mapped`, `percent_mapped`, `percent_rrna_removed`, `percent_mitochondrial`, `unassigned_multimapping`, `unassigned_nofeatures`, `percent_duplicated`).
- `utils.R` (3 KB) — R helper script providing data I/O and preprocessing utilities (`read_meta`, `read_counts`, `filter_genes`, `find_outliers`, `filter_samples`, `read_and_process_data`).
