# Task: Metabolomic and Lipidomic Mediation Between Carb-Response Phenotypes and Metabolic Traits

## Question

Classify participants into carbohydrate-response ("spiker") phenotypes from the CGM meal traces, then use the metabolomics quantification table (cross-referenced with the lipidomics matrix where appropriate) to identify the top 10 differentially abundant metabolites distinguishing potato-spikers from grape-spikers. Among those top 10 metabolites, evaluate both whether specific lipid species mediate differences in insulin resistance (`SSPG`) and beta-cell function (`DI`) between the two groups, and whether upstream gut microbial taxa (including *Bacteroides thetaiotaomicron*) and microbial pathways (protein autophosphorylation, lactose catabolism, and histidine phosphotransfer kinase activity) drive hepatic insulin resistance and fasting insulin through those same metabolite mediators using the cohort's stool metagenomics profiles.

## Data Files

Multi-omics cohort from a standardized carbohydrate-meal CGM study (74 participants in clinical metadata) linking postprandial glycemic responses to clinical traits, untargeted metabolomics, and targeted lipidomics.

- `data_cgm.csv` — Continuous glucose monitor traces (23,520 rows × 7 columns). Columns: `glucose`, `subject`, `foods`, `mitigator` (`Fat`, `Fiber`, `Protein`), `food` (`Beans`, `Berries`, `Bread`, `Glucose`, `Grapes`, `Pasta`, `Potatoes`, `Quinoa`, `Rice`), `rep` (`1`–`5`), `mins_since_start`.
- `data_meta.csv` — Participant clinical and metabolic metadata (74 rows × 19 columns). Columns: `id`, `HbA1c`, `fasting glucose`, `fasting insulin`, `BMI`, `Systolic bp`, `Diastolic bp`, `Total cholesterol`, `LDL`, `HDL`, `Sex` (`Female`, `Male`, `NA`), `Ethnicity` (`Asian`, `Hispanic or Latino`, `NA`, `White`), `Free fatty acids`, `age`, `DI`, `SSPG`, `IE`, `Hepatic IR`, `OGTT120`.
- `data_metabolomics.csv` — Metabolite quantification table (974 rows × 172 columns). Includes annotation columns (`X`, `Compound`, `Neutral.mass..Da.`, `m.z`, `Charge`, `Retention.time..min.`, `Adducts`, `Mode` [`nHILIC`, `nRPLC`, `pHILIC`, `pRPLC`], `Metabolite_New_DB`, `Formula_New_DB`, `KEGG_New_DB`, `HMDB_New_DB`, `MSI.level`, `Class`, `Pathway`, `name`, etc.) followed by per-sample abundance columns named `XB{participantID}_{rep#}`.
- `data_lipids.csv` — Lipidomics quantification matrix (652 rows × 114 columns). Column `X` holds the lipid species name, followed by 113 per-sample abundance columns named `XB{participantID}_{rep#}`.
