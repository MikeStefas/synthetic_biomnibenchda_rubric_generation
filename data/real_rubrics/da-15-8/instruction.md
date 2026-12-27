<!-- TASK_ID: da-15-8 -->

# Task: Integrative Transcriptomic Analysis of ALS Spinal Cord - DA-15-8

## Question

To prioritize non-invasive CSF biomarkers for ALS clinical trials, which genes show concordant dysregulation across all three levels: spinal cord transcriptome, spinal cord proteome, and CSF proteome?

## Data Files

Postmortem ALS spinal-cord transcriptomics + proteomics dataset. Bulk RNA-seq is from the Nature Neuroscience "Integrative transcriptomic analysis of the amyotrophic lateral sclerosis spinal cord implicates glial activation and suggests new risk genes" paper (data via Zenodo record 6385747) spanning three spinal-cord levels (cervical, lumbar, thoracic); proteomics is the Oeckl et al. 2019 *Acta Neuropathologica* CSF-and-spinal-cord dataset for protein-level orthogonal validation.

- `Cervical_Spinal_Cord_DE_results.tsv` — Pre-computed limma differential-expression results for ALS vs control in the cervical spinal cord (25,389 genes). Columns: `genename`, `geneid`, `log_fc`, `ave_expr`, `t`, `p_value`, `adj_p_val`, `b` (limma log-odds).
- `401_2019_2093_MOESM2_ESM.xlsx` — Oeckl et al. 2019 *Acta Neuropathologica* Supplementary Dataset 2: CSF proteomics identifications (rows 1-2 are title/author header; data starts on row 3). Two sheets: `Protein IDs (total)` (~2,311 proteins × 15 columns) and `Protein IDs (>3 values)` (~1,935 proteins × 23 columns — the higher-confidence filtered subset).
- `401_2019_2093_MOESM5_ESM.xlsx` — Oeckl et al. 2019 Supplementary Dataset 5: spinal-cord proteomics results (rows 1-2 are title/author header). Two sheets: `Tabelle1` (~297 proteins × 11 columns — main spinal-cord result table) and `Tabelle3` (brief supplementary listing).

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
