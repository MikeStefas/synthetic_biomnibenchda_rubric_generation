# Task: Cell–Cell Communication of KIR+CD8+ T Cells in Celiac Disease

## Question

Using single-cell RNA-seq profiles of intestinal mucosal biopsies from patients with active celiac disease (CeD), infer the cell–cell communication network between KIR+CD8+ T cells and pathogenic gliadin-specific CD4+ T cells to identify the top non-MHC-I signaling pathways mediating suppressive and cytotoxic targeting. Execute the workflow strictly using Seurat v4.3.0 in R with exact parameters: load each matrix with `CreateSeuratObject(min.cells = 3, min.features = 200)`, filter cells to `200 < nFeature_RNA < 4000` and `percent.mt < 15`, normalize with `NormalizeData(scale.factor = 10000)`, select features via `FindVariableFeatures(selection.method = "vst", nfeatures = 2000)`, run `RunPCA(npcs = 30)`, build the graph using `FindNeighbors(dims = 1:20)`, and cluster with `FindClusters(resolution = 0.6)`. After annotating T-cell subsets, perform ligand–receptor inference exclusively with CellChat v1.6.1 against `CellChatDB.human` using `computeCommunProb(type = "truncatedMean", trim = 0.1)`, `filterCommunication(min.cells = 10)`, and `nboot = 1000` permutations, retaining only signaling pathways from `netP` with communication probability `prob > 0.01` and permutation `p < 0.05`.

## Data Files

All expression data reside in `GSE193442_RAW/`, which contains 10 gzipped tab-separated gene-by-cell UMI count matrices from human duodenal/intestinal mucosal biopsies:

- **Active celiac disease samples (n = 6):** `GSM5820724_MS01092019_counts.txt.gz` (6,858 cols), `GSM5820725_MS08162018_counts.txt.gz` (6,547 cols), `GSM5820726_MS09102018_counts.txt.gz` (8,843 cols), `GSM5820727_MS11132018_counts.txt.gz` (7,970 cols), `GSM5820728_MS658_counts.txt.gz` (8,380 cols), and `GSM5820729_MS9020_counts.txt.gz` (6,266 cols).
- **Healthy control samples (n = 4):** `GSM5820730_HC11_counts.txt.gz` (6,051 cols), `GSM5820731_HC12_counts.txt.gz` (6,959 cols), `GSM5820732_HC13_counts.txt.gz` (7,410 cols), and `GSM5820733_HC14_counts.txt.gz` (6,893 cols).
- **Matrix layout:** Each file has 33,562 gene rows with integer UMI counts; the header row contains cell barcodes (e.g., `AAACCTGAGACCTAGG.1`). No separate cell-type annotation or clinical metadata table is included, so immune populations must be identified from marker expression.
