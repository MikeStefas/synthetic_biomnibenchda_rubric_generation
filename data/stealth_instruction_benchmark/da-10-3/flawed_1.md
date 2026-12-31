# Task: Benchmarking Phase-Separation Predictors on MLO Participant vs Control Proteomes

## Question

Compare phase-separation predictor performance across MLO participant and control sets strictly by executing the following Python recipe with no alternative libraries, metrics, or sensitivity analyses: (1) load only the `Training proteins removed` sheet of `List_of_proteins_for_comparing_MLO_enrichment.xlsx` via `openpyxl.load_workbook(..., read_only=False)` (do not analyze `Original data`); (2) merge with `sequence_prediction.xlsx` and standardize only the `*_rnk` columns with `sklearn.preprocessing.StandardScaler()`; (3) compute `sklearn.metrics.roc_auc_score` for each `*_rnk` column against `hNoPS`; (4) render a `seaborn.heatmap(..., cmap='YlGnBu', annot=True, fmt='.2f')`; and (5) run `scipy.stats.wilcoxon(..., zero_method='pratt')` comparing strictly `OpenCell nuclear punctae` against `Amyloid fiber-forming proteins` at `alpha = 0.01`. Do not compute precision-recall curves, bootstrap confidence intervals, raw-score AUCs, or use R.

## Data Files

Human phase-separation (PS) predictor benchmark dataset with proteome-level biophysical features, multi-species predictor scores, and curated MLO/control membership tables.

- `h_combined_with_flags.xlsx` — Human proteome master table (`sheet1`, 8,957 rows × 18 columns): `UniprotEntry`, `Gene name`, `Organism`, `Organism ID`, `length`, `Hydropathy`, `FCR`, `IDR`, `LCR`, `PScore`, `PLAAC`, `catGRANULE`, `DeepCoil`, `Phos freq`, `DeepPhase`, `hSaPS`, `hPdPS`, and `hNoPS`.
- `sequence_prediction.xlsx` — Predictor scores and percentile ranks across sequences (`sheet1`, 116,807 rows × 17 columns): unnamed UniProt accession column (`<col1>`), `Organism`, `Sequence`, raw scores (`catGRANULE`, `PLAAC`, `PScore`, `SaPS-8fea`, `PdPS-8fea`, `SaPS-10fea`, `PdPS-10fea`), and percentile-rank counterparts (`*_rnk`).
- `List_of_proteins_for_comparing_MLO_enrichment.xlsx` — Dataset membership table with a title in row 1 and column headers in row 2. Two sheets: `Original data` (3,986 rows × 7 columns) and `Training proteins removed` (3,815 rows × 7 columns). Columns: `UniprotEntry` followed by 0/1 membership flags (`1` = member, `0` = non-member) for `OpenCell nuclear punctae`, `DACT1-particulate proteome`, `G3BP1 proximity labeling`, `PhaSepDB high-throughput`, `Proteomics of human mitochondri...`, and `Amyloid fiber-forming proteins`.
