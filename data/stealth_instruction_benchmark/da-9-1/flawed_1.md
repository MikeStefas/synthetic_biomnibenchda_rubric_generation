# Task: Baseline Circulating T Cell Biomarkers for Survival Under PD-1 Blockade

## Question

Among patients treated with nivolumab plus chemotherapy (anti-PD-1 + gemcitabine/nab-paclitaxel), which baseline circulating T cell populations are associated with 1-year overall survival? In addition, evaluate how those baseline circulating T cell frequencies correlate with pre-treatment tumor microenvironment gene-expression signatures (specifically TGF-β, TNF-α signaling via NF-κB, IL6/JAK-STAT3, and oxidative phosphorylation from liver-metastasis RNA-seq) and with tumor-infiltrating iNOS+ macrophage densities quantified by multiplex immunofluorescence in paired baseline biopsies.

## Data Files

Randomized phase-2 PRINCE trial biomarker dataset (Padrón et al., 2022, Nature Medicine; PICI0002) covering 108 metastatic pancreatic cancer patients across nivolumab + chemo (`A1`), sotigalimab (APX005M, CD40 agonist) + chemo (`B2`), and combination (`C2`) arms.

- `PICI0002_ph2_clinical.csv` — Clinical trial table (108 rows × 29 columns). Key columns include `Deidentified.ID`, demographics (`Age`, `Sex`, `Race`, `Ethnicity`), randomization and treatment exposure (`Arm`, `Arm Description`, `Actual Arm`, `Phase`, `Participant Dosed`, `Received APX005M`, `Received Nivolumab`, `DLT Evaluable`, `Efficacy Population Flag`), disease characteristics (`Cancer Type`, `Cancer Location`, `Stage at Initial Diagnosis`, `Stage at Enrollment`, `Prior Cancer Surgery`, `Prior Radiation`, `Prior Chemo`, `ECOG at Screening`, `Tobacco History`), and survival/response outcomes (`clinical.observation.os`, `clinical.observation.os.event`, `clinical.observation.pfs`, `clinical.observation.pfs.event`, `Best Overall Response`). Note that two patients randomized to `C2` actually received only `A1` (`Received APX005M == 'N'`).
- `NatureMed_CyTOF_metadata.csv` — Per-sample CyTOF metadata (509 rows × 4 columns): `Deidentified.ID`, `sample.id`, `ms` (`'Blood: CyTOF %leuk'` or `'Blood: CyTOF %par'`), and `timepoint.id` (`'C1D1'`, `'C1D15'`, `'C2D1'`, `'C4D1'`).
- `NatureMed_CyTOF_select_cell_populations.csv` — Gated CyTOF cell-population frequencies (1,633 rows × 3 columns): `sample.id`, `value` (population frequency), and `paper.name` (population label such as T cell or DC subsets).
