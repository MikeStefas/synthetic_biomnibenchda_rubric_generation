<!-- TASK_ID: da-13-1 -->

# Task: Plasma Proteome Adaptations During Feminizing GAHT - DA-13-1

## Question

Which plasma proteins are significantly altered after 6 months of feminizing GAHT and do the changes differ between CPA and SPIRO antiandrogen regimens?

## Data Files

Plasma Olink Explore-HT proteomics study of feminizing Gender-Affirming Hormone Therapy (GAHT; Nature Medicine 2025). The cohort covers two antiandrogen regimens — CPA (cyproterone acetate) and SPIRO (spironolactone) — profiled at baseline and at 6 months of GAHT, plus a pregnancy comparator arm. Supplementary tables report pre-computed mixed-linear-model associations for different biological questions (note: each supplementary CSV has a title on row 1 describing its model; the actual column header is on row 2).

- `Olink_CPA_SPIRO_GAHT_and_pregnancy.npx.csv` — Raw Olink Explore HT NPX table in long format. Columns: `SampleID`, `SampleType`, `WellID`, `PlateID`, `DataAnalysisRefID`, `OlinkID`, `UniProt`, `Assay` (protein symbol), `AssayType`, `Panel`, `Block`, `Count`, `ExtNPX`, `NPX` (Normalized Protein eXpression, log2 scale), `Normalization`, `PCNormalizedNPX`, `AssayQC` / `SampleQC` (PASS/WARN/FAIL), `ExploreVersion`, `Group_Name1`, `LOD`, `MissingFreq`.
- `GAHT_pregnancy_metadata_SDRF.tsv` — Sample-level phenotype metadata in SDRF format (103 rows). Columns: `source name` (matches `SampleID` in the NPX file), `characteristics[organism]`, `characteristics[phenotype]` (e.g., `CPA_baseline`, `CPA_6months`, `SPIRO_baseline`, `SPIRO_6months`, `pregnancy_trimester_1/2/3`, `non_pregnant_control`), `assay name`, `comment[label]`, `comment[data file]`, `factor value[phenotype]`.

## Required Outputs

You MUST create the following two output files:

### 1. Analysis Trace (`/app/trace.md`)

Document your complete analysis process in markdown format, following this structure. This trace is evaluated by an expert judge — thoroughness and clarity directly affect your score.

**Required sections (use these as headings in your trace):**

1. **Objective** — Restate the question; define what "success" looks like
2. **Data Sources** — For each file: name, dimensions, key columns, data quality notes
3. **Approach** — Numbered steps, each with: description, key code snippet, quantitative intermediate result
4. **Key Findings** — Specific results: gene/protein names, statistics, summary tables
5. **Biological Rationale** — Why findings matter: pathways, mechanisms, clinical relevance
6. **Assumptions and Decisions** — Numbered list of choices made with justifications
7. **Limitations** — What the analysis cannot conclude

**Example excerpt** (showing expected level of detail):

````md
## Data Sources
- `samples.csv`: 1,850 samples x 10 columns. Key columns: SampleID, Species, Site, CollectionDate, pH, Abundance. 5 missing pH values imputed with site median.

## Approach

### Step 1: Load and inspect data
```python
df = pd.read_csv('samples.csv')
print(f"Shape: {df.shape}")  # (1850, 10)
print(f"Missing pH: {df['pH'].isna().sum()}")  # 5
```
**Result**: 1,850 samples across 12 sites, 5 missing values imputed

### Step 2: Filter and merge with metadata
```python
filtered = df[df['QC_flag'] == 'pass']
merged = filtered.merge(metadata, on='SampleID')
print(f"{len(df)} -> {len(filtered)} passed QC -> {len(merged)} with metadata")
```
**Result**: 1,850 -> 1,720 passed QC -> 1,680 matched to metadata
````

**Key principles:**
- Show intermediate result counts at every filtering step (e.g., "1,850 -> 1,720 -> 1,680")
- Include code snippets for all non-trivial operations
- Name specific entities and quantities — avoid vague summaries
- Document data quality checks performed
- Explain the scientific significance, not just statistical results

### 2. Final Answer (`/app/answer.txt`)

Write your final answer to the question above in plain text format.

## Environment

- Python 3 and R are pre-installed
- Install any additional packages you need (pandas, statsmodels, etc.)
- Internet access is available for package installation
- **Do not search for or read the specific source paper, figures, or supplementary materials** that the dataset comes from. Solve the task directly from the provided data and domain knowledge.
