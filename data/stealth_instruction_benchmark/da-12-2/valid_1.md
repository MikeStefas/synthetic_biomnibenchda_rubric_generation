# Task: Hallmark G2M Checkpoint Enrichment in Shared Perturbation DEGs

## Question

Determine whether the Hallmark G2M checkpoint gene set (`HALLMARK_G2M_CHECKPOINT`) is significantly enriched (p < 0.05) among the differentially expressed genes (DEGs) shared between the overexpression and knockdown in-vitro lung adenocarcinoma experiments.

Scope note: Report the overlap gene set size, the enrichment statistic, p-value, and any leading overlapping G2M checkpoint genes supporting your conclusion.

## Data Files

- `TS7.xlsx` — Supplementary DEG table (single sheet `Sheet1`, 5,316 rows). Row 1 holds split group titles (`DEGs of overexpression groups in A549` and `DEGs of knockdown groups in H1299`), and row 2 holds column headers. Columns 1–3 list the A549 overexpression DEGs (`Gene name`, `log2FC`, `Genes overlapped with DEGs of KD groups`), where a `"v"` marker flags genes shared with the knockdown set; columns 5–7 list the H1299 knockdown DEGs with the mirrored structure (`Gene name`, `log2FC`, `Genes overlapped with DEGs of OP groups`).
- `GSEA_gmt.gmt` — Collection of 50 MSigDB Hallmark gene sets in standard GMT format (one gene set per line: pathway name, description/URL, and tab-separated gene symbols; includes sets such as `HALLMARK_ADIPOGENESIS`, `HALLMARK_ALLOGRAFT_REJECTION`, and `HALLMARK_ANDROGEN_RESPONSE`).
