# BiomniBench-DA Synthetic Rubrics Pipeline

Synthetic rubric generation and evaluation pipeline for **BiomniBench-DA** (used to validate process-level reward rubrics before LoRA GRPO training of `Qwen 3.8 27B`).

See [PIPELINE.md](PIPELINE.md) for the full generation & two-tier evaluation design.

## Quick Setup

```bash
uv sync
cp .env.example .env
# Add your OPENROUTER_API_KEY to .env
```

## Downloading BiomniBench-DA Tasks & Data

### 1. Metadata, `instruction.md`, and `rubric.txt` only (<2 MB, no HF login)
```bash
uv run python main.py --dry-run
```

### 2. Raw datasets for the 10 lightweight dev tasks (82 MB total)
Install the HuggingFace CLI and authenticate once (after clicking Agree on `phylobio/BiomniBench-DA`):
```bash
uv tool install huggingface_hub
hf auth login

hf download phylobio/BiomniBench-DA --repo-type dataset \
  --include "da-9-1/*" "da-4-6/*" "da-12-2/*" "da-5-1/*" "da-14-1/*" \
            "da-8-1/*" "da-18-1/*" "da-15-1/*" "da-24-3/*" "da-6-2/*" \
  --local-dir ./finetune_data
```

### 3. Official `instruction.md` + `rubric.txt` only from `phylobio/BiomniBench-DA`
```bash
hf download phylobio/BiomniBench-DA --repo-type dataset \
  --include "*/instruction.md" "*/tests/rubric.txt" \
  --local-dir ./data/biomnibench_official
```

### 4. Saved agent traces for Tier 1 cross-grading (`omicverse/BiomniBench-AI4S`)
```bash
hf download omicverse/BiomniBench-AI4S --repo-type dataset \
  --include "*/*/trace.md" "*/*/answer.txt" "*/*/grade.json" \
  --local-dir ./data/ai4s_traces
```

## Running Rubric Generation & Evaluation

Place source paper PDFs/TXTs in `data/papers/` named `da-3.pdf`, `da-4.pdf`, …, `da-26.pdf` (`paper.pdf` is auto-mapped to `da-1`).

```bash
# Generate synthetic rubrics (leave-one-paper-out 2-shot Small + Big CV)
uv run python main.py --all --model z-ai/glm-5.3:free --workers 1

# Evaluate generated rubrics against real BiomniBench-DA rubrics
uv run python -m rubrics.evaluate

# Run unit & cross-validation checks
uv run python tests/test_rubrics.py
```

Or use the interactive notebook: `rubrics_pipeline.ipynb`.
