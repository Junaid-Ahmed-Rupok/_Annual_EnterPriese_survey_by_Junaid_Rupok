"""Audit v1 of this project using only the statistics saved in its own notebook."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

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
