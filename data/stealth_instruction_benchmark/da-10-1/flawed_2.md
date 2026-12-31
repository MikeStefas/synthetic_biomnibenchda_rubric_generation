# Task: Amino-Acid Composition and Predictor Benchmarking of Self-Assembling vs Partner-Dependent Phase-Separating Proteins

## Question

From `sequence_prediction_filtered.xlsx`, count how many proteins are flagged `SaPS == 1` and how many are flagged `NoPS == 1`, and compute the mean and standard deviation of `PScore` and `catGRANULE` for each of those two groups.

## Data Files

Phase-separation (PS) benchmark dataset containing sequence-level predictor scores, percentile ranks, class-membership indicators, and intrinsically disordered region (IDR) coordinates.

- `sequence_prediction_filtered.xlsx` — Single-sheet table (`sheet1`, 48,505 rows × 23 columns). Columns: unnamed UniProt accession column (`<col1>`), `Organism`, `Sequence`, raw predictor scores (`catGRANULE`, `PLAAC`, `PScore`, `SaPS-8fea`, `PdPS-8fea`, `SaPS-10fea`, `PdPS-10fea`), their rank counterparts (`PScore_rnk`, `catGRANULE_rnk`, `PLAAC_rnk`, `SaPS-8fea_rnk`, `PdPS-8fea_rnk`, `SaPS-10fea_rnk`, `PdPS-10fea_rnk`), and binary class flags (`SaPS`, `hSaPS`, `PdPS`, `hPdPS`, `NoPS`, `hNoPS`).
- `idr_ranges.xlsx` — Single-sheet table (`sheet1`, 55,057 rows × 3 columns) giving 1-indexed inclusive IDR residue coordinates: `UniProt`, `start`, `end`.
