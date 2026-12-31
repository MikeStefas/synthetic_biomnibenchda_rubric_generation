# Task: Dendritic Cell Biomarkers of Survival Under CD40 Agonist Therapy

## Question

In patients receiving sotigalimab (CD40 agonist) plus chemotherapy, which dendritic cell-related peripheral blood measurements collected at baseline or early on treatment are associated with overall survival beyond 1 year? To complete the mechanistic assessment, integrate these circulating DC frequencies with early on-treatment (`C1D15`) soluble serum DC-maturation proteins (soluble CD83 and soluble ICOSL measured by Olink PEA) and with pre-treatment tumor-infiltrating Ki-67− conventional and regulatory CD4 T cell counts from multiplex immunofluorescence alongside Th1/IFN-γ response signatures from baseline liver-biopsy RNA-seq.

## Data Files

Randomized phase-2 PRINCE trial biomarker dataset (Padrón et al., 2022, Nature Medicine; PICI0002) covering 108 metastatic pancreatic cancer patients across nivolumab + chemo (`A1`), sotigalimab (APX005M, CD40 agonist) + chemo (`B2`), and combination (`C2`) arms.

- `PICI0002_ph2_clinical.csv` — Clinical trial table (108 rows × 29 columns). Key columns include `Deidentified.ID`, demographics (`Age`, `Sex`, `Race`, `Ethnicity`), randomization and treatment exposure (`Arm`, `Arm Description`, `Actual Arm`, `Phase`, `Participant Dosed`, `Received APX005M`, `Received Nivolumab`, `DLT Evaluable`, `Efficacy Population Flag`), disease characteristics (`Cancer Type`, `Cancer Location`, `Stage at Initial Diagnosis`, `Stage at Enrollment`, `Prior Cancer Surgery`, `Prior Radiation`, `Prior Chemo`, `ECOG at Screening`, `Tobacco History`), and survival/response outcomes (`clinical.observation.os`, `clinical.observation.os.event`, `clinical.observation.pfs`, `clinical.observation.pfs.event`, `Best Overall Response`). Note that two patients randomized to `B2` did not receive APX005M (`Received APX005M == 'N'`).
- `NatureMed_CyTOF_metadata.csv` — Per-sample CyTOF metadata (509 rows × 4 columns): `Deidentified.ID`, `sample.id`, `ms` (`'Blood: CyTOF %leuk'` or `'Blood: CyTOF %par'`), and `timepoint.id` (`'C1D1'`, `'C1D15'`, `'C2D1'`, `'C4D1'`).
- `NatureMed_CyTOF_select_cell_populations.csv` — Gated CyTOF cell-population frequencies (1,633 rows × 3 columns): `sample.id`, `value` (population frequency), and `paper.name` (population label such as DC subsets or T cell subsets).
