# Task: Insulin Resistance Interaction with Preload Mitigators of Rice Glycemic Response

## Question

Using the continuous glucose monitoring (CGM) mitigator challenge records and baseline metabolic metadata, estimate the interaction effect size between baseline insulin resistance status and preload type (`Protein` versus `Fiber` consumed prior to `Rice`) on the magnitude of postprandial peak glucose reduction relative to rice alone. Fit the interaction model separately within the `Black or African American` and `White` `Ethnicity` subgroups to quantify whether the insulin-resistance × preload interaction differs by ancestry, reporting subgroup-specific interaction estimates, uncertainty, and statistical significance.

## Data Files

Multi-omics cohort from a standardized carbohydrate-meal and mitigator CGM study (74 participants in clinical metadata) linking postprandial glycemic responses to baseline metabolic traits and plasma proteomics.

- `data_cgm.csv` — Continuous glucose monitor traces (23,520 rows × 7 columns). Columns: `glucose`, `subject`, `foods`, `mitigator` (`Fat`, `Fiber`, `Protein`), `food` (`Beans`, `Berries`, `Bread`, `Glucose`, `Grapes`, `Pasta`, `Potatoes`, `Quinoa`, `Rice`), `rep` (`1`–`5`), `mins_since_start`.
- `data_meta.csv` — Participant clinical and metabolic metadata (74 rows × 19 columns). Columns: `id`, `HbA1c`, `fasting glucose`, `fasting insulin`, `BMI`, `Systolic bp`, `Diastolic bp`, `Total cholesterol`, `LDL`, `HDL`, `Sex` (`Female`, `Male`, `NA`), `Ethnicity` (`Asian`, `Hispanic or Latino`, `NA`, `White`), `Free fatty acids`, `age`, `DI`, `SSPG`, `IE`, `Hepatic IR`, `OGTT120`.
- `data_olink.csv` — Olink Explore HT plasma proteomics (29,400 rows × 20 columns). Key columns: `SampleID`, `OlinkID`, `UniProt`, `Assay`, `MissingFreq`, `Panel` (`Cardiometabolic`, `Inflammation`, `Neurology`, `Oncology`), `QC_Warning` (`PASS`, `WARN`), `LOD`, `NPX`, `Normalization` (`Intensity`, `Plate control`), `Assay_Warning` (`PASS`, `WARN`), `PlateID`, `SampleType` (`plasma`), `SampleQC` (`PASS`, `WARN`).
