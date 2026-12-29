<!-- TASK_ID: da-1-3 -->

# Task: Spatiotemporal Single-Cell Analysis of Immunotherapy Response in CRC - DA-1-3

## Question

Characterize the distribution of cell subsets in tumor tissue, adjacent normal tissue, and peripheral blood. Identify which cell types are specifically and highly enriched only in the tumor microenvironment.

## Data Files

Single-cell cohort from the spatiotemporal CRC anti-PD-1 study (Cell 2024; GSE236581) — pre- and on-treatment tumor, adjacent normal, and peripheral blood samples.

- `GSE236581_counts.mtx` — Raw UMI counts in Matrix Market sparse format (genes × cells).
- `GSE236581_barcodes.tsv` — Cell barcodes (one per line, ordered to match columns of the counts matrix). Format `{SampleID}_{CellBarcode}`.
- `GSE236581_features.tsv` — Gene index with columns `gene_id`, `gene_symbol`, `feature_type`; ordered to match rows of the counts matrix (no header row).
- `GSE236581_CRC-ICB_metadata.txt` — Space-separated cell-level metadata. Columns: `orig.ident`, `nCount_RNA`, `nFeature_RNA`, `Ident`, `Patient`, `Treatment` (I = pre-treatment, II-IV = on-treatment), `Tissue` (Tumor / Normal / Blood), `MajorCellType`, `SubCellType`.
- `clinical.xlsx` — Patient and sample metadata. Three sheets (header is row 2):
  - `scRNA-seq patient meta`: clinical variables per patient (Response CR/PR/SD/PD, Tumor Regression Ratio, TMB, MSI/MSS, Treatment Regimen, etc.).
  - `scRNA-seq sample meta`: per-sample info (Biopsy Site, Treatment Stage, Treatment point, Sampling approach).
  - `Validation patient meta`: independent validation cohort with Response and Sample Type.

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
