"""Figures. Each function takes tidy results and writes exactly one image."""

from __future__ import annotations

from pathlib import Path
from textwrap import fill
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, PercentFormatter

from .theme import AQUA, BLUE, DIVERGING, GRID, INK, MUTED, ORANGE, SURFACE, finish, style

STATS_NZ = "Source: Stats NZ, Annual enterprise survey 2024 (provisional), CC BY 4.0."


def national(series: pd.DataFrame, path: Path) -> Path:
    with style():
        fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5.4), width_ratios=[3, 2])
        fig.subplots_adjust(left=0.06, right=0.97, wspace=0.18)
        years = series.index
        for column, colour in (("income", BLUE), ("expenditure", ORANGE)):
            left.plot(years, series[column] / 1e3, color=colour)
            end = series[column].iloc[-1] / 1e3
            left.annotate(
                f"{column.title()}\n{end:,.0f}", (years[-1], end), (8, 0), size=10,
                textcoords="offset points", ha="left", va="center",
            )  # fmt: skip
        left.fill_between(
            years, series["income"] / 1e3, series["expenditure"] / 1e3, color=BLUE, alpha=0.15
        )
        left.set_xlim(years[0] - 0.4, years[-1] + 2.1)
        left.set_title("NZ$ billions", loc="left", size=10, color=MUTED)
        right.plot(years, series["margin"], color=AQUA)
        right.set_title("Surplus before tax, share of income", loc="left", size=10, color=MUTED)
        right.yaxis.set_major_formatter(PercentFormatter(1))
        right.set_ylim(0, series["margin"].max() * 1.2)
        for ax in (left, right):
            ax.set_xticks(years[::2])
        first, last = series["income"].iloc[0], series["income"].iloc[-1]
        return finish(
            fig,
            path,
            f"All industries earned NZ${last / 1e3:,.0f}bn in FY{years[-1]}",
            f"Income is {last / first - 1:+.0%} against FY{years[0]}, in current prices",
            STATS_NZ,
        )


def margin_heatmap(divisions: pd.DataFrame, path: Path) -> Path:
    table = divisions.pivot(index="industry", columns="year", values="margin")
    table = table.loc[table.median(axis=1).sort_values(ascending=False).index]
    limit = float(np.nanquantile(table.abs().to_numpy(), 0.98))
    with style():
        fig, ax = plt.subplots(figsize=(12, 1.9 + 0.42 * len(table)))
        fig.subplots_adjust(left=0.36, right=0.98)
        ax.grid(False)
        ax.pcolormesh(
            table.to_numpy(), cmap=DIVERGING, vmin=-limit, vmax=limit, edgecolor=SURFACE, lw=2
        )
        for (row, col), value in np.ndenumerate(table.to_numpy()):
            text = "C" if np.isnan(value) else f"{value:.0%}"
            ax.text(col + 0.5, row + 0.5, text, ha="center", va="center", size=9, color=INK)
        ax.set_yticks(np.arange(len(table)) + 0.5, [fill(str(n), 44) for n in table.index])
        ax.set_xticks(np.arange(table.shape[1]) + 0.5, table.columns)
        ax.invert_yaxis()
        ax.spines["bottom"].set_visible(False)
        return finish(
            fig,
            path,
            f"{table.index[0]} keeps the most of each dollar",
            "Surplus before tax as a share of income, by division, highest median first. "
            "C = not published",
            STATS_NZ,
        )


def risk_return(league: pd.DataFrame, path: Path) -> Path:
    data = league.dropna(subset=["median_margin", "margin_iqr"])
    with style():
        fig, ax = plt.subplots(figsize=(12, 7))
        fig.subplots_adjust(left=0.08, right=0.96)
        size = 60 + 1400 * data["income"].fillna(0) / data["income"].max()
        ax.scatter(
            data["margin_iqr"], data["median_margin"], s=size, color=BLUE, alpha=0.75,
            edgecolor=SURFACE, linewidth=2,
        )  # fmt: skip
        notable = set(data["median_margin"].nlargest(4).index)
        notable |= set(data["margin_iqr"].nlargest(3).index)
        for name in notable:
            point = (data.loc[name, "margin_iqr"], data.loc[name, "median_margin"])
            radius = float(np.sqrt(size[name]) / 2)
            ax.annotate(
                str(name)[:42], point, (0, radius + 5), textcoords="offset points",
                ha="center", size=9,
            )  # fmt: skip
        ax.xaxis.set_major_formatter(PercentFormatter(1))
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.margins(0.14)
        ax.set_xlabel("Year-to-year spread in margin (interquartile range)")
        ax.set_ylabel("Median margin")
        return finish(
            fig,
            path,
            "Which margins hold up year after year",
            "Each division's median margin against its spread. Bubble area = latest income",
            STATS_NZ,
        )


def suppression(share: pd.Series, path: Path, top: int = 15) -> Path:
    data = share.head(top).iloc[::-1]
    with style():
        fig, ax = plt.subplots(figsize=(12, 1.9 + 0.34 * len(data)))
        fig.subplots_adjust(left=0.36, right=0.94)
        ax.barh(data.index, data, color=BLUE, height=0.62)
        for y, value in enumerate(data):
            ax.text(value, y, f"  {value:.0%}", va="center", size=10)
        ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.grid(axis="y", visible=False)
        return finish(
            fig,
            path,
            "Where the official data goes dark",
            "Share of cells Stats NZ does not publish, by financial variable",
            STATS_NZ,
        )


def imputation_fingerprint(quartiles: pd.DataFrame, mean: float, path: Path) -> Path:
    """Show quartiles from the v1 notebook stacking up on the value used to fill gaps."""
    data = quartiles.drop(index="total equity and liabilities", errors="ignore")
    data = data.sort_values(["median", "q3"])
    hit = np.isclose(data[["median", "q3"]], mean, atol=0.01)
    with style():
        fig, ax = plt.subplots(figsize=(12, 7.2))
        fig.subplots_adjust(left=0.27, right=0.96)
        ax.axvline(mean, color=ORANGE, lw=9, alpha=0.22)
        ax.axvline(mean, color=ORANGE, lw=1.2)
        for y, (_, row) in enumerate(data.iterrows()):
            ax.plot([max(row["q1"], 1), row["q3"]], [y, y], color=BLUE, lw=5, alpha=0.55)
            for column in ("median", "q3"):
                on_mean = bool(np.isclose(row[column], mean, atol=0.01))
                ax.scatter(
                    row[column], y, s=95 if on_mean else 60, zorder=3,
                    color=ORANGE if on_mean else BLUE, edgecolor=SURFACE, linewidth=2,
                    marker="o" if column == "median" else "D",
                )  # fmt: skip
        ax.set_yticks(range(len(data)), [str(i).capitalize() for i in data.index])
        ax.set_xscale("log")
        ax.set_xlim(0.8, 60_000)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("Value as stored in v1 (log scale)")
        ax.text(mean * 0.86, len(data) - 0.35, f"{mean:,.2f}", ha="right", size=11, weight="bold")
        ax.set_ylim(-0.7, len(data) + 0.1)
        keys = [
            Line2D([], [], color=BLUE, lw=5, alpha=0.55, label="Q1 to Q3"),
            Line2D([], [], color=MUTED, marker="o", lw=0, ms=8, label="Median"),
            Line2D([], [], color=MUTED, marker="D", lw=0, ms=7, label="Upper quartile"),
            Line2D([], [], color=ORANGE, marker="s", lw=0, ms=9, label="Equals the filled-in mean"),
        ]
        ax.legend(handles=keys, loc="upper left", frameon=False, labelcolor=INK)
        rows = int(hit.any(axis=1).sum())
        return finish(
            fig,
            path,
            f"One number, {mean:,.2f}, shows up everywhere",
            f"In {rows} of {len(data)} variables a quartile lands exactly on the global mean "
            "that v1 wrote over every value it could not read",
            "Source: statistics saved in archive/v1-original-eda/Annual_EnterPriese_survey.ipynb.",
        )


def lost_numbers(replay: dict[str, Any], path: Path) -> Path:
    """Published figures that v1 erased, by survey year."""
    lost = pd.Series(replay["commas_by_year"])
    with style():
        fig, ax = plt.subplots(figsize=(12, 5))
        fig.subplots_adjust(left=0.06, right=0.97)
        ax.bar(lost.index, lost, color=ORANGE, width=0.72)
        for x, value in enumerate(lost):
            ax.text(x, value + 35, f"{value:,}", ha="center", size=11, weight="bold")
        ax.set_ylim(0, lost.max() * 1.15)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
        ax.grid(axis="x", visible=False)
        affected = lost[lost > 0].index
        return finish(
            fig,
            path,
            f"A comma erased {replay['real_numbers_lost_to_commas']:,} real numbers",
            f"Published figures that v1 overwrote with {replay['mean']:,.2f}, by financial year. "
            f"Only {affected[0]} to {affected[-1]} were written like 541,042",
            STATS_NZ,
        )


def sector_growth(published: pd.DataFrame, path: Path) -> Path:
    """Income and expenditure for the sectors with a full published series."""
    full = published.groupby("industry").filter(lambda g: g["year"].nunique() >= 11)
    table = full.pivot(index="industry", columns="year", values="income")
    order = table[2024].div(table[2014]).sort_values(ascending=False)
    with style():
        fig, axes = plt.subplots(1, len(order), figsize=(12, 5.2), sharey=True)
        fig.subplots_adjust(left=0.05, right=0.965, wspace=0.12)
        for ax, (name, ratio) in zip(axes, order.items(), strict=True):
            part = full[full["industry"] == name].set_index("year").sort_index()
            base = float(part["income"].to_dict()[2014])
            income, cost = part["income"] / base * 100, part["expenditure"] / base * 100
            ax.fill_between(part.index, cost, income, color=BLUE, alpha=0.18)
            ax.plot(part.index, income, color=BLUE)
            ax.plot(part.index, cost, color=ORANGE)
            ax.scatter(2024, income.iloc[-1], color=BLUE, s=60, edgecolor=SURFACE, lw=2, zorder=3)
            ax.annotate(
                f"{ratio:.2f}x", (2024, income.iloc[-1]), (-2, 16), ha="right",
                textcoords="offset points", size=14, weight="bold",
            )  # fmt: skip
            ax.set_title(str(name), loc="left", size=10.5, color=INK)
            ax.set_xticks([2014, 2019, 2024])
            ax.set_ylim(0, 320)
        keys = [
            Line2D([], [], color=BLUE, label="Income"),
            Line2D([], [], color=ORANGE, label="Expenditure"),
        ]
        axes[0].legend(handles=keys, loc="lower right", frameon=False, labelcolor=INK)
        return finish(
            fig,
            path,
            f"{order.index[0]} nearly tripled its income in ten years",
            "Index: each industry's own FY2014 income = 100. The shaded gap is income above cost",
            "Source: Stats NZ AES via Figure.NZ, CC BY 4.0. Current prices. FY2024 provisional.",
        )


def sector_margin(published: pd.DataFrame, path: Path) -> Path:
    latest = published[published["year"] == 2024].set_index("industry")
    share = (1 - latest["expenditure"] / latest["income"]).sort_values()
    with style():
        fig, ax = plt.subplots(figsize=(12, 5))
        fig.subplots_adjust(left=0.32, right=0.93)
        names = [f"{n}\nNZ${latest.loc[n, 'income'] / 1e3:,.1f}bn income" for n in share.index]
        ax.barh(names, share, color=BLUE, height=0.6)
        for y, value in enumerate(share):
            ax.text(value, y, f"  {value:.1%}", va="center", size=12, weight="bold")
        ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.grid(axis="y", visible=False)
        ax.axvline(0, color=GRID)
        big = str(latest["income"].idxmax())
        return finish(
            fig,
            path,
            "Big is not the same as profitable",
            f"Income left after expenditure, FY2024. {big}, the largest here, "
            f"keeps {share[big]:.1%}",
            "Source: Stats NZ AES via Figure.NZ, CC BY 4.0. Before stock changes. Provisional.",
        )
