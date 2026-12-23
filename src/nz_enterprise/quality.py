"""Quality gates. Each returns evidence, not just a verdict."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import pandas as pd

from .schema import ALL_INDUSTRIES, RELEASE, Release, Var


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    detail: str

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


MODEL_CODES = [
    Var.INCOME,
    Var.EXPENDITURE,
    Var.OPENING_STOCKS,
    Var.CLOSING_STOCKS,
    Var.SURPLUS,
    Var.ASSETS,
    Var.EQUITY_AND_LIABILITIES,
]


def wide(df: pd.DataFrame) -> pd.DataFrame:
    """One row per industry-year, one column per variable code (NZ$ millions only)."""
    money = df[(df["unit"] == "Dollars (millions)") & df["variable_code"].isin(MODEL_CODES)]
    return money.pivot(
        index=["year", "level", "industry_code", "industry"],
        columns="variable_code",
        values="value",
    )


def identity_residuals(df: pd.DataFrame) -> pd.DataFrame:
    """Accounting identities that must hold up to rounding, for every disclosed cell."""
    w = wide(df)
    checks = {
        "surplus = income - expenditure + stock change": (
            w[Var.INCOME]
            - w[Var.EXPENDITURE]
            + w[Var.CLOSING_STOCKS]
            - w[Var.OPENING_STOCKS]
            - w[Var.SURPLUS]
        ),
        "assets = equity + liabilities": w[Var.ASSETS] - w[Var.EQUITY_AND_LIABILITIES],
    }
    return pd.DataFrame(checks)


def duplicated_industries(df: pd.DataFrame) -> int:
    """Count industries published at Level 4 that are identical to their Level 3 parent."""
    levels = {
        level: part.pivot(index="industry", columns=["year", "variable_code"], values="value")
        for level, part in df[df["level"].isin(["Level 3", "Level 4"])]
        .drop_duplicates(["level", "industry", "year", "variable_code"])
        .groupby("level")
    }
    if len(levels) < 2:
        return 0
    shared = levels["Level 3"].index.intersection(levels["Level 4"].index)
    return sum(levels["Level 3"].loc[i].equals(levels["Level 4"].loc[i]) for i in shared)


def run_checks(df: pd.DataFrame, release: Release = RELEASE, tolerance: float = 3.0) -> list[Check]:
    """Run all gates. Tolerance is NZ$ millions: several independently rounded terms."""
    checks = [
        Check("row count", len(df) == release.rows, f"{len(df):,} of {release.rows:,}"),
        Check(
            "industry count",
            df["industry_code"].nunique() == release.industries,
            f"{df['industry_code'].nunique()} of {release.industries}",
        ),
        Check(
            "year coverage",
            set(df["year"]) == set(range(release.first_year, release.year + 1)),
            f"{df['year'].min()}-{df['year'].max()}",
        ),
    ]
    for name, residual in identity_residuals(df).items():
        observed = residual.dropna()
        ok = observed.abs().le(tolerance)
        share = float(ok.mean()) if len(observed) else 0.0
        checks.append(
            Check(str(name), share >= 0.99, f"{share:.1%} of {len(observed):,} disclosed cells")
        )
    checks.append(_partition(df))
    checks.extend(_reconcile(df, release))
    return checks


def _partition(df: pd.DataFrame, tolerance: float = 0.005) -> Check:
    """Level 1 divisions must add up to the all-industries total, or they overlap."""
    income = wide(df).xs("Level 1", level="level")[Var.INCOME].droplevel("industry").unstack()
    total = income.pop(ALL_INDUSTRIES)
    complete = income.dropna().sum(axis=1)
    gap = (complete / total.loc[complete.index] - 1).abs()
    ok = len(gap) > 0 and bool(gap.le(tolerance).all())
    detail = f"largest gap {gap.max():.2%} over {len(gap)} years" if len(gap) else "no full year"
    return Check("divisions sum to total", ok, detail)


def _reconcile(df: pd.DataFrame, release: Release) -> list[Check]:
    total = df[
        (df["industry_code"] == ALL_INDUSTRIES)
        & (df["year"] == release.year)
        & (df["unit"] == "Dollars (millions)")
    ].set_index("variable_code")["value"]
    targets = [
        ("income", Var.INCOME, release.income_bn, 1e3, 0),
        ("expenditure", Var.EXPENDITURE, release.expenditure_bn, 1e3, 0),
        ("surplus", Var.SURPLUS, release.surplus_bn, 1e3, 0),
        ("assets", Var.ASSETS, release.assets_tn, 1e6, 1),
    ]
    out = []
    for label, code, published, scale, digits in targets:
        value = float(total.get(code, float("nan"))) / scale
        unit = "bn" if scale == 1e3 else "tn"
        out.append(
            Check(
                f"published {label}",
                round(value, digits) == published,
                f"computed {value:,.{digits + 1}f}{unit}, published {published:,.{digits}f}{unit}",
            )
        )
    return out


def suppression(df: pd.DataFrame, by: str) -> pd.Series:
    """Share of confidentialised cells, highest first."""
    return df.groupby(by)["suppressed"].mean().sort_values(ascending=False)


def imputation_bias(df: pd.DataFrame) -> pd.DataFrame:
    """What v1 did: fill suppressed cells with one global mean, then summarise by unit."""
    filled = df["value"].fillna(df["value"].mean())
    return pd.DataFrame(
        {
            "disclosed_median": df.groupby("unit")["value"].median(),
            "imputed_median": filled.groupby(df["unit"]).median(),
            "suppressed_share": df.groupby("unit")["suppressed"].mean(),
        }
    )
