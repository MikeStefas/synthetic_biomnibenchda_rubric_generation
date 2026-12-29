<!-- TASK_ID: da-10-3 -->

# Task: ML Screening of Membraneless Organelle Participants - DA-10-3

## Question

Using the provided dataframe containing (i) multiple dataset membership indicator columns (0/1) for MLO participant sets and membrane-bound organelle control sets, (ii) a fixed non-PS negative/background set (e.g., hNoPS-test), and (iii) multiple predictor score columns (e.g., PLAAC, PScore, catGRANULE, SaPS-8fea/10fea, PdPS-8fea/10fea), evaluate and compare screening performance across datasets. Determine whether predictors perform consistently better on MLO participant datasets than on membrane-bound organelle controls.

## Data Files

Phase-separation (PS) predictor benchmark dataset — annotated human proteome with IDR ranges and sequence-level features, multiple published PS-predictor scores (PScore, PLAAC, catGRANULE, DeepPhase, SaPS/PdPS 8/10-feature classifiers), and curated MLO (membraneless organelle) and BioID-interactome localization labels for evaluating how well each predictor discriminates self-assembling (SaPS) vs partner-dependent (PdPS) vs non-PS (NoPS) proteins.

- `h_combined_with_flags.xlsx` — Human proteome master table (single sheet, ~8,957 proteins × 18 columns). Columns: `UniprotEntry`, `Gene name`, `Organism`, `Organism ID`, `length`, `Hydropathy`, `FCR`, `IDR`, `LCR`, predictor scores (`PScore`, `PLAAC`, `catGRANULE`, `DeepCoil`, `DeepPhase`, `Phos freq`), and class-membership flags (`hSaPS`, `hPdPS`, `hNoPS`).
- `sequence_prediction.xlsx` — Predictor scores and ranks across ~116k sequences (single sheet). Columns: `Organism`, `Sequence`, raw scores (`catGRANULE`, `PLAAC`, `PScore`, `SaPS-8fea`, `PdPS-8fea`) and their percentile-rank counterparts (`*_rnk`).
- `List_of_proteins_for_comparing_MLO_enrichment.xlsx` — MLO-participant dataset membership indicators (row 1 is a title, actual header is row 2). Two sheets: `Original data` (~3,986 proteins) and `Training proteins removed` (~3,815 proteins). Columns: `UniprotEntry` followed by 0/1 flags for MLO/membrane-organelle datasets (OpenCell nuclear punctae, DACT1 particulate proteome, G3BP1 proximity labeling, PhaSepDB high-throughput, Mitochondrial proteomics, Amyloid fiber-forming, etc.).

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
