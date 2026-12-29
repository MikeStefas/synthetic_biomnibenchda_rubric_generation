<!-- TASK_ID: da-19-4 -->

# Task: BiomniBench-DA Task DA-19-4

## Question

To identify enhancers that drive leukemia maintenance and could be targeted therapeutically, which genomic regions show reduced H3K27ac signal upon AI-10-49 treatment? Pay particular attention to MYC-associated candidate enhancers.

## Data Files

Multi-omics cohort from the "CBFβ-SMMHC Inhibition Triggers Apoptosis by Disrupting MYC Chromatin Dynamics in inv(16) AML" paper (Cancer Cell; GSE101788/101789/101790). Human inv(16) leukemia cells (ME-1) treated with the CBFβ-SMMHC inhibitor AI-10-49 or DMSO control, profiled by RNA-seq, ChIP-seq (H3K27ac and RUNX1), and ATAC-seq.

**Sample-to-condition mapping** (used across all modalities):
- **RNA-seq**: `GSM2715529`-`GSM2715531` = DMSO rep1-3; `GSM2715532`-`GSM2715534` = AI-10-49 rep1-3.
- **ChIP-seq H3K27ac**: `GSM2715535` = DMSO, `GSM2715536` = AI-10-49. **Input DNA**: `GSM2715539` = DMSO, `GSM2715540` = AI-10-49.
- **ChIP-seq RUNX1**: `GSM2715537` = DMSO, `GSM2715538` = AI-10-49.
- **ATAC-seq**: `GSM2715541`-`GSM2715542` = DMSO rep1-2; `GSM2715543`-`GSM2715544` = AI-10-49 rep1-2.

- `data/genes.gtf` — Gene annotation GTF (~1.2 GB, hg19/GRCh37 reference) used by Cuffdiff and for peak-to-gene mapping.
- `processed_data/chipseq/bam/GSM2715535.q20.rmdup.bam` (+ `.bai`) — MAPQ≥20, duplicates removed ChIP-seq alignments.
- `processed_data/chipseq/bam/GSM2715536.q20.rmdup.bam` (+ `.bai`) — MAPQ≥20, duplicates removed ChIP-seq alignments.
- `processed_data/chipseq/peaks/GSM27155{35,36,37,38}_vs_input_peaks.narrowPeak` — MACS2 narrowPeak files (IP vs matched input). `GSM2715535/36` = H3K27ac DMSO/AI-10-49; `GSM2715537/38` = RUNX1 DMSO/AI-10-49.
- `processed_data/chipseq/peaks/chipseq_peak_calls.tsv` — Peak-calling manifest. Columns: `sample_id`, `run_accession`, `condition`, `chip_antibody`, `ip_bam`, `control_bam`, `peak_prefix`, `narrowpeak`, `fe_bdg`, `fe_bigwig`.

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

- `data/genes.gtf`: Located at `/app/data/data/genes.gtf`
- `processed_data/chipseq/bam/GSM2715535.q20.rmdup.bam`: Located at `/app/data/processed_data/chipseq/bam/GSM2715535.q20.rmdup.bam`
- `processed_data/chipseq/bam/GSM2715535.q20.rmdup.bam.bai`: Located at `/app/data/processed_data/chipseq/bam/GSM2715535.q20.rmdup.bam.bai`
- `processed_data/chipseq/bam/GSM2715536.q20.rmdup.bam`: Located at `/app/data/processed_data/chipseq/bam/GSM2715536.q20.rmdup.bam`
- `processed_data/chipseq/bam/GSM2715536.q20.rmdup.bam.bai`: Located at `/app/data/processed_data/chipseq/bam/GSM2715536.q20.rmdup.bam.bai`
- `processed_data/chipseq/peaks/GSM2715535_vs_input_peaks.narrowPeak`: Located at `/app/data/processed_data/chipseq/peaks/GSM2715535_vs_input_peaks.narrowPeak`
- `processed_data/chipseq/peaks/GSM2715536_vs_input_peaks.narrowPeak`: Located at `/app/data/processed_data/chipseq/peaks/GSM2715536_vs_input_peaks.narrowPeak`
- `processed_data/chipseq/peaks/GSM2715537_vs_input_peaks.narrowPeak`: Located at `/app/data/processed_data/chipseq/peaks/GSM2715537_vs_input_peaks.narrowPeak`
- `processed_data/chipseq/peaks/GSM2715538_vs_input_peaks.narrowPeak`: Located at `/app/data/processed_data/chipseq/peaks/GSM2715538_vs_input_peaks.narrowPeak`
- `processed_data/chipseq/peaks/chipseq_peak_calls.tsv`: Located at `/app/data/processed_data/chipseq/peaks/chipseq_peak_calls.tsv`
