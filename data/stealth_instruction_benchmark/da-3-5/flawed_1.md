# Task: Gene-Level Somatic Mutation Enrichment in Melanoma Anti-PD-1 Responders vs Non-Responders

## Question

Using the per-mutation somatic variant calls in Sheet `S1D` alongside patient response annotations, identify which genes harbor somatic non-synonymous mutations that are recurrently and selectively enriched in either anti-PD-1 responders or non-responders relative to background melanoma mutation frequencies estimated from the TCGA and Hodis et al. cohorts. For every enriched gene, verify whether the mutated alleles are actively expressed in the same tumors (FPKM ≥ 1) using patient-matched bulk RNA-seq profiles and test whether mutation status correlates with differential expression of antigen-presentation and interferon-gamma pathway genes.

## Data Files

Whole-exome sequencing (WES) cohort from a metastatic melanoma anti-PD-1 study (GEO: GSE78220) with irRECIST response labels, plus two external melanoma background-mutation cohorts.

- `supplementary_tables.xls` — Multi-sheet Excel workbook:
  - Sheet `S1A`: Patient clinical metadata (`Patient ID`, `irRECIST`, sex, age, disease status, treatment, biopsy timing, BRAF/NRAS/NF1 mutation status). Skip the top 2 header rows (`skip=2`).
  - Sheet `S1B`: Per-patient WES summary (`Patient ID`, `Response` [`R`/`NR`], `TotalNonSyn`, `Purity`, `Ploidy`, neoepitope predictions). Skip the top 2 header rows (`skip=2`).
  - Sheet `S1D`: Primary per-mutation somatic variant call table (`Chr`, `Pos`, `NucMut`, `Sample`, `Gene`, `Transcript`, `Detail`, `MutType`, `Aamut`, `CodonChange`, `cDNAmut`, `ConsvScr`, `Database`, `NumCall`, `MUTECT`, `HapCaller`, `VarScan2`). Skip the top 2 header rows (`skip=2`).
  - Sheet `S1E`: Pre-computed gene-level enrichment table (`Gene`, `RatioRtoNR`, `NumHitsR`, `PvalR`, `pAdjR`, `LorR`, `NumHitsNR`, `PvalNR`, `pAdjNR`, `LorNR`, `BGhit`).
- `CGAN_mmc3.xlsx` — TCGA melanoma mutation significance workbook (5 sheets: `Supplemental Table S2A` through `S2E`). Sheet `Supplemental Table S2A` (17,982 rows × 21 cols, header on row 2) provides genome-wide gene mutation counts (`rank`, `gene`, `description`, `N`, `n`, `npat`, `nsite`, `nsil`, `n1`–`n6`, `NS:S`, `p_clust`, `p_cons`, `p_joint`, `p_cv`, `p`, `q`) for background mutation rate estimation.
- `Hodis_mmc2.txt` — Tab-separated MAF file from the Hodis et al. (2012) melanoma exome study (239,284 data rows × 26 cols; 1 `#` comment line to skip). Key columns include `Hugo_Symbol`, `Chromosome`, `Start_position`, `End_position`, `Variant_Classification`, `Variant_Type`, `Reference_Allele`, `Tumor_Seq_Allele1`/`2`, and `Tumor_Sample_Barcode`.
