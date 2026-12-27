<!-- TASK_ID: da-11-1 -->

# Task: KIR+CD8+ T Cells in Autoimmune Diseases - DA-11-1

## Question

Analyze the single-cell RNA-seq data from the inflamed tissues of celiac disease (CeD) patients to infer cell-cell communication networks, specifically focusing on ligand-receptor interactions between KIR+CD8+ T cells and pathogenic gliadin-specific CD4+ T cells. Identify the top signaling pathways, beyond the established MHC-I interaction, that are predicted to mediate the suppressive function and cytotoxic targeting observed in the in vitro assays.

## Data Files

Single-cell RNA-seq cohort from the "KIR+CD8+ T cells suppress pathogenic T cells" study (Science; GSE193442) — intestinal mucosal biopsies from 6 active-celiac-disease patients and 4 healthy controls.

- `GSE193442_RAW/` — Per-sample gene × cell count matrices. Contains 10 gzipped tab-separated text files, one per sample:
  - 6 celiac-disease samples: `GSM5820724_MS01092019_counts.txt.gz` through `GSM5820729_MS9020_counts.txt.gz` (MS-prefixed mucosa-sample IDs).
  - 4 healthy controls: `GSM5820730_HC11_counts.txt.gz` through `GSM5820733_HC14_counts.txt.gz`.
  - Format per file: header row lists cell barcodes (e.g., `AAACCTGAGACCTAGG.1`); subsequent rows are one gene per row with integer UMI counts. Orientation: genes × cells.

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
