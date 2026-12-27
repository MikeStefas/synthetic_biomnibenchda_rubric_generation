<!-- TASK_ID: da-10-1 -->

# Task: ML Screening of Membraneless Organelle Participants - DA-10-1

## Question

Using the provided self-assembling, partner-dependent, non-phase-separating protein sets (SaPS, PdPS, and NoPS) and the human proteome (hSaPS, hPdPS, hNoPS), compare amino-acid composition differences between PS-Self and PS-Part proteins, and evaluate the performance of four phase-separation predictors (PScore, PLAAC, catGRANULE, and FuzDrop) in distinguishing each PS type from non-PS proteins.

## Data Files

Phase-separation (PS) predictor benchmark dataset — annotated human proteome with IDR ranges and sequence-level features, multiple published PS-predictor scores (PScore, PLAAC, catGRANULE, DeepPhase, SaPS/PdPS 8/10-feature classifiers), and curated MLO (membraneless organelle) and BioID-interactome localization labels for evaluating how well each predictor discriminates self-assembling (SaPS) vs partner-dependent (PdPS) vs non-PS (NoPS) proteins.

- `sequence_prediction_filtered.xlsx` — Filtered subset of the prediction table focused on the human SaPS/PdPS/NoPS benchmark sets; same column schema as `sequence_prediction.xlsx`.
- `idr_ranges.xlsx` — Intrinsically disordered region (IDR) coordinates for ~55k proteins (single sheet). Columns: `UniProt`, `start`, `end` (1-indexed inclusive residue range).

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
