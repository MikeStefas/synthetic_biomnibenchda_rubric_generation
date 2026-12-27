<!-- TASK_ID: da-3-3 -->

# Task: Transcriptomic Resistance Mechanisms to Checkpoint Inhibitor Therapy in Melanoma

## Question

What are the transcriptomically defined resistance mechanisms for checkpoint inhibitors that were discovered in this dataset?

## Data Files

Bulk RNA-seq and WES cohort from Hugo et al. 2016 melanoma anti-PD-1 study (GSE78220) — pre-treatment tumor biopsies with irRECIST response annotations.

- `GSE78220_PatientFPKM.xlsx` - Gene-level FPKM expression matrix for 28 tumor samples from the GSE78220 dataset (single sheet). First column is Gene (gene symbol), followed by 28 sample columns named by patient ID and biopsy timepoint. Each value is an FPKM-normalized expression measurement
- `supplementary_tables.xls` - Supplementary tables from Hugo et al. (Cell 2016) containing multiple sheets:
  - Sheet `S1A`: Patient clinical characteristics with columns including Patient ID, irRECIST, Study site, Gender, Age, Disease Status, Overall Survival, Vital Status, Previous MAPKi, Anatomical Location, BRAF/NRAS/NF1 mutation status, Treatment, Biopsy Time, and sequencing accession IDs. Header rows need to be skipped (skip=2)
  - Sheet `S1B`: WES and neoepitope data per patient with columns including Patient ID, Response (R/NR), TotalNonSyn (total non-synonymous SNV count), Purity, Ploidy, neoepitope binding predictions, and mutation spectrum fractions
  - Sheet `S1C`: Copy number variation data
  - Sheet `S1D`: Per-mutation somatic variant calls with columns: Chr, Pos, NucMut, Sample, Gene, Transcript, Detail, MutType, Aamut, CodonChange, cDNAmut, ConsvScr, Database, NumCall, MUTECT, HapCaller, VarScan2
  - Sheet `S1E`: Gene-level mutation enrichment results (responder vs non-responder) with columns: Gene, RatioRtoNR, NumHitsR, PvalR, pAdjR, LorR, NumHitsNR, PvalNR, pAdjNR, LorNR, BGhit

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
- `samples.csv`: 1,850 samples × 10 columns. Key columns: SampleID, Species, Site, CollectionDate, pH, Abundance. 5 missing pH values imputed with site median.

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
print(f"{len(df)} → {len(filtered)} passed QC → {len(merged)} with metadata")
```
**Result**: 1,850 → 1,720 passed QC → 1,680 matched to metadata
````

**Key principles:**
- Show intermediate result counts at every filtering step (e.g., "1,850 → 1,720 → 1,680")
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
