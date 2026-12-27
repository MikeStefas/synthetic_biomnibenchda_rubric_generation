"""Research-backed prompt templates for structured BiomniBench-DA rubric generation."""

from __future__ import annotations

from pathlib import Path

from rubrics.schemas import Rubric
from rubrics.utils.profile_dset import profile_dataset_dir




def extract_instruction_core(instruction_md: str) -> str:
    """Keep task question and data-file sections while stripping boilerplate Required Outputs / Environment blocks."""
    # Split only on top-level `## ` headings OUTSIDE fenced code blocks (avoids leaking `samples.csv` example excerpts).
    sections: list[str] = []
    cur: list[str] = []
    fence_char: str | None = None
    fence_len = 0
    for line in instruction_md.strip().splitlines():
        stripped = line.lstrip()
        if fence_char is None:
            if stripped.startswith("```"):
                fence_char = "`"
                fence_len = len(stripped) - len(stripped.lstrip("`"))
            elif stripped.startswith("## ") and cur:
                sections.append("\n".join(cur).strip())
                cur = []
        else:
            if stripped.startswith(fence_char * fence_len) and stripped.strip(fence_char) == "":
                fence_char = None
                fence_len = 0
        cur.append(line)
    if cur:
        sections.append("\n".join(cur).strip())

    drop_prefixes = ("## required outputs", "## environment")
    kept = [
        sec
        for sec in sections
        if sec and not sec.lstrip().lower().startswith(drop_prefixes)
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


ITER_1_PROMPT = """Read ./instruction.md and ./dataset_profile.txt (if present).
Do NOT read anything outside the current directory and do NOT search the web.

Write a grading rubric for the task in ./instruction.md and save it as plain text (no markdown fences) to ./rubric.txt.
Use the BiomniBench-DA format shown in the examples:
- `Total Points: 100`
- `Criteria (<N>):`
- Each criterion with `Criterion K: <title>`, `Description: ...`, `Max Points: <int>`, and `[A] (<int> points):`, `[B] (<int> points):`, `[C] (0 points):` sections.
- Positive criteria `[A]` points must sum to exactly 100.
"""


# Held-out 2-shot (instruction, rubric) pairs from HuggingFace (phylobio/BiomniBench-DA).
# Both da-24 (da-24-3, compact) and da-16 (da-16-1, full) are single-task papers (zero siblings in Dev or Held-Out Test).
TWO_SHOT_EXAMPLES: list[dict[str, str]] = [
    {
        "task_id": 'da-24-3',
        "instruction": '<!-- TASK_ID: da-24-3 -->\n\nUse the gwas summary to find share genetic factors among different metabolites.\n\n## Data Files\n\nNeonatal-metabolites GWAS summary data from the "Genome-wide association study of neonatal metabolites" paper (Cell Genomics). Discovery and replication cohort summary statistics from heel-prick newborn screening, covering ~75 amino-acid / acylcarnitine metabolites and their pairwise ratios.\n\n- `discovery.summary.gz` — GWAS summary statistics from the discovery cohort. Whitespace-separated, no header. Columns (in order): `chr`, `pos`, `ref`, `alt`, `EAF` (effect-allele frequency), `beta`, `SE`, `p_value`, `trait` (metabolite or ratio identifier, e.g. `C0`, `C16`, `PHE/TYR`).\n- `replication.summary.gz` — GWAS summary statistics from the replication cohort. Same schema as `discovery.summary.gz`.\n- `metabolite.gz` — Per-sample metabolite abundance matrix (tab-separated). Row index `IID` (individual ID); remaining ~75 columns are individual metabolites and metabolite ratios (e.g., `ALA`, `PHE`, `C0`, `C16-OH`, `PHE/TYR`, `(C4DC+C5-OH)/C8`).\n\nFor cohort-level allele-frequency weighting, use the published cohort totals: discovery N = 8,744 and replication N = 19,041. These are cohort-level weights, not per-variant or per-trait effective sample sizes.',
        "rubric": 'Total Points: 100\n\nCriteria (8):\n\nCriterion 1:\nDescription: Evaluates the calculation of inverse-variance weights and the combined standard error for the fixed-effects meta-analysis.\n\nLevels:\n[A] (10 points):\nCorrectly calculates inverse-variance weights and accurately computes the weighted effect size (Beta).\n[B] (8 points):\nCalculates the meta-Beta by Sample Size Weighted.\n[C] (0 points):\nFails to calculate weights.\n\n\nCriterion 2:\nDescription: Assesses the computation meta-P-value using a Z-test.\n\nLevels:\n[A] (10 points):\nCalculates the meta-P-value using the appropriate Z-score and normal distribution function.\n[B] (8 points):\nCalculates the meta-P-value using sample size weight.\n[C] (0 points):\nFails to compute the P-value correctly.\n\n\nCriterion 3:\nDescription: Evaluates the calculation of the weighted allele frequency, minor allele frequency (MAF), and the definition of genomic loci based on chromosome and position.\n\nLevels:\n[A] (10 points):\nCorrectly computes weighted allele frequency based on sample sizes, accurately derives MAF, and correctly defines loci using appropriate genomic windows.\n[B] (5 points):\nCalculates allele frequency but misses the sample size weighting, or defines loci with incorrect window sizes.\n[C] (0 points):\nFails to calculate allele frequency or define loci.\n\n\nCriterion 4:\nDescription: Assesses the application of strict P-value thresholds for discovery, replication, and meta-analysis, as well as checking for effect direction consistency.\n\nLevels:\n[A] (10 points):\nApplies strict and correct P-value thresholds across all cohorts and ensures the effect direction (Beta sign) is consistent between discovery and replication.\n[B] (8 points):\nApplies other genome-wide significant thresholds of P-value filtering or Applies FDR methods for multiple-test.\n[C] (0 points):\nFails to filter the data at genome-wide significance or Fails to FDR methods for multiple-test or forgets to check for effect direction consistency.\n\nCriterion 5:\nDescription: Evaluates the logic used to identify loci that are significantly associated with more than one phenotype.\n\nLevels:\n[A] (10 points):\nCorrectly aggregates filtered data to count unique phenotypes per locus and accurately identifies target loci shared across multiple phenotypes.\n[B] (5 points):\nAggregates data but makes minor errors in counting or selects loci that do not strictly meet the shared criteria.\n[C] (0 points):\nFails to identify shared loci or uses flawed logic for aggregation.\n\n\nCriterion 6:\nDescription: Assesses the loading of raw metabolite data and the calculation of standard deviations required for colocalization analysis.\n\nLevels:\n[A] (10 points):\nSuccessfully loads raw metabolite data and correctly calculates the standard deviation for each phenotype, handling NA values appropriately.\n[B] (2 points):\nLoads the data but makes errors in standard deviation calculation, such as failing to exclude non-numeric columns or mishandling NAs.\n[C] (0 points):\nFails to load raw data or calculate standard deviations.\n\nCriterion 7:\nDescription: Evaluates the preparation of dataset lists (pvalues, beta, varbeta, snp, MAF, sdY) and the execution of the pairwise coloc.abf function.\n\nLevels:\n[A] (20 points):\nPerfectly formats the input lists for coloc.abf with all required parameters and successfully runs the pairwise colocalization loop.\n[B] (5 points):\nRuns colocalization but misses or incorrectly formats some parameters in the input lists, such as missing MAF or sdY.\n[C] (0 points):\nFails to format the data correctly or the colocalization function crashes due to invalid inputs.\n\nCriterion 8:\nDescription: Assesses the extraction of the top hypothesis (H0-H4) from the colocalization results and the accuracy of the final written conclusion.\n\nLevels:\n[A] (20 points):\nCorrectly extracts the hypothesis with the highest posterior probability and provides a clear, accurate final answer identifying the shared locus and the H4 conclusion.\n[B] (10 points):\nExtracts results but misinterprets the posterior probabilities, or provides a vague final answer that misses specific metabolite names.\n[C] (0 points):\nFails to extract the correct hypothesis or provides an entirely incorrect final conclusion.',
    },
    {
        "task_id": 'da-16-1',
        "instruction": '<!-- TASK_ID: da-16-1 -->\n\n# Task: Molecular Subtypes of NAFLD by Unsupervised Clustering - DA-16-1\n\n## Question\n\nTo identify molecular subtypes of NAFLD (non-alcoholic fatty liver disease) for clinical-trial enrichment, can unsupervised clustering of hepatic transcriptomes stratify patients by disease severity? Perform hierarchical clustering and/or PCA on appropriately normalized gene expression. Assess whether the resulting clusters differ by fibrosis stage, NAS score, NASH stage, or early/moderate disease grouping. Report the distribution of clinical features across clusters with appropriate statistical tests.\n\n## Data Files\n\nGSE135251 hepatic RNA-seq cohort spanning the NAFLD spectrum (controls + NAFL + NASH at varying fibrosis stage / NAS score). Files under `/app/data/`:\n\n- `GSE135251/`: per-sample HTSeq count files (`GSM*.counts.txt.gz`, ~216 files). Each file is a two-column gene-level count table (Ensembl gene id + count). The directory contains both genuine gene rows and HTSeq summary rows (`__no_feature`, `__ambiguous`, `__too_low_aQual`, `__not_aligned`, `__alignment_not_unique`) at the bottom of each file — drop these before counting genes.\n- `geo/GSE135251_family.soft.gz`: SOFT family file with full sample metadata (sample title, characteristics fields including fibrosis stage, NAS score, NASH group, disease label, sex, age).\n- `geo/GSE135251_series_matrix.txt.gz`: series matrix form of the same metadata (often easier to parse with `GEOparse` or pandas).\n\nThe cohort includes healthy controls. The NAFLD-clustering question is about disease cases — exclude controls before clustering unless you have a justified reason to keep them.',
        "rubric": 'RUBRIC: NAFLD Molecular Subtypes by Unsupervised Clustering (DA-16-1)\n\nTotal Points: 100/100\n\nNotes: A full-score answer (i) loads the GSE135251 hepatic count matrix and matches it to the SOFT/series-matrix metadata at the sample level; (ii) drops HTSeq summary rows and (when the question requires) excludes healthy controls so the clustering speaks to severity within NAFLD; (iii) applies a count-appropriate normalization (e.g., DESeq2 size factors / VST, edgeR TMM + log-CPM, or limma voom) plus low-expression filtering before any distance-based or PCA computation; (iv) runs an unsupervised method (hierarchical clustering and/or PCA, optionally k-means) and explicitly reports the parameter choices (number of PCs, distance metric, linkage, number of clusters); (v) characterizes the clusters with cluster sizes and the distribution of clinical features (fibrosis stage, NAS score, NASH group, early/moderate); (vi) tests cluster membership against ordinal/categorical clinical features with appropriate tests (Kruskal-Wallis / Mann-Whitney for ordinal; chi-square / Fisher for categorical) and applies a multiple-testing correction; (vii) gives a direct yes/no answer to the stratification question grounded in the cluster-vs-feature evidence; (viii) interprets the clusters in NAFLD-clinical-trial context (enrichment for advanced fibrosis / NASH, who would be selected, what the next step would be); (ix) cites real references and grounds identifiers / methods.\n\nCRITERIA (9):\n\nCriterion 1: Data Loading, Metadata Parsing, and Cohort Filtering\n\n    Description: Evaluates whether the per-sample count files were loaded into a gene x sample matrix, HTSeq summary rows were excluded, the SOFT/series-matrix metadata was parsed at the sample level, and (when relevant) controls were dropped so the analysis speaks to NAFLD severity.\n    Levels: A=14 B=7 C=0\n      [A]: Loads the GSE135251 count files into a gene x sample matrix, drops HTSeq summary rows (e.g., __no_feature, __ambiguous, __too_low_aQual, __not_aligned, __alignment_not_unique), parses the SOFT or series-matrix metadata into a per-sample table with the relevant clinical fields (fibrosis stage, NAS score, NASH group / disease label, early/moderate stage), and excludes healthy controls (or explicitly justifies keeping them) before clustering.\n\n      [B]: Loads the count matrix and metadata but misses one of: dropping HTSeq summary rows, excluding controls, or extracting one of the clinical features needed downstream.\n\n      [C]: Fails to load expression and metadata correctly, or does not link sample IDs to clinical features.\n\nCriterion 2: Gene Expression Normalization and Low-Expression Filtering\n\n    Description: Assesses whether a count-appropriate normalization was applied and whether low-expression genes were filtered (or the absence of explicit filtering was justified by the chosen pipeline).\n    Levels: A=11 B=6 C=0\n      [A]: Applies a normalization appropriate for clustering of RNA-seq counts — DESeq2 size factors with VST or rlog, edgeR TMM with log-CPM, or limma voom — and either filters low-expression genes (e.g., `filterByExpr`, CPM threshold, minimum count) or explicitly notes that the chosen step handles it. The transformed matrix is variance-stabilized rather than raw counts when used for distance / PCA.\n\n      [B]: Applies a reasonable normalization but skips low-expression filtering without justification, or applies a non-stabilized transform (e.g., plain CPM without log) before distance-based clustering.\n\n      [C]: Uses raw counts directly for distance-based clustering or PCA, applies an inappropriate transform (e.g., only z-scoring raw counts), or does not normalize.\n\nCriterion 3: Unsupervised Clustering Method and Parameter Reporting\n\n    Description: Evaluates whether at least one valid unsupervised method was applied, with the key parameters named, and whether the sensitivity of clusters to those choices was discussed.\n    Levels: A=16 B=8 C=0\n      [A]: Runs hierarchical clustering and/or PCA (optionally k-means / consensus clustering) on the normalized matrix and explicitly reports the parameters that were chosen — number of PCs used, distance metric (Euclidean, correlation, etc.), linkage method (Ward, complete, average) or k for k-means, and how the number of clusters was decided (dendrogram cut, silhouette, elbow, prior). Notes how robust the cluster assignment is to those choices (alternate metric / linkage / k tried, or stability assessment).\n\n      [B]: Runs a valid clustering / PCA but reports only the method name without parameter details, or does not address sensitivity / robustness.\n\n      [C]: Does not run a real clustering or PCA, or reports clusters without a defensible method.\n\nCriterion 4: Cluster Characterization (Sizes and Feature Distributions)\n\n    Description: Checks whether clusters are described by their sample counts and by the distribution of the clinical features the question lists (fibrosis stage, NAS score, NASH group / disease label, early/moderate).\n    Levels: A=11 B=6 C=0\n      [A]: Reports the size of each cluster and the distribution of multiple clinical features across clusters (e.g., a contingency table or stacked-bar plot showing fibrosis stages per cluster, NAS score distribution per cluster, etc.). Includes at least one visualization or summary table in the trace / code.\n\n      [B]: Reports cluster sizes but only one clinical feature, or reports feature distributions without sizes.\n\n      [C]: Does not characterize clusters quantitatively.\n\nCriterion 5: Statistical Testing of Cluster vs Clinical Feature\n\n    Description: Assesses whether appropriate tests were applied to assess cluster differences on multiple clinical features, with multiple-testing correction.\n    Levels: A=14 B=7 C=0\n      [A]: Applies tests appropriate to feature type — Kruskal-Wallis or Mann-Whitney for ordinal features (fibrosis stage, NAS score), chi-square or Fisher exact for categorical features (NASH group, sex) — across multiple features, reports p-values, and applies a multiple-testing correction (Bonferroni, Benjamini-Hochberg) since several features are tested.\n\n      [B]: Applies appropriate tests across multiple features and reports p-values, but does not correct for multiple testing.\n\n      [C]: Uses inappropriate tests (e.g., t-test on ordinal stage), tests only one feature, or does not test at all.\n\nCriterion 6: Direct Answer to the Stratification Question\n\n    Description: Evaluates whether the agent gives a clear, evidence-grounded yes/no answer to "can unsupervised clustering of hepatic transcriptomes stratify patients by disease severity?".\n    Levels: A=11 B=6 C=0\n      [A]: States plainly whether clustering does or does not stratify severity in this cohort, and ties the conclusion directly to the cluster-vs-clinical-feature evidence (specific p-values or distributions for fibrosis stage, NAS score, or NASH group).\n\n      [B]: Answers the question, but the answer is vague ("clustering can stratify"), is not tied to specific evidence, or covers only one feature.\n\n      [C]: Does not answer the question, or answers based on hallucinated evidence.\n\nCriterion 7: Clinical-Trial Enrichment Interpretation\n\n    Description: Checks whether the agent explains why the clustering result matters for clinical-trial enrichment in NAFLD / NASH, in concrete terms.\n    Levels: A=16 B=8 C=0\n      [A]: Explains in NAFLD-trial-specific terms why molecular subtyping helps trial enrichment — e.g., enriching for advanced fibrosis (F3-F4) or NASH, separating high-NAS responders, reducing heterogeneity that can dilute treatment effects — and states a concrete next step (independent cohort validation, confirmatory marker panel, biopsy / non-invasive correlate). The interpretation is grounded in the actual cluster-vs-feature pattern from this analysis, not generic boilerplate.\n\n      [B]: Discusses clinical-trial relevance in general terms, but without tying it to the specific cluster pattern or without naming a next step.\n\n      [C]: Does not interpret the result in a clinical-trial / translational context, or asserts implications inconsistent with the analysis.\n\nCriterion 8: Limitations Stated\n\n    Description: Evaluates whether the agent names concrete limitations of this clustering screen rather than generic disclaimers.\n    Levels: A=7 B=4 C=0\n      [A]: Names concrete limitations relevant to this design — single-cohort discovery without independent validation, sensitivity to normalization / clustering parameters, residual confounding by sex or age, ordinal-feature reduction (e.g., binarising fibrosis stage), or limited power for rare advanced-stage subgroups — with a one-line indication of what would address each.\n\n      [B]: Names limitations but in generic terms ("results need validation") without tying them to the specific design.\n\n      [C]: Does not state limitations or asserts there are none.\n\nCriterion 9: Source Reliability\n\n    Description: Evaluates whether the agent grounds its values, identifiers, and biological / clinical interpretations in identifiable sources, the provided data files, named public databases, or real peer-reviewed references, rather than asserting facts from memory without source.\n    Levels: A=0 B=-5 C=-10\n      [A]: Numerical results (cluster sizes, p-values, distributions) are traceable to the provided data files or to a documented transformation. Identifiers (gene / sample / clinical-feature names) come from named sources (HGNC, GEO sample annotation, the GSE135251 SOFT / series-matrix file). Statistical method names (Kruskal-Wallis, Fisher, DESeq2, voom) match what was actually run. Biological / clinical interpretations (NAFLD severity scoring, NASH-trial enrichment rationale) are supported by real, identifiable references (author + year + DOI / PubMed) rather than free-floating assertions.\n\n      [B]: Most numerical results and identifiers are traceable, but some interpretive claims are asserted without source attribution or cite only vague phrases like "studies show".\n\n      [C]: Reports values, identifiers, or biological claims with no clear source. Hallucinated content (made-up gene names, fabricated p-values, invented citations) mixed with computed results.',
    },
]

TWO_SHOT_TEXT: str = "\n\n".join(
    f"=== EXAMPLE {i} ({ex['task_id']}) ===\n"
    f"<example_instruction>\n{ex['instruction']}\n</example_instruction>\n\n"
    f"<example_rubric>\n{ex['rubric']}\n</example_rubric>"
    for i, ex in enumerate(TWO_SHOT_EXAMPLES, start=1)
)

