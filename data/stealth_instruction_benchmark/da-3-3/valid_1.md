# Task: Transcriptomic Resistance Programs in Melanoma Anti-PD-1 Therapy

## Question

Identify transcriptomically defined biological processes, gene signatures, and differentially expressed genes associated with innate resistance to anti-PD-1 checkpoint blockade in metastatic melanoma. Compare pretreatment tumor expression profiles between responding and non-responding patients to characterize the transcriptional programs underlying treatment failure versus response.

## Data Files

Bulk RNA-seq and WES cohort from a metastatic melanoma anti-PD-1 study (GEO: GSE78220) containing pre-treatment (and limited early on-treatment) tumor biopsies with irRECIST response labels.

- `GSE78220_PatientFPKM.xlsx` — Single-sheet Excel workbook (`FPKM`, 25,269 rows × 29 columns) containing gene-level FPKM expression values. First column is `Gene` (HGNC symbol), followed by 28 tumor sample columns formatted as `{PatientID}.{timepoint}` (note: includes `Pt16.OnTx` and two biopsies for patient 27, `Pt27A.baseline` and `Pt27B.baseline`).
- `supplementary_tables.xls` — Multi-sheet Excel workbook of clinical and genomic annotations:
  - Sheet `S1A`: Patient clinical metadata (irRECIST response, study site, sex, age, disease status, overall survival, vital status, prior MAPKi exposure, anatomical site, BRAF/NRAS/NF1 status, treatment, biopsy timing, accession IDs). Skip the top 2 header rows (`skip=2`).
  - Sheet `S1B`: Per-patient WES and neoepitope summary metrics (`Patient ID`, binary `Response` [`R`/`NR`], `TotalNonSyn`, `Purity`, `Ploidy`, neoepitope predictions, mutation spectrum fractions).
  - Sheet `S1C`: Copy number variation calls.
  - Sheet `S1D`: Somatic variant calls (`Chr`, `Pos`, `NucMut`, `Sample`, `Gene`, `Transcript`, `Detail`, `MutType`, `Aamut`, `CodonChange`, `cDNAmut`, `ConsvScr`, `Database`, `NumCall`, `MUTECT`, `HapCaller`, `VarScan2`).
  - Sheet `S1E`: Gene-level mutation enrichment summary comparing responders and non-responders.
