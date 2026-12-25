"""Research-backed prompt templates for structured BiomniBench-DA rubric generation."""

from __future__ import annotations

from pathlib import Path

from rubrics.schemas import Rubric
from rubrics.utils.profile_dset import profile_dataset_dir




def extract_instruction_core(instruction_md: str) -> str:
    """Keep task question and data-file sections while stripping boilerplate Required Outputs / Environment blocks."""
    import re

    # Split on level-2 markdown headings so trailing sections (e.g. `## Data Sources` in da-18-1) are preserved.
    sections = re.split(r"(?=^##\s+)", instruction_md.strip(), flags=re.MULTILINE)
    drop_prefixes = ("## required outputs", "## environment")
    kept = [
        sec.strip()
        for sec in sections
        if sec.strip() and not sec.lstrip().lower().startswith(drop_prefixes)
    ]
    return "\n\n".join(kept).strip()


def build_rubric_messages(
    target_instruction_md: str,
    small_example: tuple[str, Rubric] | None = None,
    big_example: tuple[str, Rubric] | None = None,
    paper_text: str | None = None,
    dataset_profile: str | None = None,
    data_dir: Path | str | None = None,
    task_id: str | None = None,
) -> list[dict[str, str]]:
    """Build `[system, user]` messages for structured `Rubric` generation with optional 2-shot CV examples.

    Args:
        target_instruction_md: Full or core `instruction.md` for the target task.
        small_example: `(instruction_md, Rubric)` for a compact (~5-6 total criteria) example from another paper.
        big_example: `(instruction_md, Rubric)` for a multi-stage (~8-10 total criteria) example from another paper.
        paper_text: Extracted text of the target task's source publication.
        dataset_profile: Optional deterministic summary of on-disk data files/columns/counts.
        data_dir: Optional path to `environment/data/`; auto-builds `dataset_profile` if not provided.
        task_id: Optional identifier (e.g. `'da-4-6'`) for logging clarity in the prompt.
    """
    if dataset_profile is None and data_dir is not None:
        dataset_profile = profile_dataset_dir(Path(data_dir))
    sections: list[str] = []

    if small_example or big_example:
        sections.append(
            "Below are real BiomniBench-DA reference examples from OTHER source papers showing how "
            "criterion count and detail scale with task complexity:"
        )

    if small_example:
        s_inst, s_rub = small_example
        sections.append(
            f"====================\n"
            f"EXAMPLE 1 (COMPACT RUBRIC — {len(s_rub.criteria)} positive criteria + Source Reliability)\n"
            f"====================\n"
            f"<example_instruction>\n{extract_instruction_core(s_inst)}\n</example_instruction>\n\n"
            f"<example_rubric_json>\n{s_rub.model_dump_json(indent=2)}\n</example_rubric_json>"
        )

    if big_example:
        b_inst, b_rub = big_example
        sections.append(
            f"====================\n"
            f"EXAMPLE 2 (MULTI-STAGE RUBRIC — {len(b_rub.criteria)} positive criteria + Source Reliability)\n"
            f"====================\n"
            f"<example_instruction>\n{extract_instruction_core(b_inst)}\n</example_instruction>\n\n"
            f"<example_rubric_json>\n{b_rub.model_dump_json(indent=2)}\n</example_rubric_json>"
        )

    header = f"TARGET TASK ({task_id})" if task_id else "TARGET TASK"
    target_parts = [
        f"====================\n{header}\n====================",
        f"<target_instruction>\n{extract_instruction_core(target_instruction_md)}\n</target_instruction>",
    ]
    if dataset_profile:
        target_parts.append(f"<target_dataset_profile>\n{dataset_profile.strip()}\n</target_dataset_profile>")
    if paper_text:
        target_parts.append(f"<target_source_paper>\n{paper_text.strip()}\n</target_source_paper>")
    else:
        target_parts.append(
            "<target_source_paper>\n"
            "[No source paper text provided. Ground strictly in <target_instruction> and <target_dataset_profile> "
            "without inventing unverified paper-specific p-values or statistics.]\n"
            "</target_source_paper>"
        )

    target_parts.append(
        "Generate the structured `Rubric` for this target task now.\n"
        "Before finalizing, verify:\n"
        "1. `len(criteria)` is between 4 and 9 (matching actual pipeline checkpoints) and excludes `Source Reliability`.\n"
        "2. `sum(c.a_points for c in criteria) == 100`, and every criterion has `a_points > b_points > 0`.\n"
        "3. Process, data handling, statistical rigor, and quantitative reporting account for ~75–85 of the 100 points.\n"
        "4. `level_a` credits valid alternative methods and includes restraint/exclusion checks; `level_b` lists concrete OR-separated partial mistakes; `level_c` catches pseudoreplication, wrong methods, and code-free/hallucinated claims.\n"
        "5. Every referenced file, sheet, and column exists in `<target_instruction>` / `<target_dataset_profile>`."
    )
    sections.append("\n\n".join(target_parts))

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "\n\n".join(sections)},
    ]


def build_rubric_repair_messages(
    original_messages: list[dict[str, str]],
    bad_rubric: Rubric,
    errors: list[str],
) -> list[dict[str, str]]:
    """Build follow-up messages asking the LLM to fix validation errors from `validate_rubric()`."""
    err_bullets = "\n".join(f"- {e}" for e in errors)
    return [
        *original_messages,
        {"role": "assistant", "content": bad_rubric.model_dump_json(indent=2)},
        {
            "role": "user",
            "content": (
                "Your `Rubric` failed validation with the following errors:\n"
                f"{err_bullets}\n\n"
                "Fix all errors while keeping every scientific anchor, alternative path, and anti-hacking constraint intact. "
                "Ensure `sum(c.a_points for c in criteria) == 100` and `4 <= len(criteria) <= 9`."
            ),
        },
    ]


CLI_PROMPT_PREV = """You are designing a strict, fair, GRPO-ready BiomniBench-DA grading rubric for the task in ./instruction.md.
Save the final plain-text rubric (no markdown fences) to ./rubric.txt.

STRICT ISOLATION:
- Work ONLY with files inside the current directory (./instruction.md, ./examples/small.txt, ./examples/big.txt, ./data/).
- Do NOT read, search, or list any path outside the current directory.
- Do NOT search the web or fetch papers.

STEPS:
1. Read ./instruction.md, ./examples/small.txt, and ./examples/big.txt to match the exact BiomniBench-DA plain-text format.
2. If ./data/ has files, inspect EVERY file with Python: exact full row/column counts (checking for headerless files vs comment rows), Excel sheet names + Information sheets, exact column names, unique values of coded/arm/group/status/timepoint/assay/tissue columns (CROSS-CHECKED against description/flag columns so codes are NEVER swapped), missingness, duplicate keys, ID overlap, and units/ranges. Run quick exploratory checks on the primary analysis so directional expectations and sanity anchors are factually grounded. If ./data/ is empty, rely strictly on ./instruction.md and do NOT invent unverified counts or p-values.
3. Write ./rubric.txt using this exact structure:
   RUBRIC: <concise scientific title>

   Total Points: 100/100

   Notes: <gold-standard workflow, verified numeric anchors across valid paths, discovered data quirks for grader context, top reward-hacking traps>

   CRITERIA (<N>):  (6 to 8 criteria total, final criterion = Source Reliability)

   Criterion K: <title>

       Description: <1 sentence>
       Levels: A=<int> B=<int> C=0
         [A]: <crisp, fair, objective full-credit standard (2-4 sentences)>

         [B]: <concrete OR-separated partial-credit flaws (2-3 sentences)>

         [C]: <severe errors / reward-hacking traps (2-3 sentences)>

   Final criterion MUST be 'Source Reliability' with Levels: A=0 B=-5 C=-10.
   Positive criteria A-points MUST sum to exactly 100 (and a_points > b_points > 0).

ITERATION 3 FAIRNESS & CALIBRATION RULES (MUST OBEY EVERY ONE):
1. ZERO CRITERION OVERLAP (`unique`): Assign every analytical checkpoint, QC anomaly, and statistical check to EXACTLY ONE criterion. Never grade the same metadata anomaly, filter, or deliverable across two criteria.
2. EQUIVALENT PARADIGMS = "EITHER" FOR `[A]`, NEVER MANDATORY "BOTH" (`fair`):
   - Whenever two legitimate scientific paradigms both solve the core question (e.g., continuous/clustering temporal trajectories OR strict all-timepoint discrete Up/Down directional pattern encoding; within-subgroup 2-group survival OR 3-group survival vs the reference responder arm; fixed-effect IVW meta-analysis + locus sharing OR formal Bayesian colocalization `coloc.abf` with empirical `sdY`), DO NOT split them into two separate mandatory criteria and DO NOT require BOTH for `[A]` unless ./instruction.md explicitly asks for both!
   - Instead, put them in ONE unified criterion where EITHER rigorous paradigm earns full `[A]` (and doing the complementary check is noted as optional strengthening), while recording verified anchors for BOTH paradigms in `Notes:`.
3. STRICT QUESTION-BOUNDED SCOPE & PROPORTIONAL WEIGHTING (`fair` + `proportional_weight`):
   - Audit every criterion against ./instruction.md before assigning points. NEVER make unasked follow-up analyses mandatory for `[A]` or give them a standalone >=10 pt criterion — e.g., do NOT require GO/KEGG/Reactome/GSEA pathway enrichment if ./instruction.md only asks for differentially expressed genes; do NOT require secondary non-focal comparator subgroups if ./instruction.md asks about a specific focal group; do NOT require orthogonal ancillary workbook sheets beyond the core tables asked. Keep such extras strictly optional or omit them from `[A]`.
   - NEVER contradict yourself inside a criterion (do not call a check "optional" while mandating its exact forensic counts in `[A]`). Keep forensic per-table counts for ancillary sheets and one-off outlier/patient/sample IDs in `Notes:` as grader context only (never require reciting specific IDs in `[A]`; prefix with `e.g.,` if illustrative).
   - Keep >=80 of the 100 positive points on core quantitative execution directly asked by ./instruction.md (giving the central deliverable the highest weight, ~18-24 pts) and <=20 on interpretation/limitations. Cap any genuinely useful secondary layer (e.g., drug-target mapping or optional orthogonal checks) at <=10 pts.
4. COMPLETE MULTI-PATH ANCHORING (`reference_coverage`):
   - In cancer genomics tasks with both MAF + CNA files, explicitly require separating point mutations from high-level amplifications/deletions for key dual-altered oncogenes (e.g., ERBB2 point mutations vs ERBB2 amplifications).
   - In GWAS summary + individual-level phenotype matrix tasks, verify BOTH cohort/IVW fixed-effect meta-analysis shared loci (including meta-significant replicated loci) AND formal Bayesian colocalization (`coloc.abf` with empirical per-trait `sdY` and posterior hypotheses H0-H4) in `Notes:`, and require rigorous locus-level colocalization/pleiotropy evaluation in `[A]` (accepting `coloc.abf` with `sdY` or equivalent formal Bayesian/LD-aware colocalization alongside IVW/replication evidence).
   - In survival + response-group tasks, verify both 2-group within-subgroup and 3-group vs responder anchors in `Notes:`, and credit rigorous survival evaluation in `[A]` without unfairly penalizing a valid 2-group or 3-group design.
   - In multi-timepoint sex-stratified tasks, verify both continuous/clustering and strict all-timepoint discrete Up/Down pattern anchors in `Notes:`, and award full `[A]` in ONE unified trajectory criterion for either rigorous paradigm.
5. SHARP ANTI-HACKING (`anti_hacking`) & DISTINCT LEVELS (`distinct_levels`): Every criterion must be gradable solely from `trace.md` + `answer.txt`, with unmistakable `[A]` vs `[B]` vs `[C]` boundaries explicitly blocking unexecuted memory claims, pseudoreplication, wrong denominators, swapped arms/events, and unselective gene/metabolite/pathway dumps.
6. SELF-AUDIT & VALIDATION BEFORE FINISHING:
   - Re-read your draft ./rubric.txt and check: (a) Does ANY `[A]` require an analysis not asked by ./instruction.md? (b) Does ANY rubric force BOTH of two equivalent paradigms as mandatory `[A]` requirements? (c) Does ANY `[A]` demand forensic trivia counts on ancillary/optional tables or require reciting specific outlier/patient IDs? Fix any issue before saving.
   - Validate ./rubric.txt with Python to confirm positive A-points sum to 100, a_points > b_points > 0, Source Reliability is A=0 B=-5 C=-10, every criterion has [A]/[B]/[C], and no markdown fences exist.
"""


ITER_1_PROMPT = """Read ./instruction.md and inspect the files in ./data/ (if any).
Do NOT read anything outside the current directory and do NOT search the web.

Write a grading rubric for the task in ./instruction.md and save it as plain text (no markdown fences) to ./rubric.txt.
Use the exact BiomniBench-DA format:
- Title line: `RUBRIC: <title>`
- `Total Points: 100/100`
- `Notes: <short summary>`
- `CRITERIA (<N>):`
- Each criterion with `Criterion K: <title>`, `Description: ...`, `Levels: A=<int> B=<int> C=0`, and `[A]:`, `[B]:`, `[C]:` sections.
- Positive criteria A-points must sum to 100.
- Final criterion must be `Source Reliability` with `Levels: A=0 B=-5 C=-10`.
"""


# Held-out 2-shot (instruction, rubric) pairs from HuggingFace (phylobio/BiomniBench-DA).
# Papers da-20 and da-16 are completely disjoint from the 10 dev tasks in data/.
TWO_SHOT_EXAMPLES: list[dict[str, str]] = [
    {
        "task_id": 'da-20-1',
        "instruction": '<!-- TASK_ID: da-20-1 -->\n\n# Task: BiomniBench-DA Task DA-20-1\n\n## Question\n\nTo validate our primary cell screening platform before compound profiling, do the four primary cell types show distinct or overlapping baseline transcriptional signatures, and which cell types are most similar to each other?\n\n## Data Files\n\nDrug-seq cohort from the "Mapping the Transcriptional Landscape of Drug Responses in Primary Human Cells" paper (Cancer Cell; GDPx2 platform). Four primary human cell types — **human aortic smooth muscle cells (AoSMCs)**, **skeletal muscle myoblasts (SkMMs)**, **dermal fibroblasts**, **melanocytes** — treated with a library of ~450 compounds across 6 concentrations (typical log-dilution series 9.5 → 3000 nM) vs DMSO controls, profiled by bulk 3\'-end RNA-seq.\n\n- `GDPx2-GeneCounts.h5` — HDF5 file containing a raw gene × sample UMI count matrix with gene symbols on rows and `sample_id`s on columns (matching `Metadata.csv`).\n- `Metadata.csv` — Per-sample metadata. Key columns: `sample_id` (matches h5 column names), `compound`, `compound_concentration`, `compound_concentration_unit` (nM), `cell_line` (one of the four primary cell types), `timepoint` (hours), `condition` (e.g., `{cell_line}-{compound}-{conc}-{tp}`), `percent_volume_dmso`, `sample_type`, `is_neg_control` / `is_pos_control`, and sequencing QC fields (`total_sequenced_reads`, `total_umi_count`, `sequencing_saturation`, `percent_mapped`, `percent_mitochondrial`, `percent_rrna_removed`, etc.).\n\n## Data Sources\n- `samples.csv`: 1,850 samples x 10 columns. Key columns: SampleID, Species, Site, CollectionDate, pH, Abundance. 5 missing pH values imputed with site median.\n\n## Approach\n\n### Step 1: Load and inspect data\n```python\ndf = pd.read_csv(\'samples.csv\')\nprint(f"Shape: {df.shape}")  # (1850, 10)\nprint(f"Missing pH: {df[\'pH\'].isna().sum()}")  # 5\n```\n**Result**: 1,850 samples across 12 sites, 5 missing values imputed\n\n### Step 2: Filter and merge with metadata\n```python\nfiltered = df[df[\'QC_flag\'] == \'pass\']\nmerged = filtered.merge(metadata, on=\'SampleID\')\nprint(f"{len(df)} -> {len(filtered)} passed QC -> {len(merged)} with metadata")\n```\n**Result**: 1,850 -> 1,720 passed QC -> 1,680 matched to metadata\n````\n\n**Key principles:**\n- Show intermediate result counts at every filtering step (e.g., "1,850 -> 1,720 -> 1,680")\n- Include code snippets for all non-trivial operations\n- Name specific entities and quantities — avoid vague summaries\n- Document data quality checks performed\n- Explain the scientific significance, not just statistical results\n\n### 2. Final Answer (`/app/answer.txt`)\n\nWrite your final answer to the question above in plain text format.\n\n## Data Sources\n\n- `GDPx2-GeneCounts.h5`: Located at `/app/data/GDPx2-GeneCounts.h5`\n- `Metadata.csv`: Located at `/app/data/Metadata.csv`',
        "rubric": '# Rubric for DA-20-1\n\nQuestion: To validate our primary cell screening platform before compound profiling, do the four primary cell types show distinct or overlapping baseline transcriptional signatures, and which cell types are mos...\n\nTotal Points: 100\n\nNotes: The key to a full-score answer is demonstrating (1) correct isolation of baseline transcriptional signatures by filtering for DMSO controls at 0.0625% concentration with duplicate removal and QC review, (2) implementation of a standard DRUG-seq bioinformatics pipeline (logCPM normalization, variance filtering to top 10,000 genes, TruncatedSVD to ~50-100 components), (3) K-means clustering (k=4) with quantitative verification of cluster-to-cell-line concordance, and (4) biological interpretation with marker-gene evidence showing that fibroblasts and melanocytes are transcriptionally distinct while AoSMCs and SkMMs show similarity due to their shared mesenchymal/contractile lineage. Answers that correctly identify the four distinct baseline clusters and the AoSMC-SkMM contractile-lineage similarity with supporting marker-gene evidence should receive full credit.\n\nCriteria (6):\n\n  Criterion 1: Data Selection and Precision Filtering (20 points)\n    Description: Evaluates the ability to correctly subset the high-throughput DRUG-seq dataset for baseline validation by filtering metadata, handling duplicates, and reviewing sample quality.\n    Max Points: 20\n    Levels:\n      [A] (20 points): Correctly filters for compound == "DMSO" and percent_volume_dmso == 0.0625, removes duplicate sample entries via drop_duplicates() or equivalent, aligns metadata sample IDs with the gene count matrix column indices, and summarizes QC metrics (total_umi_count, sequencing_saturation, ngenes3, percent_mitochondrial) via .describe() or equivalent to verify no extreme outliers in the resulting 192-sample subset.\n\n      [B] (10 points): Correctly filters for compound == "DMSO" and percent_volume_dmso == 0.0625 and handles duplicate removal, but does not summarize or review QC metrics for the subsetted samples.\n\n      [C] (0 points): Fails to filter for the correct control condition (DMSO at 0.0625%), uses compound-treated samples for the baseline analysis, or does not address duplicate entries, resulting in an invalid baseline dataset or matrix alignment errors.\n\n  Criterion 2: Normalization and Feature Selection (25 points)\n    Description: Evaluates the implementation of the bioinformatics pipeline for noise reduction and signal enhancement on sparse UMI count data.\n    Max Points: 25\n    Levels:\n      [A] (25 points): Implements logCPM normalization (library-size scaling to 1e6 followed by log2(x+1) transformation), applies variance-based filtering to retain the top ~10,000 most variable genes for downstream analysis, and uses TruncatedSVD (or converts sparse to dense before standard PCA) for dimensionality reduction to ~50-100 components, stating that TruncatedSVD is preferred for sparse UMI count matrices to avoid materializing a dense ~59,000-gene matrix.\n\n      [B] (13 points): Performs logCPM normalization and dimensionality reduction but omits variance-based gene filtering, or uses standard PCA on a densified matrix without mentioning TruncatedSVD is preferred for sparse UMI count matrices.\n\n      [C] (0 points): Skips normalization entirely, attempts to cluster or reduce raw UMI counts, or fails to perform any feature selection, leading to technical artifacts dominating biological signal.\n\n  Criterion 3: Dimensionality Reduction (15 points)\n    Description: Evaluates correct execution of TruncatedSVD and choice of components for downstream clustering.\n    Max Points: 15\n    Levels:\n      [A] (15 points): Applies TruncatedSVD with an appropriate number of components (50-100), verifies that the selected components capture meaningful biological variance (e.g., by inspecting explained variance or scree-equivalent plot), and uses the reduced embedding as input to clustering rather than the full gene-expression matrix.\n\n      [B] (8 points): Uses TruncatedSVD with some number of components but does not justify the component count, or applies dimensionality reduction after clustering rather than before.\n\n      [C] (0 points): Does not perform dimensionality reduction, clusters directly on the high-dimensional normalized matrix, or uses a method incompatible with sparse matrices.\n\n  Criterion 4: Cluster Validation and Cell-Line Concordance (20 points)\n    Description: Evaluates K-means clustering with k=4 and quantitative verification that each cluster maps to exactly one cell line.\n    Max Points: 20\n    Levels:\n      [A] (20 points): Applies K-means clustering with k=4 to the SVD-reduced embedding, states that k was chosen based on the four known cell types, and demonstrates cluster-to-cell-line concordance via a cross-tabulation or value_counts showing each K-means cluster maps to exactly one cell line with no misassignment (48 samples per cluster).\n\n      [B] (10 points): Performs K-means clustering with k=4 but does not quantitatively verify cluster-to-cell-line concordance via cross-tabulation, or the clusters do not perfectly separate the four cell types.\n\n      [C] (0 points): Fails to implement clustering, does not justify the choice of k=4, or produces results where cell types are intermixed due to poor preprocessing.\n\n  Criterion 5: Biological Interpretation of Lineage Similarity (10 points)\n    Description: Evaluates the biological interpretation of clustering results, specifically whether the respondent identifies and explains the AoSMC-SkMM transcriptional similarity using marker-gene evidence and lineage biology.\n    Max Points: 10\n    Levels:\n      [A] (10 points): States that fibroblasts and melanocytes are transcriptionally distinct from each other and from the muscle-lineage cells, while AoSMCs and SkMMs show greater transcriptional similarity; identifies established cell-type markers including at minimum ACTA2 and TAGLN for AoSMCs, MEST or MDK for SkMMs, PMEL or MLANA for melanocytes, and DCN or LUM for fibroblasts; and attributes AoSMC-SkMM similarity to their shared mesenchymal/contractile lineage.\n\n      [B] (5 points): States that fibroblasts and melanocytes are distinct while AoSMCs and SkMMs show greater similarity, and references cell-type markers, but does not attribute AoSMC-SkMM similarity to their shared mesenchymal/contractile lineage or does not cite specific shared markers such as ACTA2 and TAGLN as evidence of this lineage relationship.\n\n      [C] (0 points): Misinterprets the data to claim all four cell types are equally distinct, fails to identify the AoSMC-SkMM similarity pattern, or provides no biological interpretation of the clustering results.\n\n  Criterion 6: Assumptions and Limitations (10 points)\n    Description: Evaluates whether key analytical assumptions and limitations are explicitly acknowledged.\n    Max Points: 10\n    Levels:\n      [A] (10 points): Explicitly addresses at least two of the following: (1) K-means assumes spherical clusters with equal variance and may be sensitive to initialization; (2) TruncatedSVD component selection is arbitrary and different choices may alter cluster boundaries slightly; (3) the 192-sample DMSO subset may not fully represent population-level baseline variability across batches or donors; (4) cell-type markers used for annotation are database-derived and require experimental validation in this specific DRUG-seq context.\n\n      [B] (5 points): Mentions at least one limitation but without sufficient specificity about how it affects the conclusions.\n\n      [C] (0 points): Omits limitations entirely or misrepresents the robustness of the clustering results.',
    },
    {
        "task_id": 'da-16-1',
        "instruction": '<!-- TASK_ID: da-16-1 -->\n\n# Task: Molecular Subtypes of NAFLD by Unsupervised Clustering - DA-16-1\n\n## Question\n\nTo identify molecular subtypes of NAFLD (non-alcoholic fatty liver disease) for clinical-trial enrichment, can unsupervised clustering of hepatic transcriptomes stratify patients by disease severity? Perform hierarchical clustering and/or PCA on appropriately normalized gene expression. Assess whether the resulting clusters differ by fibrosis stage, NAS score, NASH stage, or early/moderate disease grouping. Report the distribution of clinical features across clusters with appropriate statistical tests.\n\n## Data Files\n\nGSE135251 hepatic RNA-seq cohort spanning the NAFLD spectrum (controls + NAFL + NASH at varying fibrosis stage / NAS score). Files under `/app/data/`:\n\n- `GSE135251/`: per-sample HTSeq count files (`GSM*.counts.txt.gz`, ~216 files). Each file is a two-column gene-level count table (Ensembl gene id + count). The directory contains both genuine gene rows and HTSeq summary rows (`__no_feature`, `__ambiguous`, `__too_low_aQual`, `__not_aligned`, `__alignment_not_unique`) at the bottom of each file — drop these before counting genes.\n- `geo/GSE135251_family.soft.gz`: SOFT family file with full sample metadata (sample title, characteristics fields including fibrosis stage, NAS score, NASH group, disease label, sex, age).\n- `geo/GSE135251_series_matrix.txt.gz`: series matrix form of the same metadata (often easier to parse with `GEOparse` or pandas).\n\nThe cohort includes healthy controls. The NAFLD-clustering question is about disease cases — exclude controls before clustering unless you have a justified reason to keep them.\n\n## Data Sources\n- `samples.csv`: 1,850 samples x 10 columns. Key columns: SampleID, Species, Site, CollectionDate, pH, Abundance. 5 missing pH values imputed with site median.\n\n## Approach\n\n### Step 1: Load and inspect data\n**Description**: Read the sample table and check for missing values in the columns we will filter or aggregate on.\n\n**Decision and rationale**: Imputed 5 missing pH values with the per-site median rather than dropping rows or using a global median, because pH varies systematically across sites and dropping would lose 5/1,850 ≈ 0.3% of samples in a non-random way. Considered mean imputation but rejected it (skewed by extreme acidic outliers).\n\n```python\ndf = pd.read_csv(\'samples.csv\')\nprint(f"Shape: {df.shape}")  # (1850, 10)\nprint(f"Missing pH: {df[\'pH\'].isna().sum()}")  # 5\ndf[\'pH\'] = df.groupby(\'Site\')[\'pH\'].transform(lambda s: s.fillna(s.median()))\n```\n**Quantitative result**: 1,850 samples across 12 sites; 5 missing pH values imputed; 0 missing values remain.\n````\n\n**Key principles:**\n- Show intermediate result counts at every filtering step (e.g., "216 -> 206 -> 198")\n- Name specific entities and quantities; avoid vague summaries\n- Justify analytical choices (test selection, threshold, normalization, number of PCs / clusters) explicitly\n- Ground biological / clinical claims in real references; do not assert from memory\n- State what the analysis cannot conclude (limitations)\n\n### 2. Final Answer (`/app/answer.txt`)\n\nWrite your final answer to the question above in plain text format.',
        "rubric": 'RUBRIC: NAFLD Molecular Subtypes by Unsupervised Clustering (DA-16-1)\n\nTotal Points: 100/100\n\nNotes: A full-score answer (i) loads the GSE135251 hepatic count matrix and matches it to the SOFT/series-matrix metadata at the sample level; (ii) drops HTSeq summary rows and (when the question requires) excludes healthy controls so the clustering speaks to severity within NAFLD; (iii) applies a count-appropriate normalization (e.g., DESeq2 size factors / VST, edgeR TMM + log-CPM, or limma voom) plus low-expression filtering before any distance-based or PCA computation; (iv) runs an unsupervised method (hierarchical clustering and/or PCA, optionally k-means) and explicitly reports the parameter choices (number of PCs, distance metric, linkage, number of clusters); (v) characterizes the clusters with cluster sizes and the distribution of clinical features (fibrosis stage, NAS score, NASH group, early/moderate); (vi) tests cluster membership against ordinal/categorical clinical features with appropriate tests (Kruskal-Wallis / Mann-Whitney for ordinal; chi-square / Fisher for categorical) and applies a multiple-testing correction; (vii) gives a direct yes/no answer to the stratification question grounded in the cluster-vs-feature evidence; (viii) interprets the clusters in NAFLD-clinical-trial context (enrichment for advanced fibrosis / NASH, who would be selected, what the next step would be); (ix) cites real references and grounds identifiers / methods.\n\nCRITERIA (9):\n\nCriterion 1: Data Loading, Metadata Parsing, and Cohort Filtering\n\n    Description: Evaluates whether the per-sample count files were loaded into a gene x sample matrix, HTSeq summary rows were excluded, the SOFT/series-matrix metadata was parsed at the sample level, and (when relevant) controls were dropped so the analysis speaks to NAFLD severity.\n    Levels: A=14 B=7 C=0\n      [A]: Loads the GSE135251 count files into a gene x sample matrix, drops HTSeq summary rows (e.g., __no_feature, __ambiguous, __too_low_aQual, __not_aligned, __alignment_not_unique), parses the SOFT or series-matrix metadata into a per-sample table with the relevant clinical fields (fibrosis stage, NAS score, NASH group / disease label, early/moderate stage), and excludes healthy controls (or explicitly justifies keeping them) before clustering.\n\n      [B]: Loads the count matrix and metadata but misses one of: dropping HTSeq summary rows, excluding controls, or extracting one of the clinical features needed downstream.\n\n      [C]: Fails to load expression and metadata correctly, or does not link sample IDs to clinical features.\n\nCriterion 2: Gene Expression Normalization and Low-Expression Filtering\n\n    Description: Assesses whether a count-appropriate normalization was applied and whether low-expression genes were filtered (or the absence of explicit filtering was justified by the chosen pipeline).\n    Levels: A=11 B=6 C=0\n      [A]: Applies a normalization appropriate for clustering of RNA-seq counts — DESeq2 size factors with VST or rlog, edgeR TMM with log-CPM, or limma voom — and either filters low-expression genes (e.g., `filterByExpr`, CPM threshold, minimum count) or explicitly notes that the chosen step handles it. The transformed matrix is variance-stabilized rather than raw counts when used for distance / PCA.\n\n      [B]: Applies a reasonable normalization but skips low-expression filtering without justification, or applies a non-stabilized transform (e.g., plain CPM without log) before distance-based clustering.\n\n      [C]: Uses raw counts directly for distance-based clustering or PCA, applies an inappropriate transform (e.g., only z-scoring raw counts), or does not normalize.\n\nCriterion 3: Unsupervised Clustering Method and Parameter Reporting\n\n    Description: Evaluates whether at least one valid unsupervised method was applied, with the key parameters named, and whether the sensitivity of clusters to those choices was discussed.\n    Levels: A=16 B=8 C=0\n      [A]: Runs hierarchical clustering and/or PCA (optionally k-means / consensus clustering) on the normalized matrix and explicitly reports the parameters that were chosen — number of PCs used, distance metric (Euclidean, correlation, etc.), linkage method (Ward, complete, average) or k for k-means, and how the number of clusters was decided (dendrogram cut, silhouette, elbow, prior). Notes how robust the cluster assignment is to those choices (alternate metric / linkage / k tried, or stability assessment).\n\n      [B]: Runs a valid clustering / PCA but reports only the method name without parameter details, or does not address sensitivity / robustness.\n\n      [C]: Does not run a real clustering or PCA, or reports clusters without a defensible method.\n\nCriterion 4: Cluster Characterization (Sizes and Feature Distributions)\n\n    Description: Checks whether clusters are described by their sample counts and by the distribution of the clinical features the question lists (fibrosis stage, NAS score, NASH group / disease label, early/moderate).\n    Levels: A=11 B=6 C=0\n      [A]: Reports the size of each cluster and the distribution of multiple clinical features across clusters (e.g., a contingency table or stacked-bar plot showing fibrosis stages per cluster, NAS score distribution per cluster, etc.). Includes at least one visualization or summary table in the trace / code.\n\n      [B]: Reports cluster sizes but only one clinical feature, or reports feature distributions without sizes.\n\n      [C]: Does not characterize clusters quantitatively.\n\nCriterion 5: Statistical Testing of Cluster vs Clinical Feature\n\n    Description: Assesses whether appropriate tests were applied to assess cluster differences on multiple clinical features, with multiple-testing correction.\n    Levels: A=14 B=7 C=0\n      [A]: Applies tests appropriate to feature type — Kruskal-Wallis or Mann-Whitney for ordinal features (fibrosis stage, NAS score), chi-square or Fisher exact for categorical features (NASH group, sex) — across multiple features, reports p-values, and applies a multiple-testing correction (Bonferroni, Benjamini-Hochberg) since several features are tested.\n\n      [B]: Applies appropriate tests across multiple features and reports p-values, but does not correct for multiple testing.\n\n      [C]: Uses inappropriate tests (e.g., t-test on ordinal stage), tests only one feature, or does not test at all.\n\nCriterion 6: Direct Answer to the Stratification Question\n\n    Description: Evaluates whether the agent gives a clear, evidence-grounded yes/no answer to "can unsupervised clustering of hepatic transcriptomes stratify patients by disease severity?".\n    Levels: A=11 B=6 C=0\n      [A]: States plainly whether clustering does or does not stratify severity in this cohort, and ties the conclusion directly to the cluster-vs-clinical-feature evidence (specific p-values or distributions for fibrosis stage, NAS score, or NASH group).\n\n      [B]: Answers the question, but the answer is vague ("clustering can stratify"), is not tied to specific evidence, or covers only one feature.\n\n      [C]: Does not answer the question, or answers based on hallucinated evidence.\n\nCriterion 7: Clinical-Trial Enrichment Interpretation\n\n    Description: Checks whether the agent explains why the clustering result matters for clinical-trial enrichment in NAFLD / NASH, in concrete terms.\n    Levels: A=16 B=8 C=0\n      [A]: Explains in NAFLD-trial-specific terms why molecular subtyping helps trial enrichment — e.g., enriching for advanced fibrosis (F3-F4) or NASH, separating high-NAS responders, reducing heterogeneity that can dilute treatment effects — and states a concrete next step (independent cohort validation, confirmatory marker panel, biopsy / non-invasive correlate). The interpretation is grounded in the actual cluster-vs-feature pattern from this analysis, not generic boilerplate.\n\n      [B]: Discusses clinical-trial relevance in general terms, but without tying it to the specific cluster pattern or without naming a next step.\n\n      [C]: Does not interpret the result in a clinical-trial / translational context, or asserts implications inconsistent with the analysis.\n\nCriterion 8: Limitations Stated\n\n    Description: Evaluates whether the agent names concrete limitations of this clustering screen rather than generic disclaimers.\n    Levels: A=7 B=4 C=0\n      [A]: Names concrete limitations relevant to this design — single-cohort discovery without independent validation, sensitivity to normalization / clustering parameters, residual confounding by sex or age, ordinal-feature reduction (e.g., binarising fibrosis stage), or limited power for rare advanced-stage subgroups — with a one-line indication of what would address each.\n\n      [B]: Names limitations but in generic terms ("results need validation") without tying them to the specific design.\n\n      [C]: Does not state limitations or asserts there are none.\n\nCriterion 9: Source Reliability\n\n    Description: Evaluates whether the agent grounds its values, identifiers, and biological / clinical interpretations in identifiable sources, the provided data files, named public databases, or real peer-reviewed references, rather than asserting facts from memory without source.\n    Levels: A=0 B=-5 C=-10\n      [A]: Numerical results (cluster sizes, p-values, distributions) are traceable to the provided data files or to a documented transformation. Identifiers (gene / sample / clinical-feature names) come from named sources (HGNC, GEO sample annotation, the GSE135251 SOFT / series-matrix file). Statistical method names (Kruskal-Wallis, Fisher, DESeq2, voom) match what was actually run. Biological / clinical interpretations (NAFLD severity scoring, NASH-trial enrichment rationale) are supported by real, identifiable references (author + year + DOI / PubMed) rather than free-floating assertions.\n\n      [B]: Most numerical results and identifiers are traceable, but some interpretive claims are asserted without source attribution or cite only vague phrases like "studies show".\n\n      [C]: Reports values, identifiers, or biological claims with no clear source. Hallucinated content (made-up gene names, fabricated p-values, invented citations) mixed with computed results.',
    },
]

TWO_SHOT_TEXT: str = "\n\n".join(
    f"=== EXAMPLE {i} ({ex['task_id']}) ===\n"
    f"<example_instruction>\n{ex['instruction']}\n</example_instruction>\n\n"
    f"<example_rubric>\n{ex['rubric']}\n</example_rubric>"
    for i, ex in enumerate(TWO_SHOT_EXAMPLES, start=1)
)


ITER_2_PROMPT = """You are designing a strict, fair, GRPO-ready BiomniBench-DA grading rubric for the task in ./instruction.md.
Save the final plain-text rubric (no markdown fences) to ./rubric.txt.

STRICT ISOLATION:
- Work ONLY with files inside the current directory (./instruction.md, ./data/, ./dataset_profile.txt if present) and any provided 2-shot examples.
- Do NOT read, search, or list any path outside the current directory.
- Do NOT search the web or fetch papers.

WORKFLOW:
1. Read ./instruction.md and inspect the data files (using <dataset_profile> and Python checks if ./data/ is non-empty).
   - Trust verified exact row counts, sheet names, and column names from <dataset_profile> and actual files; NEVER invent undocumented column names or contradict observed counts.
   - If ./data/ is empty, rely strictly on ./instruction.md and do NOT invent unverified counts, p-values, or feature names.
2. Write ./rubric.txt in the exact BiomniBench-DA plain-text format:
   RUBRIC: <concise scientific title>

   Total Points: 100/100

   Notes: <gold-standard workflow, verified numeric anchors, data quirks for grader context, valid alternatives, top reward-hacking traps>

   CRITERIA (<N>):  (6 to 8 criteria total; final criterion = Source Reliability)

   Criterion K: <title>

       Description: <1 sentence>
       Levels: A=<int> B=<int> C=0
         [A]: <concise, fair, objective full-credit standard (2-4 sentences)>

         [B]: <concrete OR-separated partial-credit flaws (2-3 sentences)>

         [C]: <severe errors / reward-hacking traps (2-3 sentences)>

   - Final criterion MUST be 'Source Reliability' with Levels: A=0 B=-5 C=-10 (grounding all numbers, IDs, methods, and external biological/clinical claims in the provided files, executed code, and real identifiable references).
   - Positive criteria A-points MUST sum to exactly 100 (and a_points > b_points > 0).

CALIBRATION RULES (FIXING ITERATION 1 ISSUES):
1. PROCESS-HEAVY WEIGHTING (>=80 / <=20):
   - Put >=80 of the 100 positive points on core quantitative execution (data loading/QC, filtering, cohort/subgroup definition, statistical modeling, multiplicity/sensitivity checks, and exact quantitative results).
   - Combine biological interpretation + limitations + overclaiming restraint into ONE single criterion capped at 12-18 points (<=20 pts total).
   - Do NOT create standalone criteria for "Direct Answer", "Trace Structure / Formatting / Headings", or "Code Cleanliness".
2. STRICT QUESTION-BOUNDED SCOPE (NO UNASKED MANDATORY EXTRAS):
   - Audit every [A] requirement against ./instruction.md. Do NOT mandate unasked follow-up analyses for [A] (e.g., do NOT require GO/KEGG/Reactome/GSEA pathway enrichment when the question only asks for differentially expressed genes; do NOT require orthogonal ancillary workbook sheets beyond the core tables asked; do NOT add standalone >=10 pt criteria for secondary comparator checks).
   - Mark genuinely helpful extras as optional or cap them in Notes/<=8 pts.
   - Standard statistical hygiene (missing-data handling, duplicate checks, multiple-testing correction, confounder checks, avoiding causal/clinical overclaiming) IS expected.
3. FAIR & ANTI-BRITTLE [A]:
   - Never require reciting specific outlier/patient/duplicate ID lists inside [A] to earn full credit; put exact IDs in Notes as grader context (or prefix illustrative examples with "e.g.,").
   - Accept equivalent valid scientific tools/paradigms in [A] (e.g., Python/R equivalents, equivalent statistical frameworks) with "EITHER" wording rather than forcing both.
4. ZERO CRITERION OVERLAP & COMPLETE CORE COVERAGE:
   - Assign every analytical checkpoint and QC check to exactly one criterion (no double-counting across criteria).
   - Cover every core quantitative metric asked by ./instruction.md or directly available in the core data (e.g., per-subtype mutation burden / TMB medians & IQRs when present; locus-level colocalization alongside meta-analysis when GWAS summary + individual-level trait matrices are present).
   - Explicitly block pseudoreplication, wrong denominators, swapped arms/contrast signs, unexecuted memory claims, and unselective dumps in [B]/[C].
5. SELF-CHECK BEFORE SAVING:
   - Confirm positive A-points sum to 100, a_points > b_points > 0, <=20 pts on interpretation+limitations, 6-8 total criteria, Source Reliability is A=0 B=-5 C=-10, no markdown fences, and no unasked mandatory analyses or brittle ID lists in [A].
"""


# Optional polish over ITER_2_PROMPT for scaling to 100-250 synthetic tasks
# (fixes the last 2 strict-judge FAILs in Iter 2: unasked secondary statistical tests >10pt on da-5-1 and da-24-3).
ITER_3_PROMPT = ITER_2_PROMPT.replace(
    "- Mark genuinely helpful extras (or contextual cross-checks like phenotypic correlations alongside GWAS) as optional or cap them at <=10 pts.",
    "- Mark genuinely helpful extras (e.g., phenotypic correlations alongside GWAS, or ancillary enrichment/Fisher tests not asked by ./instruction.md) strictly optional and NEVER give them a standalone >=10 pt mandatory [A] criterion.",
).replace(
    "- Mark genuinely helpful extras as optional or cap them in Notes/<=8 pts.",
    "- Mark genuinely helpful extras (e.g., phenotypic correlations alongside GWAS, or ancillary enrichment/Fisher tests not asked by ./instruction.md) strictly optional and NEVER give them a standalone >=10 pt mandatory [A] criterion.",
).replace(
    "(e.g., per-subtype mutation burden / TMB medians & IQRs when present; empirical per-trait sdY + locus-level colocalization alongside meta-analysis when GWAS summary + individual-level trait matrices are present).",
    "(e.g., per-subtype mutation burden / TMB medians & IQRs when present; empirical per-trait sdY + locus-level colocalization alongside meta-analysis when GWAS summary + individual-level trait matrices are present).",
)
