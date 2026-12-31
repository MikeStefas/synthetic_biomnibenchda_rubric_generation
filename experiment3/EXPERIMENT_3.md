# Experiment 3 — Single LLM Instruction Judge

## Setup
- **Model:** `deepseek/deepseek-v4.1-flash-1214` (`primalabs/mxfp4`, `temperature=0.0`, `effort=medium`), LangChain `with_structured_output(InstructionAudit)`.
- **Inputs:** `paper.txt` + `dataset_profile.txt` + candidate `instruction.md` (never `rubric.txt`).
- **Rule:** 6 binary checks (`zero_spoiler_leakage`, `grounded_in_dataset_profile`, `self_contained_unambiguous`, `faithful_and_nontrivial`, `fair_not_overprescribed`, `requires_data_execution`; `format_compliant` dropped). **Any single `False` rejects.**
- **Split (same paper-grouped 60/40 as Exp 2):** Dev = `30` tasks (`13` papers), Held-Out Eval = `20` tasks (`8` papers).
- **Cost:** ~$0.08–$0.11 off-peak per 30 tasks.

## Prompt Changelog (Dev — `30` Tasks)

| Ver | Effort | Change | Real (`30`) | Valid (`30`) | Flawed (`60`) | Bench Acc (`90`) |
|---|---|---|---:|---:|---:|---:|
| **v1** | `low` | Initial strict 6-check prompt | `4/30` (`13.3%`) | `10/30` (`33.3%`) | `58/60` (`96.7%`) | `75.6%` |
| **v2** | `medium` | Ignore lossy/truncated `dataset_profile.txt`; allow open-ended solver choices | `15/30` (`50.0%`) | — | — | — |
| **v3** | `medium` | Separate fatal contradictions from background prose *(audited: mild dev/checklist overfitting)* | `23/30` (`76.7%`) · MV `25/30` | `26/30` (`86.7%`) · MV `27/30` | `56/60` (`93.3%`) · MV `57/60` | `91.1%` · MV `93.3%` |
| **v4** | `medium` | **De-overfitted principle-only prompt** (removed dev loopholes & synthetic flaw checklists) | `13/30` (`43.3%`) · MV `11/30` | `22/30` (`73.3%`) · MV `23/30` | **`58/60` (`96.7%`) · MV `58/60`** | `88.9%` · MV **`90.0%`** |

## Held-Out Eval — `v4` 2-of-3 Majority Vote (`20` Tasks, `8` Unseen Papers)

| Split | Expected | Result | Score |
|---|---|---:|---:|
| **Valid** (`valid_1.md`, `n=20`) | Pass | `16 / 20` passed | **`80.0%`** |
| **Flawed 1** (`flawed_1.md`, `n=20`) | Reject | `19 / 20` rejected | **`95.0%`** |
| **Flawed 2** (`flawed_2.md`, `n=20`) | Reject | `19 / 20` rejected | **`95.0%`** |
| **Overall (`n=60`)** | — | **`54 / 60`** (`Prec 90.5%`, `Rec 95.0%`, `F1 92.7%`) | **`90.0%`** |

- **By flaw class:** `answer_or_meta_leakage` **`10/10` (`100%`)**, `shallow_or_cookbook_design` **`11/11` (`100%`)**, `unsolvable_from_on_disk_data` **`8/8` (`100%`)**, `schema_or_design_contradiction` **`9/11` (`81.8%`)**.
- **Zero overfitting:** Held-Out Eval (`Acc 90.0%`, `F1 92.7%`) matches Dev (`Acc 90.0%`, `F1 92.8%`).

## Why `v4` Rejected `19/30` Original `Real` Dev Tasks
Verified `15/15` audited `instruction.md` files byte-for-byte (git SHA-1) against official [`phylobio/BiomniBench-DA`](https://huggingface.co/datasets/phylobio/BiomniBench-DA) + hand-checked raw files. **~15/19 rejections are genuine upstream BiomniBench-DA defects:**
- **`da-18-1/5/7`:** claims `TUMOR_TISSUE_ORIGIN` has treatment arms & asks for post-hormonal therapy; raw `data_clinical_sample.txt` has only `['Breast']` and no treatment column.
- **`da-10-1`:** asks to evaluate `FuzDrop`, missing from raw `sequence_prediction_filtered.xlsx`.
- **`da-5-1`:** exact columns, but shifts `mmc3.xlsx` descriptions (`S3B` is Mutation cis effect, `S3C` is Methylation drivers).
- **`da-19-1/3/4`:** leaks answer-bearing paper title (*"Disrupting MYC Chromatin Dynamics..."*).
- **`da-26-2/4`:** describes transposed `sub_CCLE_depmapscore.txt` (`195` cell lines × `18,120` genes) as `genes × cell lines`.
- **`da-8-3`:** leaks *"observed differences"* and uses undefined spiker phenotype rules.
- **`da-13-1/3/5/6`:** `da-13-1` mounts `GAHT_pregnancy_metadata_SDRF.tsv` (with shortened/wrong label strings); `da-13-3/5/6` don't mount it yet copy-paste *"plus a pregnancy comparator arm"*.

## Files
- `experiment_3.ipynb` — self-contained notebook (`InstructionChecks`, `InstructionAudit`, `v4`, 2-of-3 MV).
- `outputs/dev/{v1..v4}/`, `outputs/eval/` — cached `.jsonl` runs and `.csv` summaries.
