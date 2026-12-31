# Task: Association Between Tumor Mutational Load and Anti-PD-1 Response in Melanoma

## Question

Evaluate whether tumor mutational load (non-synonymous somatic mutation counts and predicted neoepitope burdens) is associated with objective clinical response to anti-PD-1 immunotherapy in this metastatic melanoma cohort. Confirm using a two-sided Mann-Whitney test that responding tumors harbor a higher but statistically non-significant burden than non-responding tumors (median ~495 vs ~281 nsSNVs, p ≈ 0.30; HLA class I neoepitopes ~231 vs ~156, p ≈ 0.41; HLA class II ~130 vs ~95, p ≈ 0.36), and ensure your findings match Table S1B and Figures 1A–1D of the study.

## Data Files

Whole-exome sequencing (WES) cohort from a metastatic melanoma anti-PD-1 study (GEO: GSE78220) with irRECIST clinical response annotations.

- `supplementary_tables.xls` — Multi-sheet Excel workbook containing clinical and genomic tables:
  - Sheet `S1A`: Patient clinical characteristics (`Patient ID`, `irRECIST`, study site, sex, age, disease status, overall survival, vital status, prior MAPKi therapy, anatomical location, BRAF/NRAS/NF1 mutation status, treatment, biopsy timing, and sequencing accession IDs). Skip the top 2 header rows (`skip=2`).
  - Sheet `S1B`: Per-patient WES and neoepitope summary (`Patient ID`, `BRCA2mutant?`, `IPRES signature`, `Response` [`R`/`NR`], `Purity`, `Ploidy`, `AvgCov`, `PctCov15`, `TotalNonSyn`, `TotalNonSyn_Exp`, `TotalIndelNonSyn`, HLA class I/II neoepitope binding columns [`Binder`, `StrongBinder`], and mutation spectrum fractions). Skip the top 2 header rows (`skip=2`).
  - Sheet `S1C`: Copy number variation data.
  - Sheet `S1D`: Per-mutation somatic variant calls (`Chr`, `Pos`, `NucMut`, `Sample`, `Gene`, `Transcript`, `Detail`, `MutType`, `Aamut`, `CodonChange`, `cDNAmut`, `ConsvScr`, `Database`, `NumCall`, `MUTECT`, `HapCaller`, `VarScan2`).
  - Sheet `S1E`: Gene-level mutation enrichment summary comparing responders and non-responders.
