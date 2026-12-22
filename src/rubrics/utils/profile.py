"""Lightweight deterministic dataset profiler and source-paper text loader."""

from __future__ import annotations

import csv
import gzip
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pypdf


def _sniff_delimiter(sample_line: str, name: str) -> str:
    if name.endswith((".tsv", ".tsv.gz", ".txt", ".txt.gz")) and "\t" in sample_line:
        return "\t"
    if "," in sample_line:
        return ","
    if "\t" in sample_line:
        return "\t"
    return " "


def _profile_tabular(path: Path, max_sample_rows: int = 5000) -> str:
    opener = gzip.open if path.suffix.lower() == ".gz" else open
    try:
        comment_lines = 0
        header_line: str | None = None
        sample_lines: list[str] = []
        total_data_rows = 0
        with opener(path, "rt", encoding="utf-8", errors="replace") as f:
            for line in f:
                if header_line is None and line.startswith("#"):
                    comment_lines += 1
                    continue
                if header_line is None:
                    header_line = line
                    sample_lines.append(line)
                    continue
                if not line.strip():
                    continue
                total_data_rows += 1
                if len(sample_lines) <= max_sample_rows:
                    sample_lines.append(line)
        if header_line is None:
            return f"- `{path.name}` ({path.stat().st_size:,} B): empty"

        delim = _sniff_delimiter(header_line, path.name.lower())
        rows = list(csv.reader(sample_lines, delimiter=delim))
        first_row = rows[0]

        def _is_num(tok: str) -> bool:
            try:
                float(tok)
                return True
            except ValueError:
                return False

        # Detect headerless tabular files (e.g., GWAS summary files starting with `chr1 1719368 T C 0.692...`)
        headerless = sum(1 for tok in first_row if _is_num(tok.strip())) >= 2
        if headerless:
            total_data_rows += 1
            header = [f"col{i + 1}" for i in range(len(first_row))]
            data_rows = rows
        else:
            header = first_row
            data_rows = rows[1:]
        n_cols = len(header)
        cols_preview = ", ".join(header[:25]) + (f", ... ({n_cols} cols total)" if n_cols > 25 else "")

        cat_notes: list[str] = []
        col_vals: dict[int, set[str]] = {}
        for ci in range(min(n_cols, 35)):
            vals = {r[ci].strip() for r in data_rows if ci < len(r) and r[ci].strip()}
            col_vals[ci] = vals
            if 1 <= len(vals) <= 12 and all(len(v) <= 50 for v in vals):
                cat_notes.append(f"{header[ci]}={sorted(vals)}")

        # Cross-tabulate coded group/arm/response columns against description/flag columns
        # so coded labels (e.g., A1 vs B2) are never misread or swapped.
        cross_notes: list[str] = []
        key_cols = [
            ci
            for ci in range(min(n_cols, 35))
            if 2 <= len(col_vals.get(ci, set())) <= 8
            and any(
                kw in header[ci].lower()
                for kw in ("arm", "disease", "pathological response", "subject_group", "mpr", "pcr", "received")
            )
        ]
        if len(key_cols) >= 2:
            chosen = key_cols[:4]
            from collections import Counter

            combos = Counter(
                tuple((r[ci].strip() if ci < len(r) else "") for ci in chosen) for r in data_rows
            )
            if 1 < len(combos) <= 25:
                hdr_names = " | ".join(header[ci] for ci in chosen)
                combo_strs = [f"{' | '.join(k)} (n={v})" for k, v in combos.most_common(12)]
                cross_notes.append(f"Cross-tab ({hdr_names}): " + "; ".join(combo_strs))

        comment_note = f", {comment_lines} `#` comment lines skipped" if comment_lines else ""
        header_note = ", headerless" if headerless else ""
        parts = [
            f"- `{path.name}` ({path.stat().st_size:,} B, {total_data_rows:,} data rows x {n_cols} cols{header_note}{comment_note})"
        ]
        parts.append(f"  Columns: {cols_preview}")
        if cat_notes:
            parts.append("  Categorical values: " + "; ".join(cat_notes[:12]))
        for cn in cross_notes:
            parts.append(f"  {cn}")
        return "\n".join(parts)
    except Exception as exc:
        return f"- `{path.name}` ({path.stat().st_size:,} B): could not parse tabular ({exc})"


def _profile_xlsx(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as z:
            wb = ET.fromstring(z.read("xl/workbook.xml"))
            ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
            sheets = [el.attrib.get("name", "?") for el in wb.findall(".//s:sheet", ns)]

            shared: list[str] = []
            if "xl/sharedStrings.xml" in z.namelist():
                ss_root = ET.fromstring(z.read("xl/sharedStrings.xml"))
                for si in ss_root.findall(".//s:si", ns):
                    shared.append("".join(t.text or "" for t in si.findall(".//s:t", ns)))

            previews: list[str] = []
            sheet_files = sorted(
                (n for n in z.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")),
                key=lambda s: int("".join(ch for ch in s.rsplit("/", 1)[-1] if ch.isdigit()) or 0),
            )
            for sname, sfile in zip(sheets[:8], sheet_files[:8]):
                sroot = ET.fromstring(z.read(sfile))
                all_rows = sroot.findall(".//s:sheetData/s:row", ns)
                total_rows = len(all_rows)
                is_info = "info" in sname.lower() or "readme" in sname.lower()
                row_strs: list[str] = []
                comment_skip = 0
                for r_idx, row in enumerate(all_rows):
                    vals: list[str] = []
                    for c in row.findall("s:c", ns)[:16]:
                        t = c.attrib.get("t")
                        v_el = c.find("s:v", ns)
                        is_el = c.find("s:is", ns)
                        if v_el is not None and v_el.text is not None:
                            val = shared[int(v_el.text)] if t == "s" and int(v_el.text) < len(shared) else v_el.text
                        elif is_el is not None:
                            val = "".join(t_el.text or "" for t_el in is_el.findall(".//s:t", ns))
                        else:
                            continue
                        val = val.strip()
                        if val:
                            vals.append(val[:120 if is_info else 40])
                    if not vals:
                        continue
                    if not is_info and vals[0].startswith("#") and not row_strs:
                        comment_skip += 1
                        continue
                    row_strs.append(" | ".join(vals))
                    limit = 15 if is_info else 3
                    if len(row_strs) >= limit:
                        break
                skip_note = f", {comment_skip} `#` comment rows skipped" if comment_skip else ""
                if row_strs:
                    joined = " // ".join(row_strs)
                    if len(joined) > 1200:
                        joined = joined[:1200] + "..."
                    previews.append(f"  Sheet `{sname}` ({total_rows:,} rows{skip_note}): {joined}")
                else:
                    previews.append(f"  Sheet `{sname}` ({total_rows:,} rows{skip_note})")

        out = [f"- `{path.name}` ({path.stat().st_size:,} B, sheets={sheets})"]
        out.extend(previews)
        return "\n".join(out)
    except Exception as exc:
        return f"- `{path.name}` ({path.stat().st_size:,} B): xlsx ({exc})"


def _profile_gmt(path: Path) -> str:
    lines = [ln.strip() for ln in path.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
    names = [ln.split("\t", 1)[0] for ln in lines[:6]]
    return f"- `{path.name}` ({len(lines)} gene sets; sample: {', '.join(names)})"


def profile_dataset_dir(data_dir: Path) -> str | None:
    """Build a compact deterministic schema summary of all files in environment/data/."""
    if not data_dir.is_dir():
        return None
    files = sorted(p for p in data_dir.rglob("*") if p.is_file())
    if not files:
        return None

    blocks: list[str] = []
    for p in files:
        lname = p.name.lower()
        if lname.endswith(".xlsx"):
            blocks.append(_profile_xlsx(p))
        elif lname.endswith(".gmt"):
            blocks.append(_profile_gmt(p))
        elif lname.endswith((".csv", ".tsv", ".txt", ".csv.gz", ".tsv.gz", ".txt.gz", ".summary.gz", ".gz")):
            blocks.append(_profile_tabular(p))
        else:
            blocks.append(f"- `{p.name}` ({p.stat().st_size:,} B)")
    return "\n".join(blocks)


def load_paper_text(
    paper_id: str,
    papers_dir: Path = Path("data/papers"),
    cache_dir: Path = Path("data/papers_cache"),
    max_chars: int = 300_000,
) -> str | None:
    """Load source paper text from data/papers/<paper_id>.txt or .pdf (cached via pypdf)."""
    txt_path = papers_dir / f"{paper_id}.txt"
    if txt_path.is_file():
        text = txt_path.read_text(encoding="utf-8", errors="replace")
        return text[:max_chars]

    pdf_path = papers_dir / f"{paper_id}.pdf"
    if not pdf_path.is_file():
        return None

    cache_dir.mkdir(parents=True, exist_ok=True)
    cached = cache_dir / f"{paper_id}.txt"
    if cached.is_file() and cached.stat().st_mtime >= pdf_path.stat().st_mtime:
        text = cached.read_text(encoding="utf-8")
    else:
        reader = pypdf.PdfReader(str(pdf_path))
        pages = [
            f"--- Page {i} ---\n{(pg.extract_text() or '').strip()}"
            for i, pg in enumerate(reader.pages, start=1)
            if (pg.extract_text() or "").strip()
        ]
        text = "\n\n".join(pages)
        cached.write_text(text, encoding="utf-8")
    return text[:max_chars]
