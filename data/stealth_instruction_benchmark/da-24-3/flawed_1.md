# Task: Shared Genetic Factors Across Neonatal Metabolites

## Question

Using the discovery and replication GWAS summary statistics, identify shared genetic variants and loci associated with multiple neonatal amino acids, acylcarnitines, or metabolic ratios, and evaluate consistency across cohorts. Furthermore, test whether the genes mapped to these pleiotropic loci show significant expression enrichment in fetal hepatocyte subtype 3 and fetal kidney proximal tubules using single-cell transcriptomic data, and validate neonatal allele-transmission concordance in the 602 high-depth WGS trios.

For cohort-level allele-frequency weighting, use the published cohort totals: discovery N = 8,744 and replication N = 19,041 (cohort-level weights rather than per-variant or per-trait effective sample sizes).

## Data Files

Newborn-screening metabolite GWAS summary statistics and individual-level metabolite measurements covering ~75 amino acids, acylcarnitines, and derived ratios.

- `discovery.summary.gz` (9.6 MB; 266,162 data rows × 9 columns, headerless, whitespace-separated) — Discovery-cohort GWAS summary statistics. Column order: `chr`, `pos`, `ref` (`['A', 'C', 'G', 'T']`), `alt` (`['A', 'C', 'G', 'T']`), `EAF` (effect-allele frequency), `beta`, `SE`, `p_value`, `trait` (metabolite or ratio identifier such as `C0`, `C16`, `PHE/TYR`).
- `replication.summary.gz` (9.8 MB; 266,162 data rows × 9 columns, headerless, whitespace-separated) — Replication-cohort GWAS summary statistics sharing the exact schema of `discovery.summary.gz`.
- `metabolite.gz` (2.0 MB; 8,737 data rows × 76 columns, tab-separated) — Per-sample neonatal metabolite abundance matrix indexed by `IID` with 75 metabolite and ratio columns (e.g., `ALA`, `ARG`, `CIT`, `TYR`, `C0`, `C6`, `C8`, `C16`, `C16:1-OH`, `PHE/TYR`, `(C4DC+C5-OH)/C8`, with `'NA'` for missing entries).
