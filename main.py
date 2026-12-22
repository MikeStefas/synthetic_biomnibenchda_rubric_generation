"""Main pipeline: generate synthetic BiomniBench-DA rubrics (2-shot CV) and judge them vs. real rubrics."""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import TypeVar

from openai import OpenAI
from pydantic import BaseModel

from rubrics import (
    Rubric,
    RubricComparison,
    build_rubric_comparison_messages,
    build_rubric_messages,
    build_rubric_repair_messages,
    rubric_to_txt,
    score_rubric_comparison,
    txt_to_rubric,
    validate_rubric,
)
from rubrics.utils.profile import load_paper_text, profile_dataset_dir

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_GEN_MODEL = "z-ai/glm-5.3:free"
DEFAULT_JUDGE_MODEL = "openai/gpt-6.1-sol"

T = TypeVar("T", bound=BaseModel)


def load_dotenv_key(env_path: Path) -> str:
    """Load OPENROUTER_API_KEY from .env (taking precedence over stale shell exports) or env."""
    if env_path.is_file():
        for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ[k.strip()] = v.strip().strip('"').strip("'")
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise SystemExit("OPENROUTER_API_KEY missing in .env or environment.")
    return key


def parse_structured(
    client: OpenAI,
    model: str,
    messages: list[dict[str, str]],
    response_model: type[T],
    temperature: float = 0.2,
    max_tokens: int = 16384,
    max_retries: int = 4,
) -> T:
    """Call OpenRouter with structured Pydantic output and retry on transient 429/5xx errors."""
    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            resp = client.chat.completions.parse(
                model=model,
                messages=messages,
                response_format=response_model,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            parsed = resp.choices[0].message.parsed
            if parsed is not None:
                return parsed
            raw = (resp.choices[0].message.content or "").strip()
            if raw:
                return response_model.model_validate_json(raw)
            raise RuntimeError("Empty structured response from model.")
        except Exception as exc:
            last_err = exc
            if attempt < max_retries - 1:
                time.sleep(min(25.0, 2.0 ** (attempt + 1)))
    raise RuntimeError(f"OpenRouter structured call failed after {max_retries} attempts: {last_err}")


def load_tasks(data_dir: Path) -> dict[str, dict]:
    """Load all tasks in finetune_data/da-*/ with parsed real Rubric objects."""
    tasks: dict[str, dict] = {}
    for td in sorted(p for p in data_dir.iterdir() if p.is_dir() and (p / "rubric.txt").is_file()):
        tid = td.name
        inst = (td / "instruction.md").read_text(encoding="utf-8")
        rub_txt = (td / "rubric.txt").read_text(encoding="utf-8")
        rub_obj = txt_to_rubric(rub_txt)
        tasks[tid] = {
            "task_id": tid,
            "paper_id": tid.rsplit("-", 1)[0],
            "task_dir": td,
            "instruction_md": inst,
            "real_rubric_txt": rub_txt,
            "real_rubric": rub_obj,
            "total_criteria": len(rub_obj.criteria) + 1,
        }
    return tasks


def pick_two_shot_cv(target_id: str, all_tasks: dict[str, dict]) -> tuple[dict, dict]:
    """Select 1 concrete Small (<=6 crits) + 1 Big (>=8 crits) example strictly from other papers."""
    target_paper = all_tasks[target_id]["paper_id"]
    eligible = [t for t in all_tasks.values() if t["paper_id"] != target_paper]

    # Prefer the most concrete/detailed compact rubric (longest text among smallest criterion counts)
    # rather than the shortest/vaguest rubric (e.g., da-4-6 over generic da-15-1).
    small_pool = sorted(eligible, key=lambda t: (t["total_criteria"], -len(t["real_rubric_txt"])))
    small = small_pool[0]

    big_pool = sorted(
        [t for t in eligible if t["paper_id"] != small["paper_id"]],
        key=lambda t: (-t["total_criteria"], -len(t["real_rubric_txt"])),
    )
    big = big_pool[0]
    return small, big


def run_task(
    client: OpenAI,
    task: dict,
    all_tasks: dict[str, dict],
    gen_model: str,
    judge_model: str,
    out_root: Path,
    max_repairs: int = 2,
    overwrite: bool = False,
    skip_eval: bool = False,
) -> dict:
    """Step 1: Generate + validate synthetic Rubric. Step 2 (optional): Judge vs. real Rubric."""
    tid = task["task_id"]
    out_dir = out_root / tid
    comp_path = out_dir / "comparison.json"

    if not overwrite and not skip_eval and comp_path.is_file():
        cached = json.loads(comp_path.read_text(encoding="utf-8"))
        return {"task_id": tid, "status": "cached", **cached["score"]}

    small, big = pick_two_shot_cv(tid, all_tasks)
    dataset_profile = profile_dataset_dir(task["task_dir"] / "environment" / "data")
    paper_text = load_paper_text(task["paper_id"])
    messages = build_rubric_messages(
        target_instruction_md=task["instruction_md"],
        small_example=(small["instruction_md"], small["real_rubric"]),
        big_example=(big["instruction_md"], big["real_rubric"]),
        paper_text=paper_text,
        dataset_profile=dataset_profile,
        task_id=tid,
    )

    # --- Step 1: Generate & validate synthetic rubric ---
    synth_rubric = parse_structured(client, gen_model, messages, Rubric, temperature=0.2)
    errors = validate_rubric(synth_rubric)
    repairs = 0
    while errors and repairs < max_repairs:
        repairs += 1
        repair_msgs = build_rubric_repair_messages(messages, synth_rubric, errors)
        synth_rubric = parse_structured(client, gen_model, repair_msgs, Rubric, temperature=0.1)
        errors = validate_rubric(synth_rubric)

    synth_txt = rubric_to_txt(synth_rubric)

    # Save rubric artifacts
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "rubric.txt").write_text(synth_txt, encoding="utf-8")
    (out_dir / "rubric.json").write_text(synth_rubric.model_dump_json(indent=2), encoding="utf-8")
    (out_dir / "real_rubric.txt").write_text(task["real_rubric_txt"], encoding="utf-8")
    (out_dir / "instruction.md").write_text(task["instruction_md"], encoding="utf-8")

    if skip_eval:
        return {
            "task_id": tid,
            "status": "gen_only",
            "repairs": repairs,
            "val_errors": len(errors),
            "shots": f"{small['task_id']}(S)+{big['task_id']}(B)",
        }

    # --- Step 2: Judge synthetic rubric vs. real rubric ---
    judge_msgs = build_rubric_comparison_messages(
        instruction_md=task["instruction_md"],
        real_rubric_txt=task["real_rubric_txt"],
        synth_rubric_txt=synth_txt,
        task_id=tid,
        dataset_profile=dataset_profile,
    )
    comparison = parse_structured(client, judge_model, judge_msgs, RubricComparison, temperature=0.0, max_tokens=16384)
    score = score_rubric_comparison(comparison)

    comp_path.write_text(
        json.dumps(
            {
                "task_id": tid,
                "gen_model": gen_model,
                "judge_model": judge_model,
                "two_shot": {"small": small["task_id"], "big": big["task_id"]},
                "validation_errors": errors,
                "repairs": repairs,
                "score": score,
                "comparison": comparison.model_dump(),
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    return {
        "task_id": tid,
        "status": "ok",
        "repairs": repairs,
        "val_errors": len(errors),
        "shots": f"{small['task_id']}(S)+{big['task_id']}(B)",
        **score,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic rubrics and judge them vs. real rubrics.")
    parser.add_argument("--data-dir", type=Path, default=Path("finetune_data"))
    parser.add_argument("--out-dir", type=Path, default=Path("outputs/rubrics"))
    parser.add_argument("--tasks", nargs="*", help="Specific task IDs (e.g. da-4-6 da-15-1). Default: all.")
    parser.add_argument("--model", default=DEFAULT_GEN_MODEL, help=f"Generator model (default: {DEFAULT_GEN_MODEL})")
    parser.add_argument("--judge-model", default=DEFAULT_JUDGE_MODEL, help=f"Judge model (default: {DEFAULT_JUDGE_MODEL})")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--skip-eval", action="store_true", help="Generate rubrics only; skip LLM judge evaluation.")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    all_tasks = load_tasks(args.data_dir)
    selected_ids = args.tasks if args.tasks else list(all_tasks.keys())

    if args.dry_run:
        for tid in selected_ids:
            t = all_tasks[tid]
            s, b = pick_two_shot_cv(tid, all_tasks)
            prof = profile_dataset_dir(t["task_dir"] / "environment" / "data")
            paper = load_paper_text(t["paper_id"])
            print(
                f"{tid:8s} | crits={t['total_criteria']} | profile={'OK' if prof else 'NO':2s} | "
                f"paper={'OK' if paper else 'NO':2s} | 2-shot CV: {s['task_id']}(S) + {b['task_id']}(B)"
            )
        return

    api_key = load_dotenv_key(Path(".env"))
    client = OpenAI(
        base_url=OPENROUTER_BASE_URL,
        api_key=api_key,
        default_headers={"X-Title": "BiomniBench-DA Rubric Pipeline"},
    )

    print(f"Running {len(selected_ids)} tasks | gen={args.model} | judge={'SKIP' if args.skip_eval else args.judge_model}")
    for tid in selected_ids:
        res = run_task(
            client=client,
            task=all_tasks[tid],
            all_tasks=all_tasks,
            gen_model=args.model,
            judge_model=args.judge_model,
            out_root=args.out_dir,
            overwrite=args.overwrite,
            skip_eval=args.skip_eval,
        )
        if args.skip_eval:
            print(f"[{tid:8s}] {res['status']:8s} | repairs={res['repairs']} | val_errors={res['val_errors']} | shots={res['shots']}")
        else:
            print(
                f"[{tid:8s}] {res['status']:6s} | passed={str(res['passed']):5s} | "
                f"score={res['score_100']:5.1f}/100 (prec={res['precision_weighted_100']:5.1f} rec={res['recall_100']:5.1f}) | "
                f"fatal={res['num_fatal_contradictions']} | div={res['num_design_divergences']} | "
                f"missing={res['num_missing_checkpoints']}"
            )


if __name__ == "__main__":
    main()
