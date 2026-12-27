"""Lightweight deterministic dataset profiler and source-paper text loader."""

from __future__ import annotations

import csv
import gzip
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

import pypdf

csv.field_size_limit(10_000_000)

_SINGLE_COL_HEADERS = {
    "gene", "genes", "gene_symbol", "gene_name", "symbol", "id",
    "barcode", "barcodes", "feature", "features", "name", "protein",
    "proteins", "ensembl", "ensembl_id", "uniprot", "index", "sample", "sample_id",
}


def _col_idx(ref: str | None, fallback: int) -> int:
    if not ref:
        return fallback
    m = re.match(r"([A-Za-z]+)", ref)
    if not m:
        return fallback
    idx = 0
    for ch in m.group(1).upper():
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def _is_num(tok: str) -> bool:
    try:
        float(tok)
        return True
    except ValueError:
        return False


def _sniff_delimiter(sample_line: str, name: str) -> str:
    if name.endswith((".tsv", ".tsv.gz", ".txt", ".txt.gz")) and "\t" in sample_line:
        return "\t"
    if "," in sample_line:
        return ","
    if "\t" in sample_line:
        return "\t"
    return " "


def _profile_tabular(path: Path, max_cat_cols: int = 35, max_unique: int = 12) -> str:
    opener = gzip.open if path.suffix.lower() == ".gz" else open
    try:
        comment_lines = 0
        header_line: str | None = None
        with opener(path, "rt", encoding="utf-8", errors="replace") as f:
            for line in f:
                if line.startswith("#"):
                    comment_lines += 1
                    continue
                header_line = line
                break
        if header_line is None:
            return f"- `{path.name}` ({path.stat().st_size:,} B): empty"

        delim = _sniff_delimiter(header_line, path.name.lower())
        first_row = next(csv.reader([header_line], delimiter=delim))
        n_cols = len(first_row)

        # Detect headerless files (numeric multi-col like GWAS, or 1-col gene/barcode lists)
        if n_cols == 1:
            headerless = first_row[0].strip().lower() not in _SINGLE_COL_HEADERS
        else:
            headerless = sum(1 for tok in first_row if _is_num(tok.strip())) >= 2

        header = [f"col{i + 1}" for i in range(n_cols)] if headerless else first_row

        # Full streaming pass across ALL rows (never silently truncates at 5,000 rows)
        total_data_rows = 0
        scan_cats = n_cols <= 200
        track_limit = min(n_cols, max_cat_cols) if scan_cats else 0
        col_vals: dict[int, set[str]] = {ci: set() for ci in range(track_limit)}
        overflow: set[int] = set()
        # Track exact nunique on ID/entity columns (capped at 50k unique values to bound memory)
        id_cols = [
            ci
            for ci in range(track_limit)
            if any(kw in header[ci].lower() for kw in ("id", "sample", "patient", "subject", "donor", "gene", "protein", "paper.name", "feature"))
        ][:6]
        id_vals: dict[int, set[str]] = {ci: set() for ci in id_cols}
        id_overflow: set[int] = set()
        key_cols = [
            ci
            for ci in range(track_limit)
            if any(
                kw in header[ci].lower()
                for kw in ("arm", "disease", "pathological response", "subject_group", "mpr", "pcr", "received")
            )
        ][:4]
        cross_counts: Counter = Counter()
        cross_overflow = False

        def _consume(row: list[str]) -> None:
            nonlocal total_data_rows, cross_overflow
            total_data_rows += 1
            for ci in range(track_limit):
                if ci in overflow or ci >= len(row):
                    continue
                v = row[ci].strip()
                if not v:
                    continue
                if len(v) > 50:
                    overflow.add(ci)
                    col_vals.pop(ci, None)
                    continue
                s = col_vals[ci]
                s.add(v)
                if len(s) > max_unique:
                    overflow.add(ci)
                    col_vals.pop(ci, None)
            for ci in id_cols:
                if ci in id_overflow or ci >= len(row):
                    continue
                v = row[ci].strip()
                if not v:
                    continue
                s = id_vals[ci]
                s.add(v)
                if len(s) > 50_000:
                    id_overflow.add(ci)
                    id_vals.pop(ci, None)
            if len(key_cols) >= 2 and not cross_overflow:
                k = tuple((row[ci].strip() if ci < len(row) else "") for ci in key_cols)
                cross_counts[k] += 1
                if len(cross_counts) > 50:
                    cross_overflow = True

        with opener(path, "rt", encoding="utf-8", errors="replace") as f:
            for _ in range(comment_lines):
                f.readline()
            first = f.readline()
            if headerless and first.strip():
                _consume(next(csv.reader([first], delimiter=delim)))
            for row in csv.reader(f, delimiter=delim):
                if row and any(c.strip() for c in row):
                    _consume(row)

        cols_preview = ", ".join(header[:60]) + (f", ... ({n_cols} cols total)" if n_cols > 60 else "")
        cat_notes = [
            f"{header[ci]}={sorted(col_vals[ci])}"
            for ci in range(track_limit)
            if ci in col_vals and 1 <= len(col_vals[ci]) <= max_unique
        ]
        comment_note = f", {comment_lines} `#` comment lines skipped" if comment_lines else ""
        header_note = ", headerless" if headerless else ""
        parts = [
            f"- `{path.name}` ({path.stat().st_size:,} B, {total_data_rows:,} data rows x {n_cols} cols{header_note}{comment_note})",
            f"  Columns: {cols_preview}",
        ]
        if cat_notes:
            trunc_note = f" (checked first {track_limit} of {n_cols} cols)" if n_cols > track_limit else ""
            parts.append(f"  Categorical values{trunc_note} [full scan]: " + "; ".join(cat_notes[:12]))
        id_notes = [
            f"{header[ci]}={len(id_vals[ci]):,} unique"
            for ci in id_cols
            if ci in id_vals and len(id_vals[ci]) > max_unique
        ]
        if id_notes:
            parts.append("  Key cardinalities [full scan]: " + "; ".join(id_notes))
        if not cross_overflow and 1 < len(cross_counts) <= 25 and len(key_cols) >= 2:
            hdr_names = " | ".join(header[ci] for ci in key_cols)
            combo_strs = [f"{' | '.join(k)} (n={v})" for k, v in cross_counts.most_common(12)]
            parts.append(f"  Cross-tab ({hdr_names}): " + "; ".join(combo_strs))
        return "\n".join(parts)
    except Exception as exc:
        return f"- `{path.name}` ({path.stat().st_size:,} B): could not parse tabular ({exc})"


def _profile_xlsx(path: Path, max_header_cols: int = 60, max_preview_cols: int = 16) -> str:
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
                max_col_seen = 0
                for row in all_rows:
                    cells: dict[int, str] = {}
                    for fallback_i, c in enumerate(row.findall("s:c", ns)):
                        ci = _col_idx(c.attrib.get("r"), fallback_i)
                        if ci + 1 > max_col_seen:
                            max_col_seen = ci + 1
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
                            cells[ci] = val[:120 if is_info else 40]
                    if not cells:
                        continue
                    if not is_info and cells[min(cells)].startswith("#") and not row_strs:
                        comment_skip += 1
                        continue
                    is_hdr = not is_info and not row_strs
                    n_row_cols = max(cells) + 1
                    if is_hdr:
                        shown = [cells.get(i, f"<col{i+1}>") for i in range(min(n_row_cols, max_header_cols))]
                        line = " | ".join(shown) + (
                            f" | ... ({n_row_cols} cols total)" if n_row_cols > max_header_cols else ""
                        )
                    else:
                        shown = [cells[i] for i in sorted(cells)[:max_preview_cols]]
                        line = " | ".join(shown) + (" | ..." if len(cells) > max_preview_cols else "")
                    row_strs.append(line)
                    if len(row_strs) >= (15 if is_info else 3):
                        break
                skip_note = f", {comment_skip} `#` comment rows skipped" if comment_skip else ""
                if row_strs:
                    joined = " // ".join(row_strs)
                    if len(joined) > 3000:
                        joined = joined[:3000] + "..."
                    previews.append(f"  Sheet `{sname}` ({total_rows:,} rows x {max_col_seen} cols{skip_note}): {joined}")
                else:
                    previews.append(f"  Sheet `{sname}` ({total_rows:,} rows x {max_col_seen} cols{skip_note})")

        out = [f"- `{path.name}` ({path.stat().st_size:,} B, sheets={sheets})"]
        if len(sheets) > 8:
            out.append(f"  (showing first 8 of {len(sheets)} sheets)")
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
    data_dir: Path = Path("data"),
    cache_dir: Path = Path("data/papers_cache"),
    max_chars: int = 300_000,
) -> str | None:
    """Load source paper text from data/<task_id>/paper.{txt,pdf} (or legacy data/papers/<paper_id>.{txt,pdf})."""
    # Direct per-task layout: data/da-4-6/paper.txt (accepts either task_id or paper_id)
    candidates: list[Path] = []
    exact_dir = data_dir / paper_id
    if exact_dir.is_dir():
        candidates.extend([exact_dir / "paper.txt", exact_dir / "paper.pdf"])
    else:
        for td in sorted(p for p in data_dir.iterdir() if p.is_dir() and p.name.startswith(f"{paper_id}-")):
            candidates.extend([td / "paper.txt", td / "paper.pdf"])
    candidates.extend([papers_dir / f"{paper_id}.txt", papers_dir / f"{paper_id}.pdf"])

    for p in candidates:
        if not p.is_file():
            continue
        if p.suffix.lower() == ".txt":
            return p.read_text(encoding="utf-8", errors="replace")[:max_chars]
        cache_dir.mkdir(parents=True, exist_ok=True)
        cached = cache_dir / f"{paper_id}.txt"
        if cached.is_file() and cached.stat().st_mtime >= p.stat().st_mtime:
            text = cached.read_text(encoding="utf-8")
        else:
            reader = pypdf.PdfReader(str(p))
            pages = [
                f"--- Page {i} ---\n{(pg.extract_text() or '').strip()}"
                for i, pg in enumerate(reader.pages, start=1)
                if (pg.extract_text() or "").strip()
            ]
            text = "\n\n".join(pages)
            cached.write_text(text, encoding="utf-8")
        return text[:max_chars]
    return None
