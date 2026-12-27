<!-- TASK_ID: da-9-7 -->

# Task: PRINCE Trial Chemoimmunotherapy Biomarkers - DA-9-7

## Question

To support biomarker validation, do circulating immune-cell frequencies correlate with serum protein levels on-treatment at C2D1?

## Data Files

Randomized phase-2 PRINCE trial biomarker dataset (Padrón et al. 2022 Nature Medicine; PICI0002) — 108 metastatic pancreatic cancer patients randomized across nivolumab (anti-PD-1) + chemo, sotigalimab (APX005M, CD40 agonist) + chemo, or combination arms, with baseline and on-treatment CyTOF and Olink proteomics.

- `PICI0002_ph2_clinical.csv` — Clinical trial data for 108 patients. Columns include `Deidentified.ID`, demographics (`Age`, `Sex`, `Race`, `Ethnicity`), randomization (`Arm`, `Arm Description`, `Actual Arm`), treatment exposure (`Received APX005M`, `Received Nivolumab`, `Participant Dosed`), disease context (`Cancer Type`, `Cancer Location`, `Stage at Initial Diagnosis`, `Stage at Enrollment`, `Prior Cancer Surgery`, `Prior Radiation`, `Prior Chemo`, `ECOG at Screening`, `Tobacco History`), and outcome (`clinical.observation.os`, `clinical.observation.os.event`, `clinical.observation.pfs`, `clinical.observation.pfs.event`, `Best Overall Response`, flags like `Efficacy Population Flag`).
- `NatureMed_CyTOF_metadata.csv` — Per-sample CyTOF metadata. Columns: `Deidentified.ID`, `sample.id`, `ms` (mass spectrometry run ID), `timepoint.id` (e.g., C1D1 baseline, C2D1 on-treatment).
- `NatureMed_CyTOF_select_MSI.csv` — Median signal-intensity (MSI) values for selected epitopes per sample. Columns: `sample.id`, `value`, `epitope.id`, `paper.name` (marker label as reported in the paper).
- `NatureMed_CyTOF_select_cell_populations.csv` — Cell population frequencies per sample. Columns: `sample.id`, `value` (frequency), `paper.name` (cell population label, e.g., 'CD4+ T', 'DC subsets', 'activated T cells').
- `NatureMed_Olink_metadata.csv` — Per-sample Olink proteomics metadata. Columns: `Deidentified.ID`, `sample.id`, `ms`, `timepoint.id`.
- `NatureMed_Olink_select_proteins.csv` — Olink protein measurements per sample. Columns: `sample.id`, `value` (NPX), `paper.name` (protein label).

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
