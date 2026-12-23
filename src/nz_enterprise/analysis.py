"""Economics. Every function works within one unit and one level of the hierarchy."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from scipy import stats

from .quality import wide
from .schema import ALL_INDUSTRIES, Var


def _slice(df: pd.DataFrame, level: str) -> pd.DataFrame:
    return pd.DataFrame(wide(df).xs(level, level="level"))


def national(df: pd.DataFrame) -> pd.DataFrame:
    """All-industries series, NZ$ millions, with derived ratios."""
    w = _slice(df, "Level 1").xs(ALL_INDUSTRIES, level="industry_code").droplevel("industry")
    out = pd.DataFrame(
        {
            "income": w[Var.INCOME],
            "expenditure": w[Var.EXPENDITURE],
            "surplus": w[Var.SURPLUS],
            "assets": w[Var.ASSETS],
        }
    )
    out["margin"] = out["surplus"] / out["income"]
    out["return_on_assets"] = out["surplus"] / out["assets"]
    return out


def divisions(df: pd.DataFrame) -> pd.DataFrame:
    """Level 1 divisions only: a non-overlapping partition, so sums are legitimate."""
    w = _slice(df, "Level 1").reset_index()
    w = w[w["industry_code"] != ALL_INDUSTRIES]
    out = w[["year", "industry_code", "industry"]].copy()
    out["income"], out["surplus"] = w[Var.INCOME], w[Var.SURPLUS]
    out["margin"] = out["surplus"] / out["income"]
    return out


def cagr(series: pd.Series) -> float:
    """Compound annual growth between the first and last disclosed year."""
    s = series.dropna().sort_index()
    if len(s) < 2 or s.iloc[0] <= 0 or s.iloc[-1] <= 0:
        return float("nan")
    return float((s.iloc[-1] / s.iloc[0]) ** (1 / (s.index[-1] - s.index[0])) - 1)


def league(df: pd.DataFrame) -> pd.DataFrame:
    """Division scorecard for the latest year: size, profitability, stability, growth."""
    d = divisions(df)
    latest = d[d["year"] == d["year"].max()].set_index("industry")
    by = d.groupby("industry")
    out = pd.DataFrame(
        {
            "income": latest["income"],
            "margin": latest["margin"],
            "median_margin": by["margin"].median(),
            "margin_iqr": by["margin"].quantile(0.75) - by["margin"].quantile(0.25),
            "income_cagr": d.set_index("year").groupby("industry")["income"].apply(cagr),
        }
    )
    return out.sort_values("income", ascending=False)


def concentration(df: pd.DataFrame) -> pd.Series:
    """Herfindahl-Hirschman index of division income shares (0-10,000).

    Years with a suppressed division are omitted: a partial sum would understate the base.
    """
    table = divisions(df).pivot(index="year", columns="industry", values="income")
    table = table.dropna(axis=0)
    share = table.div(table.sum(axis=1), axis=0)
    return (share.pow(2).sum(axis=1) * 10_000).rename("hhi")


@dataclass(frozen=True)
class FriedmanResult:
    statistic: float
    p_value: float
    kendalls_w: float
    industries: int
    years: int


def margin_differences(df: pd.DataFrame) -> FriedmanResult:
    """Do divisions differ consistently in margin, year after year?

    The same divisions are observed each year, so rows are not independent and one-way ANOVA is
    invalid. Friedman's test blocks on year; Kendall's W is the effect size (0 none, 1 perfect).
    """
    table = divisions(df).pivot(index="year", columns="industry", values="margin")
    table = table.dropna(axis=1)
    n, k = table.shape
    if n < 2 or k < 3:
        raise ValueError("need at least 2 years and 3 fully disclosed divisions")
    res = stats.friedmanchisquare(*(table[c].to_numpy() for c in table.columns))
    stat = float(res.statistic)
    return FriedmanResult(stat, float(res.pvalue), stat / (n * (k - 1)), k, n)
