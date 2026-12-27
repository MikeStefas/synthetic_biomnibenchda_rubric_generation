<!-- TASK_ID: da-24-3 -->

Use the gwas summary to find share genetic factors among different metabolites.

## Data Files

Neonatal-metabolites GWAS summary data from the "Genome-wide association study of neonatal metabolites" paper (Cell Genomics). Discovery and replication cohort summary statistics from heel-prick newborn screening, covering ~75 amino-acid / acylcarnitine metabolites and their pairwise ratios.

- `discovery.summary.gz` — GWAS summary statistics from the discovery cohort. Whitespace-separated, no header. Columns (in order): `chr`, `pos`, `ref`, `alt`, `EAF` (effect-allele frequency), `beta`, `SE`, `p_value`, `trait` (metabolite or ratio identifier, e.g. `C0`, `C16`, `PHE/TYR`).
- `replication.summary.gz` — GWAS summary statistics from the replication cohort. Same schema as `discovery.summary.gz`.
- `metabolite.gz` — Per-sample metabolite abundance matrix (tab-separated). Row index `IID` (individual ID); remaining ~75 columns are individual metabolites and metabolite ratios (e.g., `ALA`, `PHE`, `C0`, `C16-OH`, `PHE/TYR`, `(C4DC+C5-OH)/C8`).

For cohort-level allele-frequency weighting, use the published cohort totals: discovery N = 8,744 and replication N = 19,041. These are cohort-level weights, not per-variant or per-trait effective sample sizes.

## Required Outputs

You must produce the following files:

1. **`/app/trace.md`** — A Markdown file documenting your analysis process. Include:
   - Your overall approach and reasoning
   - Key steps taken (data loading, exploration, analysis)
   - Important findings or intermediate results
   - Any assumptions made

2. **`/app/answer.txt`** — A plain text file containing your final answer to the research question. Be specific and quantitative where possible.

## Environment

- **Python 3** and **R** are pre-installed.
- You have internet access and can install additional packages as needed (e.g., `pip install pandas`, `install.packages("ggplot2")`).
- Working directory is `/app`.
- **Do not search for or read the specific source paper, figures, or supplementary materials** that the dataset comes from. Solve the task directly from the provided data and domain knowledge.
