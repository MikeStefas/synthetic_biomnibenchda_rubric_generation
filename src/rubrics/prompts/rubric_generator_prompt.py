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


ITER_0_PROMPT = """Read ./instruction.md, ./dataset_profile.txt, and ./paper.txt (if present).
Do NOT read anything outside the current directory and do NOT search the web.

Write a grading rubric for the task in ./instruction.md and save it as plain text to ./rubric.txt.
"""


ITER_1_PROMPT = """Read ./instruction.md, ./dataset_profile.txt, and ./paper.txt (if present).
Do NOT read anything outside the current directory and do NOT search the web.

Write a grading rubric for the task in ./instruction.md and save it as plain text (no markdown fences) to ./rubric.txt.
Format:
- `Total Points: 100`
- `Criteria (<N>):`
- Each criterion with `Criterion K: <title>`, `Description: ...`, `Max Points: <int>`, and `[A] (<int> points):`, `[B] (<int> points):`, `[C] (0 points):`.
- Positive criteria `[A]` points must sum to exactly 100.
"""


ITER_2_PROMPT = """Read ./instruction.md, ./dataset_profile.txt, and ./paper.txt (if present).
Do NOT read anything outside the current directory and do NOT search the web.

Write a rigorous, reference-free BiomniBench-DA grading rubric for the task in ./instruction.md and save it as plain text (no markdown fences) to ./rubric.txt.

### Required Output Format
- Header: `Total Points: 100`
- `Notes:` — a concise 2–4 sentence unscored grader preamble summarizing the end-to-end analytical workflow, cohort/data conventions, and valid methodological alternatives. Keep it strictly consistent with the criteria below; do not introduce extra grading overrides or unverified numbers.
- `Criteria (<N>):` containing 4–8 positive criteria (`[A] > [B] > [C] = 0`, with positive `[A]` points summing to **exactly 100**) PLUS a final penalty criterion `Criterion <N>: Source Reliability` (`Max Points: 0`, `[A] (0 points):`, `[B] (-5 points):`, `[C] (-10 points):`).
- Format every criterion with:
  - `Criterion K: <title>`
  - `Description: <1–2 sentences>`
  - `Max Points: <int>`
  - `[A] (<int> points): ...`
  - `[B] (<int> points): ...`
  - `[C] (<int> points): ...`

### Scientific & Schema Grounding Rules (CRITICAL)
1. **Strict `<dataset_profile>` authority:** Treat `./instruction.md` and `./dataset_profile.txt` as the **single source of truth** for file names, sheet names, column names, allowed values, header rows, and column definitions. Use `./paper.txt` only for domain context — NEVER assign a paper's modality, table label, or filter to a file/sheet/column whose documented schema or definition in `./dataset_profile.txt` differs.
2. **Verify filter/flag semantics:** Before requiring any filter on a binary flag, QC status, or indicator column (e.g., `== 0` vs `== 1`, `PASS`/`FAIL`), check its exact documented meaning in `./dataset_profile.txt` so you never invert the intended biological selection or contradict downstream criteria.
3. **Never hard-code unverified empirical outcomes:** When `./instruction.md` asks an empirical question (e.g., yes/no, positive vs. negative correlation, which features are enriched), NEVER mandate a specific unverified yes/no answer, sign/direction, or paper-specific p-value/count as the only passing `[A]` result or penalize the opposite outcome in `[C]`. Instead, grade whether the agent executes a valid analysis on the right contrast, accurately reports the computed test statistics/effect sizes/directions, and draws a conclusion logically supported by its computed evidence.
4. **Statistical & mathematical self-consistency:**
   - Explicitly specify the exact primary contrast required by `./instruction.md` (e.g., direct between-group comparison, not only one group against an external background).
   - Enforce essential statistical safeguards where applicable: pairing or subject/donor-level modeling to avoid pseudoreplication, count-appropriate normalization/variance stabilization before distance/PCA, multiple-testing correction (FDR/Bonferroni) for multi-feature screening, censoring-aware survival analysis, and leakage-free validation.
   - NEVER assert numerical p-values, odds ratios, or sample counts that are not directly verified in `./dataset_profile.txt` or mathematically consistent with the stated test.
5. **Complete deliverable coverage:** Map every explicit question, exclusion, caveat, and output deliverable in `./instruction.md` to a distinct criterion requiring concrete reported outputs (e.g., candidate/results table, quantitative statistics, direct evidence-grounded answer).

### Rubric-Engineering & Anti-Hacking Rules
- **Execution-heavy weighting:** Allocate at least 70 of the 100 positive points to data loading/QC, filtering, modeling, statistical testing, and computed quantitative deliverables (at most 30 points to narrative interpretation/limitations).
- **Observable & fair tiers:** Make `[A]`, `[B]`, and `[C]` concrete, non-overlapping, and gradable solely from `trace.md` and `answer.txt`. Credit valid equivalent tools/languages/methods in `[A]`; list concrete partial mistakes in `[B]`; catch missing code, statistical fallacies, or hallucinated/ungrounded claims in `[C]`.
- **Source Reliability (`A=0, B=-5, C=-10`):** `[A]` requires all numerical results, identifiers, methods, and biological claims to be traceable to provided data files, executed code, or real identifiable references; `[B]` penalizes unsourced interpretive claims; `[C]` penalizes fabricated numbers, identifiers, or citations.
"""


# Dev 2-shot (instruction, rubric) pairs from data/real_rubrics/ (unanimous 3/3 Dev single-task papers).
# Both da-25 (da-25-1) and da-16 (da-16-1) are single-task Dev papers excluded from Dev scoring (zero Eval leakage).
TWO_SHOT_EXAMPLES: list[dict[str, str]] = [
    {
        "task_id": 'da-25-1',
        "instruction": '<!-- TASK_ID: da-25-1 -->\n\n# Background\nIn real world setting, we would like to leverage as many datasets as possible to address biology questions. Combining datasets from different sources are always very challenging. We picked 4 mRNA datasets of different disease state (TCGA primary prostate cancer, GSE120741 primary prostate cancer, GSE126078 castration-resistant prostate cancer, GSE118435 castration-resistant prostate cancer) and 1 DNA-seq dataset from TCGA which are from the same samples in TCGA mRNA dataset.\n\n# Question\nFor TCGA dataset, if we want to focus on only Pathogenic/Oncogenic alterations, what are the top mutated genes? Is there any way to visualize the results? Are any gene alterations associated with T stage? Use pathological T stage as the primary endpoint and clinical T stage as a secondary analysis.\n\nFor this task, use functional non-silent mutations in the union of CGC-annotated and MUTSIG_Published_Results genes in the supplied mutation file as a proxy for pathogenic/oncogenic alterations.\n\n## Data Files\n\nProstate-cancer transcriptome + mutation cohort from the "Dynamic prostate cancer transcriptome analysis delineates the trajectory to disease" paper (Nature Communications). Four independent mRNA datasets spanning primary prostate cancer and castration-resistant prostate cancer (CRPC) plus matched TCGA mutation calls.\n\n- `GSE118435_RAW.tar` — GEO raw tarball for GSE118435 (castration-resistant prostate cancer bulk RNA-seq). Contains per-sample count/expression files.\n- `GSE120741_Porto_ge_table.txt.gz` — GSE120741 primary prostate cancer gene-expression table (tab-separated, genes × samples).\n- `GSE126078_CRPC.zip` — Zipped archive of GSE126078 CRPC gene-expression data.\n- `data_clinical_patient_TCGA.txt` — TCGA prostate cancer (PRAD) patient-level clinical file in cBioPortal format. **Rows 1-4 are comment-prefixed header lines; actual column header is on row 5.** Columns include `PATIENT_ID`, demographics, clinical T/N/M stage, Gleason score, and outcome fields.\n- `data_mrna_seq_v2_rsem_TCGA.txt` — TCGA PRAD mRNA expression (RSEM-normalized). Tab-separated gene × sample matrix. First two columns: `Hugo_Symbol`, `Entrez_Gene_Id`; remaining columns are TCGA sample IDs.\n- `data_mutations_TCGA.txt` — TCGA PRAD somatic mutations in MAF format (tab-separated). Key columns: `Hugo_Symbol`, `Variant_Classification`, `Variant_Type`, `HGVSp_Short`, `Tumor_Sample_Barcode`. Functional annotations include CGC and MUTSIG gene-level annotations.',
        "rubric": 'Total Points: 100\n\nCriteria (8):\n\nCriterion 1:\nDescription: Evaluates the model\'s ability to correctly identify the dataset\'s structure, dimensions, and limitations, specifically recognizing the absence of explicit pathogenicity annotations in the MAF file.\nA (15 points):\nStates that the MAF contains 40,731 mutations, 499 tumor samples, and 97 columns, and explicitly notes that there is no direct pathogenic / oncogenic annotation field; for example, Hotspot is all 0 and the file does not provide an explicit mutation-level oncogenicity label.\n\nB (8 points):\nCorrectly describes the mutation dataset in general and notes the lack of clear pathogenicity labels, but misses one of the required structural details above.\n\nC (0 points):\nFails to describe the dataset structure correctly or incorrectly claims that explicit pathogenicity annotations are already available in the MAF.\n\nCriterion 2:\nDescription: Assesses the methodology used to filter mutations, specifically how the model defines pathogenic/oncogenic alterations in the absence of explicit pathogenic/oncogenic annotation.\nA (15 points):\nStates that pathogenic / oncogenic mutations were defined using a proxy rule, not a direct label:\n(1) keep functional non-silent variant classes;\n(2) retain mutations in CGC-annotated genes and/or MUTSIG_Published_Results genes;\n(3) use the union of those filtered sets as the final oncogenic/pathogenic mutation set.\n\nB (8 points):\nUses a reasonable proxy definition based on functional mutations plus CGC or MUTSIG information, but does not clearly state the final combined rule.\n\nC (0 points):\nUses no clear rule for defining pathogenic / oncogenic mutations, or incorrectly treats all mutations as pathogenic.\n\nCriterion 3:\nDescription: Evaluates the accuracy of calculating and ranking the most frequently mutated genes based on the defined pathogenic/oncogenic criteria.\nA (15 points):\nCalculates mutation frequency at the patient level using the filtered oncogenic/pathogenic set and correctly identifies the top genes, including TP53 (12.05%), SPOP (11.45%), followed by genes such as SYNE1, LRP1B, ATM, CSMD3, and PTEN.\n\nB (8 points):\nCorrectly ranks the major top genes but misses the patient-level frequency logic or omits the leading frequencies.\n\nC (0 points):\nRanks genes incorrectly or bases the ranking on the wrong mutation set.\n\nCriterion 4:\nDescription: Assesses the proposed methods for visualizing the genomic results, ensuring they are standard and appropriate for somatic mutation data.\nA (5 points):\nProposes standard somatic-mutation visualizations consistent with the trace, including an oncoprint for top mutated genes and an association plot such as a lollipop / volcano-style plot plus a mutation-frequency bar chart by T stage.\n\nB (3 points):\nProposes only one appropriate genomic visualization or gives a partly appropriate set of plots.\n\nC (0 points):\nSuggests nonstandard or clearly unsuitable plots for this mutation-analysis task.\n\nCriterion 5:\nDescription: Evaluates the handling of clinical data, specifically the extraction and grouping of T stage information for downstream statistical analysis.\nA (15 points):\nExtracts CLIN_T_STAGE and PATH_T_STAGE, removes invalid entries such as [Not Available] / [Discrepancy] / [Unknown], simplifies stages to T1 / T2 / T3 / T4, and uses PATH_T_STAGE as the main analysis variable because it is more complete; for the main test, compares T2 vs T3/T4.\n\nB (8 points):\nHandles T stage in a generally correct way, but misses one of the required steps above or does not clearly justify using PATH_T_STAGE as the primary variable.\n\nC (0 points):\nDoes not extract or group T stage correctly, or uses an invalid stage grouping.\n\nCriterion 6:\nDescription: Assesses the statistical methodology used to test associations between gene mutations and T stage, including the use of multiple testing correction.\nA (15 points):\nUses Fisher’s exact test on 2×2 mutation-by-stage tables, tests only genes mutated in at least 5 patients within the relevant clinical subset, and applies multiple-testing correction using FDR / Benjamini–Hochberg.\n\nB (8 points):\nUses an appropriate association test and multiple-testing correction, but misses either the subset-specific mutation filter or the exact binary testing setup.\n\nC (0 points):\nUses an inappropriate test, omits multiple-testing correction, or does not define the tested gene set properly.\n\nCriterion 7:\nDescription: Evaluates the association results of gene mutations and T stage.\nA (15 points):\nReports the main result correctly: for PATH_T_STAGE (T2 vs T3/T4), TP53 is the only FDR-significant gene (OR = 3.08, p = 0.000601, FDR = 0.0379), with higher mutation frequency in T3/T4 than T2; for CLIN_T_STAGE, no gene remains FDR-significant.\n\nB (8 points):\nGets the overall result pattern right but misses one required anchor, such as the exact significant gene, the endpoint distinction, or the fact that CLIN_T_STAGE yields no FDR-significant genes.\n\nC (0 points):\nReports association results inconsistent with the reference answer.\n\nCriterion 8:\nDescription: Evaluates the quality of the biological insights provided in the final answer, specifically regarding prostate cancer biology and the clinical significance of the findings.\nA (5 points):\nProvides the correct biological interpretation: TP53 mutation is associated with more advanced pathological local stage and more aggressive prostate cancer biology, while common mutations such as SPOP are frequent but not stage-associated here; also recognizes that pathological T stage gives a clearer signal than clinical T stage.\n\nB (3 points):\nGives a generally correct biological interpretation, but misses one of the key points above.\n\nC (0 points):\nProvides biological conclusions that are unsupported or inconsistent with the trace.',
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


ITER_1_TWO_SHOT_PROMPT: str = (
    ITER_1_PROMPT.strip()
    + "\n\n### Reference Examples\n"
    + TWO_SHOT_TEXT
)


ITER_3_PROMPT: str = (
    ITER_2_PROMPT.strip()
    + "\n\n### Reference Exemplars (from other BiomniBench-DA papers)\n"
    "Below are two real BiomniBench-DA reference rubrics illustrating criterion decomposition, "
    "level specificity, and biological/statistical depth. Follow the **Required Output Format** and "
    "**Scientific & Schema Grounding Rules** above for the target task (always include `Notes:` and "
    "`Source Reliability`, and never hard-code unverified empirical numbers or copy exemplar-specific details):\n\n"
    + TWO_SHOT_TEXT
)


ITER_4_PROMPT: str = ITER_2_PROMPT.replace(
    "Write a rigorous, reference-free BiomniBench-DA grading rubric for the task in ./instruction.md and save it as plain text (no markdown fences) to ./rubric.txt.",
    "Write a rigorous, reference-free BiomniBench-DA grading rubric for the task in ./instruction.md and save it as plain text (no markdown fences) to ./rubric.txt.\n"
    "This rubric will be used by a grader (human or LLM judge) to evaluate an AI data-analysis agent's `trace.md` (the code, checks, and steps it executed) and `answer.txt` (its final reported findings) on how well it completes the analysis requested in ./instruction.md.",
    1,
)


ITER_4_TWO_SHOT_PROMPT: str = (
    ITER_4_PROMPT.strip()
    + "\n\n### Reference Exemplars (from other BiomniBench-DA papers)\n"
    "Below are two real BiomniBench-DA reference rubrics illustrating criterion decomposition, "
    "level specificity, and biological/statistical depth. Follow the **Required Output Format** and "
    "**Scientific & Schema Grounding Rules** above for the target task (always include `Notes:` and "
    "`Source Reliability`, and never hard-code unverified empirical numbers or copy exemplar-specific details):\n\n"
    + TWO_SHOT_TEXT
)

