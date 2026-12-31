# Task: Consistency of Feminizing GAHT Proteome Changes With Menopause and Menopausal Hormone Therapy

## Question

Are plasma protein alterations induced by 6 months of feminizing gender-affirming hormone therapy (GAHT) consistent with proteomic changes observed during menopause and menopausal hormone therapy (MHT) in cisgender women? Assess enrichment, directional concordance, and notable discordant proteins across both CPA and SPIRO regimens, and place these shifts in the context of hysterectomy, oophorectomy, and circulating estradiol/testosterone associations.

## Data Files

Plasma Olink Explore HT proteomics study of feminizing GAHT covering CPA and SPIRO regimens profiled at baseline and 6 months, alongside UK Biobank sex-related phenotype association tables. Each supplementary CSV places a descriptive model title on row 1; the actual column headers appear on row 2.

- `41591_2025_4023_MOESM2_ESM(Supplementary Table 1).csv` (5,281 data rows x 7 columns) — Supplementary Table 1 reporting pre-computed per-protein mixed-linear-model associations for CPA-GAHT (`n_CPA = 20`) and SPIRO-GAHT (`n_SPIRO = 20`) comparing baseline versus 6 months (random intercept per participant, adjusted for age and baseline BMI). Row 1 title: `*Model: CPA-GAHT baseline vs 6-months and SPIRO-GAHT baseline vs 6-months`.
- `41591_2025_4023_MOESM2_ESM(Supplementary Table 7).csv` (2,924 data rows x 22 columns) — Supplementary Table 7 reporting pre-computed mixed-linear-model associations with MHT use, menopause, hysterectomy, oophorectomy, and natural-log-transformed estradiol and testosterone (adjusted for age and baseline BMI), including an integer-coded `GAHT_proteins` indicator (`0` = neither, `1` = CPA only, `2` = SPIRO only, `3` = both regimens). Row 1 title: `*Model: MHT, Menopause, Hysterectomy, Oophorectomy, and sex hormones associated Olink proteins`.
