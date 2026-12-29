<!-- TASK_ID: da-26-2 -->

Using CCLE cancer cell line gene expression, and depmap scores in cell lines and patients. Analyze and identify which biomarkers are statistically significant in BRCA when predicting TCGA patient-level DepMap scores, specifically focusing on those that are present in patient data but do not manifest in cell line models

## Data Files

Translational cancer dependency map data from the "Building a translational cancer dependency map for The Cancer Genome Atlas" paper (Nature Cancer). Pairs CCLE cancer cell-line DepMap CRISPR essentiality scores with TCGA patient expression to produce patient-level predicted dependency scores; subset (`sub_`) files focus on the BRCA cohort used here.

- `sub_CCLE_TCGA_ID_meta.csv` — Metadata and ID mapping table linking CCLE cell lines to their TCGA-matched cancer types (BRCA and others). Contains sample/patient IDs, cancer-type labels, and subtype annotations (e.g., PAM50 where available).
- `sub_CCLE_depmapscore.txt` — CCLE cell-line DepMap gene essentiality scores (tab-separated, genes × cell lines; more negative = stronger dependency).
- `sub_CCLE_exp.Rdata` — R data object with CCLE cell-line gene expression (genes × cell lines).
- `sub_TCGA_depmapscore.txt` — Patient-level PREDICTED DepMap scores for TCGA (tab-separated, genes × TCGA patients). Output of the translational-dependency model applied to TCGA expression.
- `sub_TCGA_exp.txt` — TCGA patient gene expression (tab-separated, genes × patients). Used both as model input and for downstream clustering/association.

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
