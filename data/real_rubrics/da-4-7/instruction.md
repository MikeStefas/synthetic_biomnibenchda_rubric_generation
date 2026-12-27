<!-- TASK_ID: da-4-7 -->

# Task: Single-Cell Atlas of Anti-PD-1-Treated NSCLC - DA-4-7

## Question

Which expanded Tex-relevant TCR clonotypes are shared across multiple patients and could serve as candidates for TCR-T cell therapy development?

## Data Files

Single-cell cohort from the NSCLC anti-PD-1 single-cell atlas (Cell 2024; GSE243013) — T-cell subset with paired TCR annotations plus patient-level clinical follow-up.

- `GSE243013_T_with_TCR_annotation.csv.gz` — T-cell subset metadata with paired TCR annotations. Columns: `sampleID`, `cellID`, `sub_cell_type`, TRA chain (`TRA_v_gene`, `TRA_j_gene`, `TRA_c_gene`, `TRA_cdr3`), TRB chain (`TRB_v_gene`, `TRB_j_gene`, `TRB_c_gene`, `TRB_cdr3`), `clonotype`, `expansion` (expanded / non-expanded), `clonotype_number`, `T_new_name`.
- `mmc1.csv` — Clinical characteristics per patient (~364 rows). Key columns: `Tumor_Sample_Barcode` (patient ID), `Gender`, `Age`, `issmoke`, `pathology` (histology), `response`, `Platinum`, `Pathological Response Rate`, and additional clinical variables.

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
