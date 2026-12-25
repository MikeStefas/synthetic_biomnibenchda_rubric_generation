"""Download all 50 BiomniBench-DA (instruction.md, rubric.txt) pairs sequentially."""

import json
import os
import urllib.request
from pathlib import Path

BASE = "https://huggingface.co"
REPO = "phylobio/BiomniBench-DA"


def download_all_rubrics(out_dir: Path | str = Path("data/real")) -> list[str]:
    out_dir = Path(out_dir)
    tok = os.environ.get("HF_TOKEN") or (Path.home() / ".cache/huggingface/token").read_text().strip()
    hdrs = {"Authorization": f"Bearer {tok}"}

    def get(url: str) -> str:
        return urllib.request.urlopen(urllib.request.Request(url, headers=hdrs), timeout=20).read().decode("utf-8")

    entries = json.loads(get(f"{BASE}/api/datasets/{REPO}/tree/main"))
    tids = sorted(e["path"] for e in entries if e.get("type") == "directory" and e["path"].startswith("da-"))

    for i, tid in enumerate(tids, 1):
        tdir = out_dir / tid
        tdir.mkdir(parents=True, exist_ok=True)
        (tdir / "instruction.md").write_text(get(f"{BASE}/datasets/{REPO}/resolve/main/{tid}/instruction.md"), encoding="utf-8")
        try:
            rub = get(f"{BASE}/datasets/{REPO}/resolve/main/{tid}/tests/rubric.txt")
        except Exception:
            rub = get(f"{BASE}/datasets/{REPO}/resolve/main/{tid}/rubric.txt")
        (tdir / "rubric.txt").write_text(rub, encoding="utf-8")
        print(f"[{i}/{len(tids)}] {tid}", flush=True)

    return tids


if __name__ == "__main__":
    download_all_rubrics()
