"""Audit v1 of this project: read its saved statistics, then replay its logic on the raw file."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pandas as pd

from .schema import NOT_PUBLISHED

NUMBER = r"-?[\d.]+(?:e[+-]?\d+)?"
COLUMNS = ["count", "mean", "std", "min", "q1", "median", "q3", "max"]


def _cell_text(notebook: Path) -> str:
    cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
    return "\n".join("".join(o.get("text", [])) for c in cells for o in c.get("outputs", []))


def quartiles(notebook: Path, section: str) -> pd.DataFrame:
    """Recover count/min/quartiles/max for one 'Value vs <section>' block."""
    text = _cell_text(notebook)
    block = text.split(f"[Analysis] Value vs {section}\n", 1)[1].split("[Analysis]", 1)[0]
    rows: dict[str, list[float]] = {}
    for line in block.splitlines():
        if match := re.match(rf"(\S.*?)\s{{2,}}((?:{NUMBER}\s*)+)$", line):
            rows.setdefault(match[1], []).extend(float(v) for v in match[2].split())
    complete = {k: v for k, v in rows.items() if len(v) == len(COLUMNS)}
    return pd.DataFrame.from_dict(complete, orient="index", columns=COLUMNS)


def global_mean(notebook: Path) -> float:
    match = re.search(r"Mean: ([\d.]+)", _cell_text(notebook))
    if match is None:
        raise ValueError("notebook has no saved mean")
    return float(match[1])


def replay(csv: Path) -> dict[str, Any]:
    """Repeat v1's parsing on the raw file: coerce to numbers, then fill failures with the mean.

    v1 never removed thousands separators, so "541,042" failed to parse like a confidential "C".
    """
    raw = pd.read_csv(csv, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    text = raw["Value"].str.strip()
    parsed = pd.to_numeric(text, errors="coerce")
    lost = parsed.isna()
    commas = lost & text.str.contains(",", regex=False)
    filled = parsed.fillna(parsed.mean())
    by_year = commas.groupby(raw["Year"]).sum()
    return {
        "mean": round(float(parsed.mean()), 2),
        "upper_quartile": round(float(filled.quantile(0.75)), 2),
        "rows": len(raw),
        "overwritten": int(lost.sum()),
        "overwritten_share": round(float(lost.mean()), 4),
        "real_numbers_lost_to_commas": int(commas.sum()),
        "confidential": int((lost & text.isin(NOT_PUBLISHED)).sum()),
        "commas_by_year": {str(k): int(v) for k, v in by_year.items()},
    }
