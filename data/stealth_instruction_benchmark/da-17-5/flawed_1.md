# Task: Ancestry-Stratified Immune Cell Changes in SLE

## Question

Do systemic lupus erythematosus (SLE)–associated alterations in circulating immune cell populations differ between patients of Asian versus European ancestry? Follow this exact modeling protocol: load the AnnData object with `scanpy.read_h5ad`, filter out any donor with fewer than 500 total cells, compute per-donor cell-type proportions, and apply an arcsine-square-root transformation to every proportion. For each cell type, fit an ordinary least squares model using `statsmodels.formula.api.ols` with the exact specification `transformed_prop ~ C(disease) * C(ancestry) + age + C(sex) + C(batch)`. Extract solely the two-sided Wald p-value for the `C(disease):C(ancestry)` interaction term, adjust across cell types with Benjamini–Hochberg FDR, and flag differences strictly at `q < 0.01` and absolute log2 fold-change difference `> 0.25`. Do not use alternative regression frameworks, random-effects models, or stratified meta-analyses.

## Data Files

Single-cell RNA-seq PBMC cohort comprising 162 SLE cases and 99 healthy controls (~1.26 million peripheral blood mononuclear cells; CZI CELLxGENE dataset UUID `4118e166-34f5-4c1f-9eed-c64b90a3dace`):

- `4118e166-34f5-4c1f-9eed-c64b90a3dace.h5ad` (~12.2 GB; `12,218,251,667` bytes) — AnnData `.h5ad` file containing the full PBMC scRNA-seq expression matrix and associated cell- and donor-level metadata.
