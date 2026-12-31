# Task: Longitudinal Plasma Proteome Remodeling Under CPA vs. SPIRO Feminizing GAHT

## Question

Which circulating plasma proteins undergo statistically significant changes between baseline and 6 months of feminizing gender-affirming hormone therapy (GAHT), and how do the magnitude, direction, and identity of those proteomic shifts compare between cyproterone acetate (CPA) and spironolactone (SPIRO) antiandrogen regimens? Evaluate both shared and regimen-specific longitudinal effects after appropriate sample and assay quality control.

## Data Files

Plasma Olink Explore HT proteomics dataset covering transgender individuals undergoing feminizing GAHT with either CPA or SPIRO (profiled at baseline and 6 months), alongside longitudinal control and pregnancy comparator arms.

- `Olink_CPA_SPIRO_GAHT_and_pregnancy.npx.csv` (666,660 data rows x 22 columns) — Long-format Olink Explore HT NPX table (log2-scale relative protein quantification). Key columns: `SampleID`, `SampleType` (`SAMPLE`, `NEGATIVE_CONTROL`, `PLATE_CONTROL`, `SAMPLE_CONTROL`), `WellID`, `PlateID` (`plate1`), `DataAnalysisRefID`, `OlinkID`, `UniProt`, `Assay` (protein symbol), `AssayType` (`assay`), `Panel` (`Explore_HT`), `Block` (`1`–`8`), `Count`, `ExtNPX`, `NPX`, `Normalization` (`Plate control`), `PCNormalizedNPX`, `AssayQC` (`PASS`, `WARN`), `SampleQC` (`PASS`, `FAIL`), `ExploreVersion` (`6.7.2`), `Group_Name1` (`CONTROL`, `NA`, `NEGATIVE_CONTROL`, `PLATE_CONTROL`, `spironolactone_0m`, `spironolactone_6m`), `LOD`, `MissingFreq`.
- `GAHT_pregnancy_metadata_SDRF.tsv` (103 data rows x 7 columns) — Tab-delimited SDRF phenotype manifest. Key columns: `source name` (matches `SampleID` in the NPX table), `characteristics[organism]` (`homo sapiens`), `characteristics[phenotype]` (`CPA_GAHT_baseline`, `CPA_GAHT_6_months`, `SPIRO_GAHT_baseline`, `SPIRO_GAHT_6_months`, `control_female_baseline`, `control_female_15_months`, `control_male_baseline`, `control_male_6_months`, `pregnancy_trimester_1`, `pregnancy_trimester_3`), `assay name` (`run 1`, `run 2`), `comment[label]` (`label free`), `comment[data file]`, and `factor value[phenotype]`. Note that `Group_Name1` in the NPX table does not distinguish CPA arms, so regimen and timepoint assignments should be joined from the SDRF file.
