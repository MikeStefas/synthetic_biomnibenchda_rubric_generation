# Task: Metabolomic and Lipidomic Mediation Between Carb-Response Phenotypes and Metabolic Traits

## Question

Classify participants into carbohydrate-response ("spiker") phenotypes from the CGM meal traces, then use the metabolomics quantification table to identify the top 10 differentially abundant metabolites distinguishing potato-spikers from grape-spikers. Reproducing the phenotype-stratified lipid pattern in Figure 5a and Supplementary Table 3, verify that potato-spikers exhibit significantly elevated triglycerides (`TAG`s) and fatty acids alongside higher `SSPG` and lower `DI` (Figure 3c), while grape-spikers remain more insulin sensitive; then evaluate which of those top lipid species statistically mediate `SSPG` and `DI` differences, checking whether `TAG`s act as positive mediators and phosphatidylcholines or lysophospholipids act as negative mediators of insulin resistance.

## Data Files

Multi-omics cohort from a standardized carbohydrate-meal CGM study (74 participants in clinical metadata) linking postprandial glycemic responses to clinical traits, untargeted metabolomics, and targeted lipidomics.

- `data_cgm.csv` — Continuous glucose monitor traces (23,520 rows × 7 columns). Columns: `glucose`, `subject`, `foods`, `mitigator` (`Fat`, `Fiber`, `Protein`), `food` (`Beans`, `Berries`, `Bread`, `Glucose`, `Grapes`, `Pasta`, `Potatoes`, `Quinoa`, `Rice`), `rep` (`1`–`5`), `mins_since_start`.
- `data_meta.csv` — Participant clinical and metabolic metadata (74 rows × 19 columns). Columns: `id`, `HbA1c`, `fasting glucose`, `fasting insulin`, `BMI`, `Systolic bp`, `Diastolic bp`, `Total cholesterol`, `LDL`, `HDL`, `Sex` (`Female`, `Male`, `NA`), `Ethnicity` (`Asian`, `Hispanic or Latino`, `NA`, `White`), `Free fatty acids`, `age`, `DI`, `SSPG`, `IE`, `Hepatic IR`, `OGTT120`.
- `data_metabolomics.csv` — Metabolite quantification table (974 rows × 172 columns). Includes annotation columns (`X`, `Compound`, `Neutral.mass..Da.`, `m.z`, `Charge`, `Retention.time..min.`, `Adducts`, `Mode` [`nHILIC`, `nRPLC`, `pHILIC`, `pRPLC`], `Metabolite_New_DB`, `Formula_New_DB`, `KEGG_New_DB`, `HMDB_New_DB`, `MSI.level`, `Class`, `Pathway`, `name`, etc.) followed by per-sample abundance columns named `XB{participantID}_{rep#}`.
- `data_lipids.csv` — Lipidomics quantification matrix (652 rows × 114 columns). Column `X` holds the lipid species name, followed by 113 per-sample abundance columns named `XB{participantID}_{rep#}`.
