# Task: Cross-Platform Correlations Between Circulating Immune Cells and Serum Proteins

## Question

To evaluate concordance across orthogonal blood biomarker platforms and reproduce the integrated correlation network shown in Extended Data Fig. 3i, test whether circulating immune-cell frequencies correlate with serum protein levels at cycle 2 day 1 (`C2D1`). In particular, verify that CXCL9, CXCL10, and soluble PD-1 (sPD-1) correlate positively with activated, proliferating T cell populations across treatment arms, and that on-treatment increases in CD38+ non-naive CD8 T cells track with sPD-1 and CXCL9 primarily in the nivolumab-containing arms.

## Data Files

Randomized phase-2 PRINCE trial biomarker dataset (Padrón et al., 2022, Nature Medicine; PICI0002) covering 108 metastatic pancreatic cancer patients across nivolumab + chemo (`A1`), sotigalimab (APX005M, CD40 agonist) + chemo (`B2`), and combination (`C2`) arms.

- `PICI0002_ph2_clinical.csv` — Clinical trial table (108 rows × 29 columns). Key columns include `Deidentified.ID`, demographics (`Age`, `Sex`, `Race`, `Ethnicity`), randomization and treatment exposure (`Arm`, `Arm Description`, `Actual Arm`, `Phase`, `Participant Dosed`, `Received APX005M`, `Received Nivolumab`, `DLT Evaluable`, `Efficacy Population Flag`), disease characteristics (`Cancer Type`, `Cancer Location`, `Stage at Initial Diagnosis`, `Stage at Enrollment`, `Prior Cancer Surgery`, `Prior Radiation`, `Prior Chemo`, `ECOG at Screening`, `Tobacco History`), and outcomes (`clinical.observation.os`, `clinical.observation.os.event`, `clinical.observation.pfs`, `clinical.observation.pfs.event`, `Best Overall Response`).
- `NatureMed_CyTOF_metadata.csv` — Per-sample CyTOF metadata (509 rows × 4 columns): `Deidentified.ID`, `sample.id`, `ms` (`'Blood: CyTOF %leuk'` or `'Blood: CyTOF %par'`), and `timepoint.id` (`'C1D1'`, `'C1D15'`, `'C2D1'`, `'C4D1'`).
- `NatureMed_CyTOF_select_MSI.csv` — Median signal-intensity values for selected epitopes (513 rows × 4 columns): `sample.id`, `value`, `epitope.id` (`'CD38'`, `'CTLA4'`, `'DRA'`, `'HAVR2'`, `'ITAX'`, `'KI67'`, `'PDCD1'`, `'TBX21'`, `'TNR5'`), and `paper.name` (`'CCR7+ CD11b+ CD27- B cells'`).
- `NatureMed_CyTOF_select_cell_populations.csv` — Gated CyTOF cell-population frequencies (1,633 rows × 3 columns): `sample.id`, `value`, and `paper.name`.
- `NatureMed_Olink_metadata.csv` — Per-sample Olink proteomics metadata (423 rows × 4 columns): `Deidentified.ID`, `sample.id`, `ms` (`'Blood: Olink'`), and `timepoint.id` (`'C1D1'`, `'C1D15'`, `'C2D1'`, `'C3D1'`, `'C4D1'`).
- `NatureMed_Olink_select_proteins.csv` — Olink serum protein measurements (4,597 rows × 3 columns): `sample.id`, `value` (NPX), and `paper.name` (protein label).
