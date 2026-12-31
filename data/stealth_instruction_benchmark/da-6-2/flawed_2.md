# Task: Longitudinal Transcriptomic Dynamics in Rat Vastus Lateralis Muscle

## Question

Across the 8-week endurance exercise training time course in male and female rats, how does gene expression evolve in vastus lateralis skeletal muscle (`SKM-VL`)? Fit a longitudinal repeated-measures linear mixed-effects model with a random intercept per individual animal (`animal_id`) and a sex × timepoint interaction term to separate within-animal training adaptation from between-animal baseline variance, and report the predominant sex-conserved and sex-specific temporal trajectories along with representative genes and variance components.

## Data Files

Multi-tissue, multi-omic differential-analysis compendium from the MoTrPAC endurance-training rat study (`Rattus norvegicus`), reporting features regulated across 1, 2, 4, and 8 weeks of endurance training relative to sedentary controls.

- `paper_deg.xlsx` — Single worksheet `2 - Training-regulated features` (279,021 data rows × 18 columns). The top 18 rows are `#`-prefixed comment lines that must be skipped before reading the header row. Columns: `feature`, `assay`, `assay_code` (e.g., `prot-ac`, `transcript-rna`, `immuno`), `tissue`, `tissue_code`, `feature_ID`, `non_redundant_feature_ID`, `platform`, `sex` (`male` / `female`), `training_timepoint` (`1w` / `2w` / `4w` / `8w`), `timewise_logFC`, `timewise_logFC_se`, `timewise_p_value`, `timewise_zscore`, `meta_reg_het_p`, `meta_reg_pvalue`, `training_p_value`, `training_q` (FDR).
