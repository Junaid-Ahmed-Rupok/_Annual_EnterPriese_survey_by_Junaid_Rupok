"""Command line: `aes fetch`, `aes check`, `aes report`, `aes audit`."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from collections.abc import Sequence
from pathlib import Path

import pandas as pd

from . import forensics, ingest, plots, quality, report
from .schema import FILE_NAME

NOTEBOOK = Path("archive/v1-original-eda/Annual_EnterPriese_survey.ipynb")
METRICS = Path("results/metrics.json")
PUBLISHED = Path("data/reference/published_industries.csv")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="aes", description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/raw") / FILE_NAME)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("fetch", help="download the official CSV")
    commands.add_parser("check", help="run the quality gates")
    rep = commands.add_parser("report", help="run the full analysis")
    rep.add_argument("--out", type=Path, default=Path("results"))
    rep.add_argument("--readme", type=Path, help="also embed the results in this file")
    audit = commands.add_parser("audit", help="rebuild the figures that need no download")
    audit.add_argument("--out", type=Path, default=Path("assets"))
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = _parser().parse_args(argv)
    if args.command == "fetch":
        ingest.download(args.data.parent)
        return 0
    if args.command == "audit":
        mean = forensics.global_mean(NOTEBOOK)
        table = forensics.quartiles(NOTEBOOK, "Variable_name")
        plots.imputation_fingerprint(table, mean, args.out / "imputation_fingerprint.png")
        replay = json.loads(METRICS.read_text(encoding="utf-8"))["v1_replay"]
        plots.lost_numbers(replay, args.out / "lost_numbers.png")
        published = pd.read_csv(PUBLISHED)
        plots.sector_growth(published, args.out / "sector_growth.png")
        plots.sector_margin(published, args.out / "sector_margin.png")
        return 0
    if not args.data.exists():
        print(f"{args.data} not found. Run `aes fetch` first.", file=sys.stderr)
        return 2
    if args.command == "check":
        checks = quality.run_checks(ingest.load(args.data))
        for c in checks:
            print(f"{'PASS' if c.passed else 'FAIL'}  {c.name}: {c.detail}")
        return 0 if all(c.passed for c in checks) else 1
    report.build(args.data, args.out)
    if args.readme:
        report.embed(args.readme, args.out / "RESULTS.md")
    print(f"wrote {args.out}/")
    return 0
