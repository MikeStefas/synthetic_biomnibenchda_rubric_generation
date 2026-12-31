# Task: Convergence Between Feminizing GAHT Proteome Shifts and Population Sex-Associated Proteins

## Question

To what extent do plasma proteins altered by 6 months of feminizing gender-affirming hormone therapy (GAHT) overlap with sex-associated proteins identified in the general adult population? Compare the degree of overlap and directional concordance for both CPA and SPIRO regimens, and contrast sex-associated enrichment against age- and BMI-associated protein signatures.

## Data Files

Plasma Olink Explore HT proteomics study of feminizing GAHT covering CPA and SPIRO regimens profiled at baseline and 6 months, paired with population-scale UK Biobank proteomics statistics. Each supplementary CSV places a descriptive model title on row 1; the actual column headers appear on row 2.

- `41591_2025_4023_MOESM2_ESM(Supplementary Table 1).csv` (5,281 data rows x 7 columns) — Supplementary Table 1 reporting pre-computed per-protein mixed-linear-model associations for CPA-GAHT (`n_CPA = 20`) and SPIRO-GAHT (`n_SPIRO = 20`) comparing baseline versus 6 months (random intercept per participant, adjusted for age and baseline BMI). Row 1 title: `*Model: CPA-GAHT baseline vs 6-months and SPIRO-GAHT baseline vs 6-months`.
- `41591_2025_4023_MOESM2_ESM(Supplementary Table 5).csv` (2,713 data rows x 17 columns) — Supplementary Table 5 reporting age, BMI, and sex association statistics from Sun et al. (Nature 2023) joined to CPA-GAHT and SPIRO-GAHT estimates for proteins measured on both Olink platforms, including a categorical `GAHT_effect` regimen column encoded as `"CPA"`, `"SPIRO"`, `"Both"`, or `"None"`. Row 1 title: `*Age, BMI and Sex statistics are from Sun et al. Nature 2023`.
