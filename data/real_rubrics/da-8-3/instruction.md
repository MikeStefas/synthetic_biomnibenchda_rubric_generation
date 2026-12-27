<!-- TASK_ID: da-8-3 -->

# Task: Individual Variations in Glycemic Responses - DA-8-3

## Question

Using the metabolomics quantification data and the participant phenotypic classifications, identify the top 10 differentially abundant metabolites between the 'potato-spiker' and 'grape-spiker' groups, and determine which specific lipid species among these top 10 statistically mediate the observed differences in insulin resistance and beta-cell function.

## Data Files

Multi-omics cohort from the Stanford food-specific glycemic-response study (Nature Medicine) — 74 participants profiled across continuous glucose monitoring, clinical metadata, targeted metabolomics, lipidomics, and plasma proteomics, classified into carbohydrate-response phenotypes ("spiker" groups: rice, potato, bread, grape, etc.).

- `data_cgm.csv` — Continuous glucose monitor readings. Columns: `glucose`, `subject` (participant ID), `foods`, `mitigator` (pre-load type such as protein/fiber), `food`, `rep` (replicate), `mins_since_start`.
- `data_meta.csv` — Participant clinical metadata (~74 participants × 19 columns). Includes `id`, clinical labs (`HbA1c`, `fasting glucose`, `fasting insulin`, cholesterol panel), anthropometrics (`BMI`), hemodynamics (`Systolic bp`, `Diastolic bp`), demographic variables, and insulin-resistance indices (SSPG, HOMA-IR, Disposition Index).
- `data_metabolomics.csv` — Metabolite quantification table (~974 metabolites). Columns: metabolite annotation (`Compound`, `Neutral.mass..Da.`, `m.z`, `Retention.time..min.`, `Adducts`, `Formula`, `KEGG_New_DB`, `HMDB_New_DB`, `Class`, `Pathway`, `refmet`, `newname`) followed by per-sample abundance columns named `XB{participantID}_{rep#}`.
- `data_lipids.csv` — Tab-separated lipidomics matrix (~652 lipid species × 113 samples). Rows = lipid species names (TAG, CE, PC, PE, SM, etc.); columns = per-sample abundance named `XB{participantID}_{rep#}`.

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
