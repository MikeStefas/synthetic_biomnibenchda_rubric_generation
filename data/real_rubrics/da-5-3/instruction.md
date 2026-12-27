<!-- TASK_ID: da-5-3 -->

# Task: Identifying Activating Phosphosites on Druggable Proteins with Tumor Upregulation and CRISPR Dependency

## Question

Which activating phosphosites on druggable proteins are significantly elevated in tumors and supported by CRISPR dependency of the host gene in matched cancer cell lines?

## Data Files

CPTAC pan-cancer proteogenomic druggability dataset (Cell 2024; 8 cohorts: CCRCC, COAD, HNSCC, LSCC, LUAD, OV, PDAC, UCEC) — supplementary tables covering drug-target tiers, tumor-vs-normal differential expression, phosphosite abundance, kinase-substrate enrichment, and CRISPR dependencies.

- `mmc2.xlsx` - Protein-coding therapeutic targets and their assigned druggability tiers (5 sheets):
  - **Table S2A**: Drug target tier assignments with columns: Ensembl Gene ID, Gene Symbol, Assigned Tier, Possible Tiers, Pharos Protein Family (2863 genes)
  - **Table S2B**: Drug-target mappings with columns: Drug ID, Drug Name, Target Gene ID, Target Gene Symbol, Approved, Cancer Indication, Tier, Database
  - **Table S2C**: DGIdb category annotations with columns: Ensembl Gene ID, Gene Symbol, Category Sources (DGIdb), Category (DGIdb), Tier
  - **Table S2D**: Surfaceome annotations with columns: Ensembl Gene ID, Gene Symbol, Surfaceome Label Source, Tier

- `mmc4.xlsx` - Phosphosite abundance and kinase activity altered in tumor vs. normal samples (3 sheets):
  - **Table S4A**: Phosphosite-level tumor upregulation and CRISPR dependency indicator matrix with columns: Phosphosite ID, Ensembl Gene ID, GeneSymbol, EssentialGenes, Family, Gene Symbol with site, ActivatingSite (1 = known activating phosphorylation), Tier, Tier1-Tier5 (tier membership flags), CCRCC, COAD, HNSCC, LSCC, LUAD, OV, PDAC, UCEC, CancerTypeCount (18169 phosphosites)
  - **Table S4B**: Kinase-substrate enrichment analysis (KSEA) results with columns: Kinase, KSEA Z Score, Cancer Type, p value, adjusted p value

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
