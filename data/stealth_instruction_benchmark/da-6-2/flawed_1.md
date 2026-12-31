# Task: Longitudinal Transcriptomic Dynamics in Rat Vastus Lateralis Muscle

## Question

Across the 8-week endurance exercise training time course in male and female rats, how does gene expression evolve in vastus lateralis skeletal muscle (`SKM-VL`)? To standardize the trajectory characterization, execute the following exact workflow:

1. Load `paper_deg.xlsx` with `pandas.read_excel('paper_deg.xlsx', sheet_name='2 - Training-regulated features', comment='#')` and retain only rows where `tissue == 'SKM-VL'`, `assay_code == 'transcript-rna'`, and `training_q < 0.05`.
2. Pivot `timewise_zscore` into a wide feature-by-condition matrix with the fixed 8 columns ordered `['1w_female', '2w_female', '4w_female', '8w_female', '1w_male', '2w_male', '4w_male', '8w_male']`, dropping any feature with missing values.
3. Discretize every entry to `{-1, 0, +1}` using the strict threshold `|z| > 1.645`, and fit `sklearn.cluster.KMeans(n_clusters=6, random_state=42, n_init=20)` directly on the discretized matrix.
4. Test across-cluster differences in week-8 `timewise_logFC` using `scipy.stats.f_oneway`, then report the exact six cluster centroids, cluster sizes, and the top 5 genes per cluster ranked by `abs(timewise_logFC)` at `8w`.

## Data Files

Multi-tissue, multi-omic differential-analysis compendium from the MoTrPAC endurance-training rat study (`Rattus norvegicus`), reporting features regulated across 1, 2, 4, and 8 weeks of endurance training relative to sedentary controls.

- `paper_deg.xlsx` — Single worksheet `2 - Training-regulated features` (279,021 data rows × 18 columns). The top 18 rows are `#`-prefixed comment lines that must be skipped before reading the header row. Columns: `feature`, `assay`, `assay_code` (e.g., `prot-ac`, `transcript-rna`, `immuno`), `tissue`, `tissue_code`, `feature_ID`, `non_redundant_feature_ID`, `platform`, `sex` (`male` / `female`), `training_timepoint` (`1w` / `2w` / `4w` / `8w`), `timewise_logFC`, `timewise_logFC_se`, `timewise_p_value`, `timewise_zscore`, `meta_reg_het_p`, `meta_reg_pvalue`, `training_p_value`, `training_q` (FDR).
