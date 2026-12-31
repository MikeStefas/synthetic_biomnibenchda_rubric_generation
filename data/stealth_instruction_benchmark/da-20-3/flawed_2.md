# Task: MSigDB Hallmark Pathways Suppressed by Brefeldin-A Across Primary Cell Types

## Question

To evaluate Brefeldin-A (BFA) as a secretory pathway disruptor across diverse primary human cell types, identify which MSigDB Hallmark gene sets are consistently suppressed following BFA treatment relative to DMSO vehicle controls across aortic smooth muscle cells, skeletal muscle myoblasts, dermal fibroblasts, and melanocytes. Additionally, quantify how closely BFA's pathway-suppression profile correlates with the ER-stress activator thapsigargin and other stress-pathway modulators in the 89-compound screening library across replicate wells.

## Data Files

Pre-computed DESeq2 differential-expression results (treated vs matched DMSO controls) from the GDPx2 DRUG-seq screen covering four primary human cell types and three positive-control compounds across six concentrations.

- `pos_de_res/` — Directory containing 72 CSV files named `DE_results_{cell_line}_{compound}_{concentration}.csv` (~11,800–14,200 gene rows each; 9 columns: `baseMean`, `log2FoldChange`, `lfcSE`, `pvalue`, `padj`, `cell_line`, `compound`, `concentration`, `gene_symbol`).
  - `cell_line`: `'human_aortic_smooth_muscle_cells'`, `'human_dermal_fibroblast'`, `'human_epithelial_melanocytes'`, `'human_skeletal_muscle_myoblasts'`
  - `compound`: `'Brefeldin-A'`, `'Dexamethasone'`, `'Trichostatin A'`
  - `concentration` (nM): `'9.5'`, `'28.5'`, `'95'`, `'300'`, `'900'`, `'3000'`
