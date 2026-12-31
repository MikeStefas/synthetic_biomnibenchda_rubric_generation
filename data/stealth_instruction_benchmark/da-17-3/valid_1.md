# Task: Differential Gene Expression in Classical Monocytes in SLE

## Question

Which genes are differentially expressed in classical monocytes from patients with systemic lupus erythematosus (SLE) compared to healthy controls? Characterize the transcriptional dysregulation in this population—including its relationship to canonical type-I interferon signaling—to highlight molecular drivers of monocyte dysfunction and candidate therapeutic targets, accounting for donor-level replication and potential demographic or technical confounders.

## Data Files

Single-cell RNA-seq PBMC cohort comprising 162 SLE cases and 99 healthy controls (~1.26 million peripheral blood mononuclear cells; CZI CELLxGENE dataset UUID `4118e166-34f5-4c1f-9eed-c64b90a3dace`) and an accompanying gene signature list:

- `4118e166-34f5-4c1f-9eed-c64b90a3dace.h5ad` (~12.2 GB; `12,218,251,667` bytes) — AnnData `.h5ad` file containing the full PBMC scRNA-seq expression matrix and associated cell- and donor-level metadata.
- `type1_isg_signature.txt` (351 bytes; headerless single-column text file with 25 gene symbol rows after skipping 4 `#` comment lines) — Reference panel of canonical type-I interferon-stimulated genes (one gene per line).
