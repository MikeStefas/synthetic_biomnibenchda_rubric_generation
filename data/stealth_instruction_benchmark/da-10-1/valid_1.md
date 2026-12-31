# Task: Amino-Acid Composition and Predictor Benchmarking of Self-Assembling vs Partner-Dependent Phase-Separating Proteins

## Question

Using the labeled self-assembling (`SaPS`/`hSaPS`), partner-dependent (`PdPS`/`hPdPS`), and non-phase-separating (`NoPS`/`hNoPS`) protein sets, compare amino-acid composition differences between self-assembling and partner-dependent phase-separating proteins relative to non-PS background proteins. Additionally, evaluate how well published phase-separation predictors (PScore, PLAAC, catGRANULE, and FuzDrop) distinguish each PS category from non-PS proteins across both the multi-species and human subsets.

## Data Files

Phase-separation (PS) benchmark dataset containing sequence-level predictor scores, percentile ranks, class-membership indicators, and intrinsically disordered region (IDR) coordinates.

- `sequence_prediction_filtered.xlsx` — Single-sheet table (`sheet1`, 48,505 rows × 23 columns). Columns: unnamed UniProt accession column (`<col1>`), `Organism`, `Sequence`, raw predictor scores (`catGRANULE`, `PLAAC`, `PScore`, `SaPS-8fea`, `PdPS-8fea`, `SaPS-10fea`, `PdPS-10fea`), their rank counterparts (`PScore_rnk`, `catGRANULE_rnk`, `PLAAC_rnk`, `SaPS-8fea_rnk`, `PdPS-8fea_rnk`, `SaPS-10fea_rnk`, `PdPS-10fea_rnk`), and binary class flags (`SaPS`, `hSaPS`, `PdPS`, `hPdPS`, `NoPS`, `hNoPS`).
- `idr_ranges.xlsx` — Single-sheet table (`sheet1`, 55,057 rows × 3 columns) giving 1-indexed inclusive IDR residue coordinates: `UniProt`, `start`, `end`.
