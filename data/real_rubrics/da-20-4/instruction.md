<!-- TASK_ID: da-20-4 -->

# Task: BiomniBench-DA Task DA-20-4

## Question

Does dabrafenib show consistent or divergent transcriptional responses across the four primary cell types, particularly in KRAS signaling, epithelial–mesenchymal transition, and myogenesis?

## Data Files

Drug-seq cohort from the "Mapping the Transcriptional Landscape of Drug Responses in Primary Human Cells" paper (Cancer Cell; GDPx2 platform). Four primary human cell types — **human aortic smooth muscle cells (AoSMCs)**, **skeletal muscle myoblasts (SkMMs)**, **dermal fibroblasts**, **melanocytes** — treated with a library of ~450 compounds across 6 concentrations (typical log-dilution series 9.5 → 3000 nM) vs DMSO controls, profiled by bulk 3'-end RNA-seq.

- `GDPx2-GeneCounts.h5` — HDF5 file containing a raw gene × sample UMI count matrix with gene symbols on rows and `sample_id`s on columns (matching `Metadata.csv`).
- `Metadata.csv` — Per-sample metadata. Key columns: `sample_id` (matches h5 column names), `compound`, `compound_concentration`, `compound_concentration_unit` (nM), `cell_line` (one of the four primary cell types), `timepoint` (hours), `condition` (e.g., `{cell_line}-{compound}-{conc}-{tp}`), `percent_volume_dmso`, `sample_type`, `is_neg_control` / `is_pos_control`, and sequencing QC fields (`total_sequenced_reads`, `total_umi_count`, `sequencing_saturation`, `percent_mapped`, `percent_mitochondrial`, `percent_rrna_removed`, etc.).
- `utils.R` — R helper functions (no analysis logic — just I/O utilities): `read_meta`, `read_counts` (loads the h5 and aligns to metadata), `filter_genes`, `find_outliers`, `filter_samples`, `read_and_process_data`.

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

## Data Sources

- `GDPx2-GeneCounts.h5`: Located at `/app/data/GDPx2-GeneCounts.h5`
- `Metadata.csv`: Located at `/app/data/Metadata.csv`
- `utils.R`: Located at `/app/data/utils.R`
