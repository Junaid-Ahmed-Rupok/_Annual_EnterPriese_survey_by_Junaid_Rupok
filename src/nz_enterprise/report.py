"""Turn results into files, and keep the README's numbers generated rather than typed."""

from __future__ import annotations

import json
import platform
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from typing import Any

import pandas as pd

from . import analysis, forensics, plots, quality
from .ingest import load, sha256
from .schema import SOURCE_PAGE

START, END = "<!-- results:start -->", "<!-- results:end -->"


def build(csv: Path, out: Path) -> dict[str, Any]:
    """Run the whole analysis and write metrics, tables, figures and a Markdown summary."""
    df = load(csv)
    checks = quality.run_checks(df)
    series, div, league = analysis.national(df), analysis.divisions(df), analysis.league(df)
    hhi = analysis.concentration(df)
    test = analysis.margin_differences(df)

    figures = out / "figures"
    plots.national(series, figures / "national.png")
    plots.margin_heatmap(div, figures / "margin_heatmap.png")
    plots.risk_return(league, figures / "risk_return.png")
    plots.suppression(quality.suppression(df, "variable"), figures / "suppression.png")

    replay = forensics.replay(csv)
    plots.lost_numbers(replay, figures / "v1_lost_numbers.png")

    tables = out / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    series.to_csv(tables / "national.csv", float_format="%.6g")
    league.to_csv(tables / "division_league.csv", float_format="%.6g")
    quality.imputation_bias(df).to_csv(tables / "imputation_bias.csv", float_format="%.6g")

    metrics: dict[str, Any] = {
        "provenance": {
            "source": SOURCE_PAGE,
            "sha256": sha256(csv),
            "python": platform.python_version(),
            "pandas": version("pandas"),
        },
        "rows": len(df),
        "suppressed_share": round(float(df["suppressed"].mean()), 4),
        "duplicated_industries": quality.duplicated_industries(df),
        "checks": [c.as_dict() for c in checks],
        "v1_replay": replay,
        "friedman": asdict(test),
        "hhi": {int(str(year)): round(float(value), 1) for year, value in hhi.items()},
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    (out / "RESULTS.md").write_text(summary(metrics, series, league), encoding="utf-8")
    return metrics


def _pct(value: float) -> str:
    return "not published" if pd.isna(value) else f"{value:.1%}"


def summary(metrics: dict[str, Any], series: pd.DataFrame, league: pd.DataFrame) -> str:
    """Markdown block with image paths relative to the results folder."""
    last = series.iloc[-1]
    passed = sum(c["passed"] for c in metrics["checks"])
    test = metrics["friedman"]
    lines = [
        f"**FY{series.index[-1]}, all industries:** NZ${last['income'] / 1e3:,.0f}bn income, "
        f"{_pct(last['margin'])} margin, {_pct(last['return_on_assets'])} return on assets.",
        "",
        f"**Not published by Stats NZ:** {metrics['suppressed_share']:.1%} of "
        f"{metrics['rows']:,} cells. They stay missing.",
        "",
        f"**Do divisions differ in margin?** Friedman chi-squared = {test['statistic']:.1f}, "
        f"p = {test['p_value']:.2g}, Kendall's W = {test['kendalls_w']:.2f} "
        f"({test['industries']} divisions over {test['years']} years).",
        "",
        "![National series](figures/national.png)",
        "",
        "![Margin heatmap](figures/margin_heatmap.png)",
        "",
        "![Margin against spread](figures/risk_return.png)",
        "",
        "![Suppression](figures/suppression.png)",
        "",
        "| Division | Income, NZ$bn | Margin | Median margin | Income growth per year |",
        "|---|--:|--:|--:|--:|",
    ]
    lines += [
        f"| {name} | "
        + ("not published" if pd.isna(row["income"]) else f"{row['income'] / 1e3:,.1f}")
        + f" | {_pct(row['margin'])} | {_pct(row['median_margin'])} | {_pct(row['income_cagr'])} |"
        for name, row in league.iterrows()
    ]
    lines += ["", f"**Quality gates: {passed} of {len(metrics['checks'])} passed**", ""]
    lines += ["| Gate | Result | Evidence |", "|---|---|---|"]
    lines += [
        f"| {c['name']} | {'pass' if c['passed'] else '**FAIL**'} | {c['detail']} |"
        for c in metrics["checks"]
    ]
    return "\n".join(lines) + "\n"


def embed(readme: Path, results: Path) -> None:
    """Replace the marked README block with the generated results."""
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise ValueError(f"{readme} has no {START} / {END} markers")
    head, rest = text.split(START, 1)
    tail = rest.split(END, 1)[1]
    prefix = results.parent.resolve().relative_to(readme.parent.resolve()).as_posix() + "/"
    body = results.read_text(encoding="utf-8").replace("](figures/", f"]({prefix}figures/")
    readme.write_text(f"{head}{START}\n{body}{END}{tail}", encoding="utf-8")
