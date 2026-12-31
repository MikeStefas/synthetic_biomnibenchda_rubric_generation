# Task: Activating Phosphosites on Druggable Proteins with Tumor Elevation and CRISPR Dependency

## Question

Across the CPTAC cohorts with matched normal tissue, identify activating phosphosites on druggable proteins that are significantly elevated in tumors and paired with CRISPR dependency of the corresponding host gene in lineage-matched cancer cell lines. Prioritize recurrent non-pan-essential hyperactivation events across drug-target tiers, and integrate inferred kinase activity (KSEA) where relevant.

## Data Files

Harmonized CPTAC pan-cancer proteogenomic druggability supplementary workbooks covering eight cohorts with matched normal tissue (`CCRCC`, `COAD`, `HNSCC`, `LSCC`, `LUAD`, `OV`, `PDAC`, `UCEC`).

- `mmc2.xlsx` — Druggability tier and annotation workbook (5 sheets: `Information`, `Table S2A`–`Table S2D`):
  - `Table S2A` (2,864 rows incl. header): `Ensembl Gene ID`, `Gene Symbol`, `Assigned Tier` (`T1`–`T5`), `Possible Tiers`, `Pharos Protein Family`.
  - `Table S2B` (4,053 rows incl. header × 8 cols): `Drug ID`, `Drug Name`, `Target Gene ID`, `Target Gene Symbol`, `Approved`, `Cancer Indication`, `Tier`, `Database`.
  - `Table S2C` (1,668 rows incl. header): `Ensembl Gene ID`, `Gene Symbol`, `Category Sources (DGIdb)`, `Category (DGIdb)`, `Tier`.
  - `Table S2D` (1,114 rows incl. header): `Ensembl Gene ID`, `Gene Symbol`, `Surfaceome Label Source`, `Tier`.
- `mmc4.xlsx` — Tumor-altered phosphosite abundance and kinase activity workbook (3 sheets: `Information`, `Table S4A`, `Table S4B`):
  - `Table S4A` (18,170 rows incl. header × 22 cols): `Phosphosite ID`, `Ensembl Gene ID`, `GeneSymbol`, `EssentialGenes` (`1` = DepMap pan-essential, `0` otherwise), `Family`, `Gene Symbol with site`, `ActivatingSite` (`0` = known activating phosphorylation site on a kinase, `1` = non-activating or inhibitory site), `Tier`, `Tier1`–`Tier5` (binary flags), cohort indicator columns (`CCRCC`, `COAD`, `HNSCC`, `LSCC`, `LUAD`, `OV`, `PDAC`, `UCEC`; `1` = significantly elevated in tumor vs. normal at adj. p ≤ 0.01 with host-gene CRISPR dependency), and `CancerTypeCount`.
  - `Table S4B` (1,000 rows incl. header): `Kinase`, `KSEA Z Score`, `Cancer Type`, `p value`, `adjusted p value`.
  - **Parsing note**: Several sheets include trailing empty Excel columns (reported as 21–26 columns) beyond the populated schema.
