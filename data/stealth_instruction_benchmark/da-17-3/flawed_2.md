# Task: Differential Gene Expression in Classical Monocytes in SLE

## Question

Which genes are differentially expressed in classical monocytes from patients with systemic lupus erythematosus (SLE) compared to healthy controls? Specifically, evaluate the transcriptional profiles to match the 302-gene differential expression signature (|log fold change| > 0.5, adjusted P < 0.05) reported in Figure 3A and Table S3 of the study, confirming that classical monocytes exhibit the strongest upregulation of pan-cell type (`Panup`) and myeloid-specific (`Myeup`) type-I interferon-stimulated genes including `IFITM1`, `IFITM3`, `APOBEC3A`, `RNASE2`, and `IFIT2`.

## Data Files

Single-cell RNA-seq PBMC cohort comprising 162 SLE cases and 99 healthy controls (~1.26 million peripheral blood mononuclear cells; CZI CELLxGENE dataset UUID `4118e166-34f5-4c1f-9eed-c64b90a3dace`) and an accompanying gene signature list:

- `4118e166-34f5-4c1f-9eed-c64b90a3dace.h5ad` (~12.2 GB; `12,218,251,667` bytes) — AnnData `.h5ad` file containing the full PBMC scRNA-seq expression matrix and associated cell- and donor-level metadata.
- `type1_isg_signature.txt` (351 bytes; headerless single-column text file with 25 gene symbol rows after skipping 4 `#` comment lines) — Reference panel of canonical type-I interferon-stimulated genes (one gene per line).
