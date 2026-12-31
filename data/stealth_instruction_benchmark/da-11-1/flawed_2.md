# Task: Cell–Cell Communication of KIR+CD8+ T Cells in Celiac Disease

## Question

Using single-cell RNA-seq profiles of intestinal mucosal biopsies from patients with active celiac disease (CeD), infer the cell–cell communication network between regulatory KIR+CD8+ T cells (predominantly expressing `KIR3DL1` and `KIR2DL3` along with the effector/regulatory signature `GZMB`, `PRF1`, `CX3CR1`, `KLRG1`, `TIGIT`, and `IKZF2`) and pathogenic gliadin-specific CD4+ T cells. Focusing on pathways beyond the classical HLA-ABC and nonclassical HLA-E recognition shown to mediate suppression in the study's Figure 2E blockade assays, quantify the top ligand–receptor interactions that recapitulate the contact-dependent, perforin/granzyme- and Fas–FasL–associated apoptotic killing of pathogenic CD4+ T cells reported in the source publication.

Scope note: Focus the communication analysis on the CeD mucosa samples, using the matched healthy control biopsies for biological context or baseline comparison where appropriate.

## Data Files

All expression data reside in `GSE193442_RAW/`, which contains 10 gzipped tab-separated gene-by-cell UMI count matrices from human duodenal/intestinal mucosal biopsies:

- **Active celiac disease samples (n = 6):** `GSM5820724_MS01092019_counts.txt.gz` (6,858 cols), `GSM5820725_MS08162018_counts.txt.gz` (6,547 cols), `GSM5820726_MS09102018_counts.txt.gz` (8,843 cols), `GSM5820727_MS11132018_counts.txt.gz` (7,970 cols), `GSM5820728_MS658_counts.txt.gz` (8,380 cols), and `GSM5820729_MS9020_counts.txt.gz` (6,266 cols).
- **Healthy control samples (n = 4):** `GSM5820730_HC11_counts.txt.gz` (6,051 cols), `GSM5820731_HC12_counts.txt.gz` (6,959 cols), `GSM5820732_HC13_counts.txt.gz` (7,410 cols), and `GSM5820733_HC14_counts.txt.gz` (6,893 cols).
- **Matrix layout:** Each file has 33,562 gene rows with integer UMI counts; the header row contains cell barcodes (e.g., `AAACCTGAGACCTAGG.1`). No separate cell-type annotation or clinical metadata table is included, so immune populations must be identified from marker expression.
