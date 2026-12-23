"""Schema-faithful fake data for tests. Never used for anything reported as a finding."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .schema import ALL_INDUSTRIES, COLUMNS, Var

LABELS = {
    Var.INCOME: "Total income",
    Var.EXPENDITURE: "Total expenditure",
    Var.OPENING_STOCKS: "Opening stocks",
    Var.CLOSING_STOCKS: "Closing stocks",
    Var.SURPLUS: "Surplus before income tax",
    Var.ASSETS: "Total assets",
    Var.EQUITY_AND_LIABILITIES: "Total equity and liabilities",
}


def _row(year: int, node: tuple[str, str, str], var: str, value: float) -> list[str]:
    level, code, name = node
    text = f"{value:,.0f}"
    return [
        str(year),
        level,
        code,
        name,
        "Dollars (millions)",
        var,
        LABELS[var],
        "Financial performance",
        text,
        f"ANZSIC06 {code}",
    ]


def frame(n_divisions: int = 6, years: range = range(2013, 2025), seed: int = 0) -> pd.DataFrame:
    """Build a raw-format table in which every accounting identity holds exactly."""
    rng = np.random.default_rng(seed)
    base = rng.uniform(5_000, 90_000, n_divisions)
    margin = np.linspace(0.03, 0.35, n_divisions)
    rows: list[list[str]] = []
    for year in years:
        total = dict.fromkeys(LABELS, 0.0)
        for i in range(n_divisions):
            income = round(base[i] * 1.04 ** (year - years.start) * rng.normal(1, 0.02))
            opening, closing = round(income * 0.05), round(income * 0.055)
            surplus = round(income * (margin[i] + rng.normal(0, 0.005)))
            assets = round(income * 2.5)
            values = {
                Var.INCOME: income,
                Var.EXPENDITURE: income + closing - opening - surplus,
                Var.OPENING_STOCKS: opening,
                Var.CLOSING_STOCKS: closing,
                Var.SURPLUS: surplus,
                Var.ASSETS: assets,
                Var.EQUITY_AND_LIABILITIES: assets,
            }
            letter = chr(65 + i)
            for var, value in values.items():
                total[var] += value
                rows.append(_row(year, ("Level 1", letter * 2, f"Division {letter}"), var, value))
                # Single-child branch: published twice, at Level 3 and Level 4, as in the source.
                for level, code in (
                    ("Level 3", f"{letter * 2}11"),
                    ("Level 4", f"{letter * 2}111"),
                ):
                    rows.append(_row(year, (level, code, f"Industry {letter}"), var, value))
        for var, value in total.items():
            rows.append(_row(year, ("Level 1", ALL_INDUSTRIES, "All industries"), var, value))
        for i in range(n_divisions):
            letter = chr(65 + i)
            for unit, var, label, value in (
                ("Dollars", "H34", "Total income per employee count", f"{250_000 + 1000 * i:,}"),
                ("Percentage", "H40", "Return on total assets", str(4 + i)),
            ):
                rows.append(
                    [
                        str(year),
                        "Level 1",
                        letter * 2,
                        f"Division {letter}",
                        unit,
                        var,
                        label,
                        "Financial ratios",
                        value,
                        f"ANZSIC06 {letter}",
                    ]
                )
    return pd.DataFrame(rows, columns=list(COLUMNS))


def suppress(raw: pd.DataFrame, share: float = 0.2, seed: int = 1) -> pd.DataFrame:
    """Hide a random share of Level 3 and Level 4 cells behind the 'C' marker."""
    out = raw.copy()
    eligible = out.index[out["Industry_aggregation_NZSIOC"] != "Level 1"]
    rng = np.random.default_rng(seed)
    out.loc[rng.choice(eligible, int(share * len(eligible)), replace=False), "Value"] = "C"
    return out


def write(path: Path, raw: pd.DataFrame) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw.to_csv(path, index=False, lineterminator="\r\n")
    return path
