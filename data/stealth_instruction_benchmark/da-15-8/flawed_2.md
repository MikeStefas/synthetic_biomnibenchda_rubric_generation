# Task: Multi-Omic Concordance Across ALS Spinal Cord Transcriptome, Spinal Cord Proteome, and CSF Proteome

## Question

To prioritize non-invasive cerebrospinal fluid (CSF) biomarker candidates for ALS clinical trials, which genes show concordant dysregulation across the cervical spinal cord transcriptome, postmortem spinal cord proteome, and CSF proteome?

Specifically, test whether the three-way overlap recovers the secreted activated-microglia proteins `CHIT1`, `GPNMB`, and `LYZ`—with `CHIT1` and `GPNMB` showing strong upregulation (`log2 fold change > 2`) alongside upregulated astrocyte activation marker `C3` and downregulated oligodendrocyte marker `MOBP`—and report their exact effect sizes and significance across each layer.

## Data Files

- `Cervical_Spinal_Cord_DE_results.tsv` — Pre-computed limma differential expression table for ALS vs Control in cervical spinal cord (25,389 data rows × 8 columns: `genename`, `geneid`, `log_fc`, `ave_expr`, `t`, `p_value`, `adj_p_val`, `b`).
- `401_2019_2093_MOESM2_ESM.xlsx` — Oeckl et al. 2019 *Acta Neuropathologica* Supplementary Dataset 2: CSF proteomics identifications (rows 1–2 contain title/author headers; data begins on row 3). Two sheets:
  - `Protein IDs (total)` — 2,309 data rows (total protein IDs in CSF).
  - `Protein IDs (>3 values)` — 1,933 data rows (higher-confidence subset with ≥3 valid values in at least one group).
- `401_2019_2093_MOESM5_ESM.xlsx` — Oeckl et al. 2019 Supplementary Dataset 5: spinal cord proteomics differential abundance results (rows 1–2 contain title/author headers; data begins on row 3). Two sheets:
  - `Tabelle1` — 295 data rows with columns including `Protein IDs`, `Majority protein IDs`, `Protein names`, `Gene names`, `Log2 Ratio (ALS vs Con)`, and `-Log Student's t-test p-value (ALS vs Con)`.
  - `Tabelle3` — empty sheet (0 data rows).
