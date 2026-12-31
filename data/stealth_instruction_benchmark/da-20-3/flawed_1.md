# Task: MSigDB Hallmark Pathways Suppressed by Brefeldin-A Across Primary Cell Types

## Question

To reproduce the MSigDB Hallmark enrichment heatmaps in Figures 3b–6b of the primary cell DRUG-seq study, confirm which Hallmark gene sets are suppressed following Brefeldin-A (BFA) treatment relative to DMSO vehicle controls across the four cell types, particularly at mid-to-high doses. Specifically verify the reported broad downregulation of ER–Golgi transport, protein synthesis, inflammatory, cell differentiation, and morphogenesis signatures in AoSMCs and SkMMs, and contrast these with the divergent protein secretion enrichment observed in dermal fibroblasts.

## Data Files

Pre-computed DESeq2 differential-expression results (treated vs matched DMSO controls) from the GDPx2 DRUG-seq screen covering four primary human cell types and three positive-control compounds across six concentrations.

- `pos_de_res/` — Directory containing 72 CSV files named `DE_results_{cell_line}_{compound}_{concentration}.csv` (~11,800–14,200 gene rows each; 9 columns: `baseMean`, `log2FoldChange`, `lfcSE`, `pvalue`, `padj`, `cell_line`, `compound`, `concentration`, `gene_symbol`).
  - `cell_line`: `'human_aortic_smooth_muscle_cells'`, `'human_dermal_fibroblast'`, `'human_epithelial_melanocytes'`, `'human_skeletal_muscle_myoblasts'`
  - `compound`: `'Brefeldin-A'`, `'Dexamethasone'`, `'Trichostatin A'`
  - `concentration` (nM): `'9.5'`, `'28.5'`, `'95'`, `'300'`, `'900'`, `'3000'`
