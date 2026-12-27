<!-- TASK_ID: da-14-8 -->

# Task: Consensus Immune Dysregulation Framework for Sepsis - DA-14-8

## Question

Are the myeloid detrimental genes and lymphoid protective genes correlated within each gene set?

## Data Files

Multi-cohort sepsis endotyping consensus-framework dataset — ~3,948 ICU/hospitalized-sepsis patients with pre-computed subspace scores from a unified integration of published endotyping schemes (Sweeney inflammopathic/adaptive/coagulopathic, Davenport/Cano SRS, Yao IA/IC/IN, Wong, MARS) plus a bespoke myeloid/lymphoid dysregulation score framework, with raw gene expression for the 104 'high-definition' immune-signature genes underlying the scores.

- `subspace_score_table.csv` — Patient-level score table (~3,948 rows × ~69 columns). Columns: `accession` (patient ID) plus numeric scores from multiple endotyping frameworks — myeloid/lymphoid subspace (`mod1`-`mod4`_score`, `detrimental_score`, `protective_score`, `som_score`), Sweeney (`inflammopathic_score`, `adaptive_score`, `coagulopathic_score`, `*_prob`, `sweeney_endotype`), Yao (`yao_IA_score`, `yao_IC_score`, `yao_IN_score`), Wong (`wong_score`), Davenport/Cano SRS (`{davenport,cano}_endotype`, `_SRSq`, `_SRS{1,2,3}_prob`), MARS (`mars1_score` ...), plus clinical covariates (age, sex, 30-day mortality, infection severity, etc.).
- `subspace_genes.csv` — Per-patient gene expression matrix restricted to the 104 high-definition immune signature genes (~3,948 patients × ~202 columns). Columns: `accession` (patient ID) followed by the 104 gene symbols (+ some metadata/QC columns). Values are normalized expression on a consistent scale across cohorts.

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
