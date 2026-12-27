"""Convert between BiomniBench-DA rubric.txt and Pydantic Rubric models."""

from __future__ import annotations

import re

from rubrics.schemas import Criterion, Rubric, SourceReliability


def rubric_to_txt(rubric: Rubric) -> str:
    """Render a Rubric model to exact BiomniBench-DA rubric.txt format (llm_judge.py compatible)."""
    total_n = len(rubric.criteria) + 1
    lines = [
        f"RUBRIC: {rubric.title}",
        "",
        "Total Points: 100/100",
        "",
    ]
    if rubric.notes:
        lines.extend([f"Notes: {rubric.notes}", ""])
    lines.extend([f"CRITERIA ({total_n}):", ""])

    for idx, c in enumerate(rubric.criteria, start=1):
        lines.append(f"Criterion {idx}: {c.title}")
        lines.append("")
        if c.description:
            lines.append(f"    Description: {c.description}")
        lines.extend([
            f"    Levels: A={c.a_points} B={c.b_points} C=0",
            f"      [A]: {c.level_a}",
            "",
            f"      [B]: {c.level_b}",
            "",
            f"      [C]: {c.level_c}",
            "",
        ])

    sr = rubric.source_reliability
    lines.extend([
        f"Criterion {total_n}: Source Reliability",
        "",
        f"    Description: {sr.description}",
        "    Levels: A=0 B=-5 C=-10",
        f"      [A]: {sr.level_a}",
        "",
        f"      [B]: {sr.level_b}",
        "",
        f"      [C]: {sr.level_c}",
        "",
    ])
    return "\n".join(lines)


def txt_to_rubric(rubric_text: str) -> Rubric:
    """Parse a BiomniBench-DA rubric.txt string into a structured Rubric model."""
    text = rubric_text.strip()

    title_m = re.search(r"^RUBRIC:\s*(.+)$", text, flags=re.MULTILINE)
    if not title_m:
        raise ValueError("Missing 'RUBRIC: <title>' header.")
    title = title_m.group(1).strip()

    notes_m = re.search(
        r"^Notes:\s*(.+?)(?=\n\s*CRITERIA\s*\(\d+\)\s*:|\Z)",
        text,
        flags=re.MULTILINE | re.DOTALL,
    )
    notes = notes_m.group(1).strip() if notes_m else ""

    crit_pattern = re.compile(r"^Criterion\s+(\d+)\s*:\s*(.+)$", flags=re.MULTILINE)
    matches = list(crit_pattern.finditer(text))
    if not matches:
        raise ValueError("No 'Criterion <n>: <title>' blocks found.")

    positive_criteria: list[Criterion] = []
    source_reliability: SourceReliability | None = None

    for idx, match in enumerate(matches):
        c_title = match.group(2).strip()
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        body = text[start:end]

        desc_m = re.search(r"Description:\s*(.+?)(?=\n\s*Levels:|\Z)", body, flags=re.DOTALL)
        description = desc_m.group(1).strip() if desc_m else ""

        levels: dict[str, int] = {}
        lvl_m = re.search(r"Levels:\s*((?:[A-Z]=-?\d+\s*)+)", body)
        if lvl_m:
            for lm in re.finditer(r"([A-Z])=(-?\d+)", lvl_m.group(1)):
                levels[lm.group(1).upper()] = int(lm.group(2))

        level_texts: dict[str, str] = {}
        lvl_blocks = list(re.finditer(r"^\s*\[([A-Z])\]:\s*", body, flags=re.MULTILINE))
        for b_idx, bm in enumerate(lvl_blocks):
            letter = bm.group(1).upper()
            b_start = bm.end()
            b_end = lvl_blocks[b_idx + 1].start() if b_idx + 1 < len(lvl_blocks) else len(body)
            level_texts[letter] = body[b_start:b_end].strip()

        if "source reliability" in c_title.lower():
            source_reliability = SourceReliability(
                description=description or SourceReliability.model_fields["description"].default,
                level_a=level_texts.get("A", ""),
                level_b=level_texts.get("B", ""),
                level_c=level_texts.get("C", ""),
            )
        else:
            positive_criteria.append(
                Criterion(
                    title=c_title,
                    description=description,
                    a_points=levels["A"],
                    b_points=levels["B"],
                    level_a=level_texts.get("A", ""),
                    level_b=level_texts.get("B", ""),
                    level_c=level_texts.get("C", ""),
                )
            )

    if source_reliability is None:
        raise ValueError("Missing 'Source Reliability' criterion in rubric text.")

    return Rubric(
        title=title,
        notes=notes,
        criteria=positive_criteria,
        source_reliability=source_reliability,
    )


def split_rubric_criteria(rubric_text: str) -> list[dict[str, object]]:
    """Split any BiomniBench-DA rubric (real or synthetic) into per-criterion dicts (`index`, `title`, `a_points`, `is_source_reliability`, `text`)."""
    text = rubric_text.strip()
    matches = list(
        re.finditer(
            r"^\s*(?:#{1,6}\s*|\*\*)?Criterion\s+(\d+)\s*:\s*(.+?)(?:\*\*)?$",
            text,
            flags=re.MULTILINE,
        )
    )
    if not matches:
        raise ValueError("No 'Criterion <n>: <title>' blocks found.")

    out: list[dict[str, object]] = []
    for idx, m in enumerate(matches):
        start = m.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        block = text[start:end].strip()
        title = m.group(2).strip()

        pts_m = (
            re.search(r"Levels:\s*A=(-?\d+)", block)
            or re.search(r"Max Points:\s*(-?\d+)", block)
            or re.search(r"\[A\]\s*\((-?\d+)\s*points?\)", block, flags=re.IGNORECASE)
        )
        out.append(
            {
                "index": int(m.group(1)),
                "title": title,
                "a_points": int(pts_m.group(1)) if pts_m else None,
                "is_source_reliability": "source reliability" in title.lower(),
                "text": block,
            }
        )
    return out
