# Task: Cross-Organ Coordination of Molecular Exercise Responses

## Question

To what extent does 8-week endurance exercise training induce coordinated molecular adaptations across distinct organs? Focusing on the six deeply profiled tissues, reproduce the multi-tissue sharing analysis of Figure 2 by confirming that roughly 67% of mapped training-responsive genes are tissue-specific, that lung and subcutaneous white adipose tissue share the largest uniquely overlapping gene set (n = 249, enriched in immune pathways), that heart and gastrocnemius form the second-largest shared pair (including mitochondrial fusion genes `Opa1` and `Mfn1`), and that 22 genes—notably heat shock proteins (`HSPA1B`, `HSP90AA1`) and kininogenases (`KNG1`, `KNG2`)—are training-regulated across all six organs.

## Data Files

Multi-tissue, multi-omic differential-analysis compendium from the MoTrPAC endurance-training rat study (`Rattus norvegicus`), reporting features regulated across 1, 2, 4, and 8 weeks of endurance training relative to sedentary controls.

- `paper_deg.xlsx` — Single worksheet `2 - Training-regulated features` (279,021 data rows × 18 columns). The top 18 rows are `#`-prefixed comment lines that must be skipped before reading the header row. Columns: `feature`, `assay`, `assay_code` (e.g., `prot-ac`, `transcript-rna`, `immuno`), `tissue`, `tissue_code`, `feature_ID`, `non_redundant_feature_ID`, `platform`, `sex` (`male` / `female`), `training_timepoint` (`1w` / `2w` / `4w` / `8w`), `timewise_logFC`, `timewise_logFC_se`, `timewise_p_value`, `timewise_zscore`, `meta_reg_het_p`, `meta_reg_pvalue`, `training_p_value`, `training_q` (FDR).
