# Task: Circulating Immune Cell Frequency Shifts in Systemic Lupus Erythematosus

## Question

Which circulating peripheral blood immune cell populations show statistically significant differences in relative frequency between patients with systemic lupus erythematosus (SLE) and healthy controls? To standardize reporting, you must load the dataset with `scanpy` (using backed read mode), discard any cell with fewer than 200 detected genes or more than 10% mitochondrial reads, aggregate cell counts strictly at the donor level using the primary cell-type annotation column, and convert them to within-donor proportions. Fit a separate weighted least squares regression in `statsmodels.formula.api.wls` for each cell type within each ancestry stratum using the exact formula `proportion ~ disease_status + age + sex + batch` weighted by the square root of each donor's total cell count. Combine the resulting ancestry-specific p-values using Fisher's method (`scipy.stats.combine_pvalues(..., method='fisher')`) and declare significance solely by Bonferroni-adjusted p < 0.05. Do not substitute alternative compositional frameworks (such as CLR-transformed models, Dirichlet-multinomial regression, scCODA, or nonparametric rank tests).

## Data Files

Single-cell RNA-seq PBMC cohort comprising 162 SLE cases and 99 healthy controls (~1.26 million peripheral blood mononuclear cells; CZI CELLxGENE dataset UUID `4118e166-34f5-4c1f-9eed-c64b90a3dace`):

- `4118e166-34f5-4c1f-9eed-c64b90a3dace.h5ad` (~12.2 GB; `12,218,251,667` bytes) — AnnData `.h5ad` file containing the full PBMC scRNA-seq expression matrix and associated cell- and donor-level metadata.
