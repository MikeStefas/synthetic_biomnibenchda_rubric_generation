# Task: Classical Monocyte Expression Profiling in SLE

## Question

Explore the classical monocyte subset in the provided PBMC single-cell dataset alongside the accompanying interferon gene list, and summarize any interesting expression patterns or notable genes you observe. As part of your summary, report how many of the genes listed in `type1_isg_signature.txt` are detected with nonzero expression in classical monocytes.

## Data Files

Single-cell RNA-seq PBMC cohort comprising 162 SLE cases and 99 healthy controls (~1.26 million peripheral blood mononuclear cells; CZI CELLxGENE dataset UUID `4118e166-34f5-4c1f-9eed-c64b90a3dace`) and an accompanying gene signature list:

- `4118e166-34f5-4c1f-9eed-c64b90a3dace.h5ad` (~12.2 GB; `12,218,251,667` bytes) — AnnData `.h5ad` file containing the full PBMC scRNA-seq expression matrix and associated cell- and donor-level metadata.
- `type1_isg_signature.txt` (351 bytes; headerless single-column text file with 25 gene symbol rows after skipping 4 `#` comment lines) — Reference panel of canonical type-I interferon-stimulated genes (one gene per line).
