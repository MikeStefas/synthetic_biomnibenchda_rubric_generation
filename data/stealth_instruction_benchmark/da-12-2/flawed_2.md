# Task: Shared Perturbation DEG Overlap Count and Hallmark Pathway Check

## Question

Inspect the overexpression-group and knockdown-group DEG tables in `TS7.xlsx` and count how many rows in the A549 overexpression block are flagged with `"v"` in the `Genes overlapped with DEGs of KD groups` column. Report that total along with the first ten flagged gene symbols and their corresponding `log2FC` values, and verify whether `GSEA_gmt.gmt` contains an entry named `HALLMARK_G2M_CHECKPOINT` together with its total number of member genes.

Scope note: Present the count, the top ten flagged entries as listed in the spreadsheet order, and the GMT membership size in a concise summary table.

## Data Files

- `TS7.xlsx` — Supplementary DEG table (single sheet `Sheet1`, 5,316 rows). Row 1 holds split group titles (`DEGs of overexpression groups in A549` and `DEGs of knockdown groups in H1299`), and row 2 holds column headers. Columns 1–3 list the A549 overexpression DEGs (`Gene name`, `log2FC`, `Genes overlapped with DEGs of KD groups`), where a `"v"` marker flags genes shared with the knockdown set; columns 5–7 list the H1299 knockdown DEGs with the mirrored structure (`Gene name`, `log2FC`, `Genes overlapped with DEGs of OP groups`).
- `GSEA_gmt.gmt` — Collection of 50 MSigDB Hallmark gene sets in standard GMT format (one gene set per line: pathway name, description/URL, and tab-separated gene symbols; includes sets such as `HALLMARK_ADIPOGENESIS`, `HALLMARK_ALLOGRAFT_REJECTION`, and `HALLMARK_ANDROGEN_RESPONSE`).
