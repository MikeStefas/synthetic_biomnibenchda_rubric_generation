# Task: Benchmarking Phase-Separation Predictors on MLO Participant vs Control Proteomes

## Question

Using the binary dataset-membership indicators for membraneless organelle (MLO) participant sets and membrane-bound/non-PS control sets alongside a fixed non-PS background (e.g., `hNoPS`), evaluate and compare screening performance across multiple phase-separation predictors (`PLAAC`, `PScore`, `catGRANULE`, `SaPS-8fea`/`10fea`, `PdPS-8fea`/`10fea`). Assess whether these predictors consistently discriminate MLO participant proteomes better than the control proteomes, accounting for training-protein leakage.

## Data Files

Human phase-separation (PS) predictor benchmark dataset with proteome-level biophysical features, multi-species predictor scores, and curated MLO/control membership tables.

- `h_combined_with_flags.xlsx` — Human proteome master table (`sheet1`, 8,957 rows × 18 columns): `UniprotEntry`, `Gene name`, `Organism`, `Organism ID`, `length`, `Hydropathy`, `FCR`, `IDR`, `LCR`, `PScore`, `PLAAC`, `catGRANULE`, `DeepCoil`, `Phos freq`, `DeepPhase`, `hSaPS`, `hPdPS`, and `hNoPS`.
- `sequence_prediction.xlsx` — Predictor scores and percentile ranks across sequences (`sheet1`, 116,807 rows × 17 columns): unnamed UniProt accession column (`<col1>`), `Organism`, `Sequence`, raw scores (`catGRANULE`, `PLAAC`, `PScore`, `SaPS-8fea`, `PdPS-8fea`, `SaPS-10fea`, `PdPS-10fea`), and percentile-rank counterparts (`*_rnk`).
- `List_of_proteins_for_comparing_MLO_enrichment.xlsx` — Dataset membership table with a title in row 1 and column headers in row 2. Two sheets: `Original data` (3,986 rows × 7 columns) and `Training proteins removed` (3,815 rows × 7 columns). Columns: `UniprotEntry` followed by inverted 0/1 membership flags (`0` = member of the listed dataset, `1` = excluded/non-member) for `OpenCell nuclear punctae`, `DACT1-particulate proteome`, `G3BP1 proximity labeling`, `PhaSepDB high-throughput`, `Proteomics of human mitochondri...`, and `Amyloid fiber-forming proteins`.
