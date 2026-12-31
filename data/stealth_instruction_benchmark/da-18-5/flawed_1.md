# Task: MAPK Pathway Alteration Frequency and Clinical Impact in Post-Hormonal Therapy HR+/HER2- Breast Cancer

## Question

To assess activation of the MAPK signaling axis as a potential mechanism of endocrine resistance, what is the cumulative frequency of MAPK pathway alterations in post-hormonal therapy HR+/HER2- breast tumors, and how do these alterations affect subsequent treatment outcomes and clonal evolution?

Specifically, (1) compare progression-free survival (PFS) using Cox proportional hazards regression between MAPK-altered and pan-wild-type metastatic HR+/HER2- patients across aromatase inhibitor (AI), selective ER modulator (SERM), and selective ER degrader (SERD) regimens administered after biopsy, and (2) use matched pre-treatment primary and post-progression whole-exome sequencing pairs together with circulating tumor cell-free DNA (cfDNA) profiles to estimate the fraction of downstream MAPK mutations (`NF1`, `KRAS`, `MAP2K1`, `BRAF`) that were acquired de novo versus pre-existing subclonally prior to endocrine therapy.

## Data Files

Targeted-panel (MSK-IMPACT) somatic profiling dataset of primary and metastatic breast cancers formatted as cBioPortal tables.

- `data_clinical_sample.txt` — Sample-level clinical annotation table (1,918 rows x 35 columns; **rows 1–4 are `#`-prefixed cBioPortal metadata lines, with actual column headers on row 5**). Key columns include `PATIENT_ID`, `SAMPLE_ID` (e.g., `P-0000004-T01-IM3`), `SAMPLE_TYPE` (`Primary`, `Metastasis`), `SAMPLE_SITE`, `PRIOR_BREAST_PRIMARY`, `TUMOR_TISSUE_ORIGIN`, `TUMOR_SAMPLE_HISTOLOGY`, `OVERALL_TUMOR_GRADE`, `STAGE_AT_DIAGNOSIS`, primary-tumor receptor fields (`RECEPTOR_STATUS_PRIMARY`, `ER_STATUS_PRIMARY`, `ER_PCT_PRIMARY`, `PR_STATUS_PRIMARY`, `PR_PCT_PRIMARY`, `HER2_IHC_PRIMARY`, `HER2_IHC_VALUE_PRIMARY`, `HER2_FISH_STATUS`, `HER2_FISH_RATIO_PRIMARY`), sequenced-sample receptor fields (`HR_STATUS`, `ER_STATUS`, `PR_STATUS`, `OVERALL_HER2_STATUS`, `HER2_IHC_STATUS`, `HER2_IHC_SCORE`, `HER2_FISH`, `HER2_FISH_RATIO`), `ONCOTREE_CODE`, `CANCER_TYPE_DETAILED`, `SOMATIC_STATUS`, and `TMB_NONSYNONYMOUS`.
- `data_cna.txt` — Discrete gene-by-sample copy-number alteration matrix (474 genes x 1,919 columns; row identifier `Hugo_Symbol`, remaining columns keyed by `SAMPLE_ID`). Values follow standard cBioPortal discrete coding (`-2` = deep deletion, `-1` = shallow deletion, `0` = neutral, `1` = gain, `2` = amplification).
- `data_mutations.txt` — Somatic mutation table in MAF format (9,314 rows x 45 columns; GRCh37, `Center='MSKCC'`, `Score='MSK-IMPACT'`). Key columns include `Hugo_Symbol`, `Chromosome`, `Start_Position`, `End_Position`, `Consequence`, `Variant_Classification`, `Variant_Type`, `Reference_Allele`, `Tumor_Seq_Allele2`, `Tumor_Sample_Barcode`, `Mutation_Status`, `HGVSc`, `HGVSp`, `HGVSp_Short`, `Protein_position`, `Hotspot`, and read-count fields (`t_ref_count`, `t_alt_count`, `n_ref_count`, `n_alt_count`).
