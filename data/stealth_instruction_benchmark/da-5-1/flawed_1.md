# Task: Prioritizing Druggable Protein Targets in Pancreatic Ductal Adenocarcinoma (PDAC)

## Question

Integrate druggability-tier annotations with tumor-versus-normal protein overexpression and cancer cell-line CRISPR dependency indicators to prioritize candidate therapeutic targets for pancreatic ductal adenocarcinoma (PDAC). Specifically, confirm the 457 total druggable tumor-overexpressed dependencies across cohorts and the 51 non-pan-essential pan-cancer targets (5 Tier 1, 7 Tier 2, 19 Tier 3, 15 Tier 4, and 5 Tier 5), including the pan-cohort leaders GART (Tier 1) and PAK1 (Tier 3) across all eight cohorts and the hypomethylation-associated PDAC dependency BIN2 reported in Figure 2B and Figure 2D.

## Data Files

Harmonized CPTAC pan-cancer proteogenomic druggability supplementary workbooks covering eight cohorts with matched normal tissue (`CCRCC`, `COAD`, `HNSCC`, `LSCC`, `LUAD`, `OV`, `PDAC`, `UCEC`).

- `mmc2.xlsx` — Druggability tier and annotation workbook (5 sheets: `Information`, `Table S2A`–`Table S2D`):
  - `Table S2A` (2,864 rows incl. header): `Ensembl Gene ID`, `Gene Symbol`, `Assigned Tier` (`T1`–`T5`), `Possible Tiers`, `Pharos Protein Family`.
  - `Table S2B` (4,053 rows incl. header × 8 cols): `Drug ID`, `Drug Name`, `Target Gene ID`, `Target Gene Symbol`, `Approved`, `Cancer Indication`, `Tier`, `Database`.
  - `Table S2C` (1,668 rows incl. header): `Ensembl Gene ID`, `Gene Symbol`, `Category Sources (DGIdb)`, `Category (DGIdb)`, `Tier`.
  - `Table S2D` (1,114 rows incl. header): `Ensembl Gene ID`, `Gene Symbol`, `Surfaceome Label Source`, `Tier`.
- `mmc3.xlsx` — Tumor-overexpressed protein dependencies and genomic aberration workbook (5 sheets: `Information`, `Table S3A`–`Table S3D`):
  - `Table S3A` (5,263 rows incl. header × 19 cols): `Ensembl Gene ID`, `GeneSymbol`, `EssentialGenes` (`1` = DepMap pan-essential, `0` otherwise), `Family`, `Tier`, `Tier1`–`Tier5` (binary flags), cohort indicator columns (`CCRCC`, `COAD`, `HNSCC`, `LSCC`, `LUAD`, `OV`, `PDAC`, `UCEC`; `1` = significantly overexpressed in tumor vs. normal at adj. p ≤ 0.01 and CRISPR dependency in matched cell lines), and `CancerTypeCount`.
  - `Table S3B` (1,209 rows incl. header): `Cancer Type`, `Ensembl Gene ID`, `mean_difference.rna`, `pval.rna`, `mean_difference.protein`, `pval.protein`, `signed_p.rna`, `signed_p.protein`, `Tier`, `GeneSymbol` (mutation cis-effects per `Information` sheet).
  - `Table S3C` (8,992 rows incl. header × 11 cols): `Cancer Type`, `Ensembl Gene ID`, `correlation_coef.rna`, `pval.rna`, `correlation_coef.protein`, `pval.protein`, `signed_pval.rna`, `signed_pval.protein`, `Tier`, `GeneSymbol`, `overexpressed_protein`.
  - `Table S3D` (1,000 rows incl. header): `Cancer Type`, `Ensembl Gene ID`, `correlation_coef.rna`, `pval.rna`, `FDR.rna`, `correlation_coef.protein`, `pval.protein`, `fdr.prot`, `target`, `GeneSymbol`, `overexpressed_protein`.
  - **Parsing note**: Several sheets include trailing empty Excel columns (reported as 26 columns) beyond the populated schema.
