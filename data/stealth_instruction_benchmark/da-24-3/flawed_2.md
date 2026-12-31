# Task: Shared Genetic Factors Across Neonatal Metabolites

## Question

To reproduce the metabolite–gene pleiotropy network reported in Figure 4A and Table 1 of the neonatal metabolite GWAS study, use the discovery and replication summary statistics to confirm that `ACADM` (`rs1146593`), `ASB17`, and `MSH4` share significant associations across `C6`, `C8`, and `(C3DC+C4-OH)/C10` (with negative effect directions around β ≈ −0.11 to −0.12 SD for `rs1146593`), while `CPT2`, `MAGOH`, and `LRP8` converge on `C6DC` at meta-analysis p < 6.67 × 10⁻¹⁰.

For cohort-level allele-frequency weighting, use the published cohort totals: discovery N = 8,744 and replication N = 19,041 (cohort-level weights rather than per-variant or per-trait effective sample sizes).

## Data Files

Newborn-screening metabolite GWAS summary statistics and individual-level metabolite measurements covering ~75 amino acids, acylcarnitines, and derived ratios.

- `discovery.summary.gz` (9.6 MB; 266,162 data rows × 9 columns, headerless, whitespace-separated) — Discovery-cohort GWAS summary statistics. Column order: `chr`, `pos`, `ref` (`['A', 'C', 'G', 'T']`), `alt` (`['A', 'C', 'G', 'T']`), `EAF` (effect-allele frequency), `beta`, `SE`, `p_value`, `trait` (metabolite or ratio identifier such as `C0`, `C16`, `PHE/TYR`).
- `replication.summary.gz` (9.8 MB; 266,162 data rows × 9 columns, headerless, whitespace-separated) — Replication-cohort GWAS summary statistics sharing the exact schema of `discovery.summary.gz`.
- `metabolite.gz` (2.0 MB; 8,737 data rows × 76 columns, tab-separated) — Per-sample neonatal metabolite abundance matrix indexed by `IID` with 75 metabolite and ratio columns (e.g., `ALA`, `ARG`, `CIT`, `TYR`, `C0`, `C6`, `C8`, `C16`, `C16:1-OH`, `PHE/TYR`, `(C4DC+C5-OH)/C8`, with `'NA'` for missing entries).
