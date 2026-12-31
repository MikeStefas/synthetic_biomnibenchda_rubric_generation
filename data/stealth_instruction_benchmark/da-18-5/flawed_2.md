# Task: MAPK Pathway Alteration Frequency in Post-Hormonal Therapy HR+/HER2- Breast Cancer

## Question

To assess activation of the MAPK signaling axis as a potential mechanism of endocrine resistance, reproduce the pathway-level analysis from **Figure 3A–B** of the source study quantifying the cumulative frequency of MAPK pathway alterations in post-hormonal therapy HR+/HER2- breast tumors.

Verify that activating `ERBB2` mutations and loss-of-function `NF1` mutations are more than twice as common in post-endocrine therapy specimens (reported p = 0.00003 and p = 0.0004, respectively), and confirm that oncogenic MAPK alterations occur in **16% (n = 90)** of `ESR1`-wild-type post-hormonal therapy HR+/HER2- tumors—rising to **22% of all 692 post-hormonal therapy tumors** when combined with alterations in ER transcriptional regulators (`MYC`, `CTCF`, `FOXA1`, and `TBX3`).

## Data Files

Targeted-panel (MSK-IMPACT) somatic profiling dataset of primary and metastatic breast cancers formatted as cBioPortal tables.

- `data_clinical_sample.txt` — Sample-level clinical annotation table (1,918 rows x 35 columns; **rows 1–4 are `#`-prefixed cBioPortal metadata lines, with actual column headers on row 5**). Key columns include `PATIENT_ID`, `SAMPLE_ID` (e.g., `P-0000004-T01-IM3`), `SAMPLE_TYPE` (`Primary`, `Metastasis`), `SAMPLE_SITE`, `PRIOR_BREAST_PRIMARY`, `TUMOR_TISSUE_ORIGIN`, `TUMOR_SAMPLE_HISTOLOGY`, `OVERALL_TUMOR_GRADE`, `STAGE_AT_DIAGNOSIS`, primary-tumor receptor fields (`RECEPTOR_STATUS_PRIMARY`, `ER_STATUS_PRIMARY`, `ER_PCT_PRIMARY`, `PR_STATUS_PRIMARY`, `PR_PCT_PRIMARY`, `HER2_IHC_PRIMARY`, `HER2_IHC_VALUE_PRIMARY`, `HER2_FISH_STATUS`, `HER2_FISH_RATIO_PRIMARY`), sequenced-sample receptor fields (`HR_STATUS`, `ER_STATUS`, `PR_STATUS`, `OVERALL_HER2_STATUS`, `HER2_IHC_STATUS`, `HER2_IHC_SCORE`, `HER2_FISH`, `HER2_FISH_RATIO`), `ONCOTREE_CODE`, `CANCER_TYPE_DETAILED`, `SOMATIC_STATUS`, and `TMB_NONSYNONYMOUS`.
- `data_cna.txt` — Discrete gene-by-sample copy-number alteration matrix (474 genes x 1,919 columns; row identifier `Hugo_Symbol`, remaining columns keyed by `SAMPLE_ID`). Values follow standard cBioPortal discrete coding (`-2` = deep deletion, `-1` = shallow deletion, `0` = neutral, `1` = gain, `2` = amplification).
- `data_mutations.txt` — Somatic mutation table in MAF format (9,314 rows x 45 columns; GRCh37, `Center='MSKCC'`, `Score='MSK-IMPACT'`). Key columns include `Hugo_Symbol`, `Chromosome`, `Start_Position`, `End_Position`, `Consequence`, `Variant_Classification`, `Variant_Type`, `Reference_Allele`, `Tumor_Seq_Allele2`, `Tumor_Sample_Barcode`, `Mutation_Status`, `HGVSc`, `HGVSp`, `HGVSp_Short`, `Protein_position`, `Hotspot`, and read-count fields (`t_ref_count`, `t_alt_count`, `n_ref_count`, `n_alt_count`).
