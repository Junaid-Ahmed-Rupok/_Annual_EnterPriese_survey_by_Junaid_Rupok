"""Acquire the raw file, prove which bytes were used, and parse it without losing information."""

from __future__ import annotations

import hashlib
import logging
import shutil
import urllib.request
from pathlib import Path

import pandas as pd

from .schema import COLUMNS, FILE_NAME, LEVELS, NOT_PUBLISHED, SOURCE_URL, UNITS

log = logging.getLogger(__name__)


class ContractError(ValueError):
    """The source file does not match the data contract."""


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def download(raw_dir: Path, url: str = SOURCE_URL, timeout: float = 120.0) -> Path:
    """Download the CSV unless it is already present, writing atomically."""
    target = raw_dir / FILE_NAME
    if target.exists():
        log.info("using existing %s", target)
        return target
    raw_dir.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(".part")
    with urllib.request.urlopen(url, timeout=timeout) as src, partial.open("wb") as dst:
        shutil.copyfileobj(src, dst)
    partial.replace(target)
    log.info("downloaded %s (sha256 %s)", target, sha256(target))
    return target


def load(path: Path) -> pd.DataFrame:
    """Read the CSV as text, enforce the contract, and return a typed tidy frame.

    Suppressed cells stay missing and are flagged. They are never imputed.
    """
    raw = pd.read_csv(path, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    raw.columns = raw.columns.str.strip()
    if missing := [c for c in COLUMNS if c not in raw.columns]:
        raise ContractError(f"missing columns: {missing}")

    df = raw[list(COLUMNS)].rename(columns=COLUMNS)
    df = df.apply(lambda col: col.str.strip())
    df["year"] = pd.to_numeric(df["year"], errors="raise").astype(int)

    _check_domain(df, "level", LEVELS)
    _check_domain(df, "unit", UNITS)

    df["suppressed"] = df["value_raw"].isin(NOT_PUBLISHED)
    numeric = pd.to_numeric(df["value_raw"].str.replace(",", "", regex=False), errors="coerce")
    unexplained = numeric.isna() & ~df["suppressed"]
    if unexplained.any():
        tokens = sorted(df.loc[unexplained, "value_raw"].unique())[:5]
        raise ContractError(f"{int(unexplained.sum())} unparseable values, e.g. {tokens}")
    df["value"] = numeric.astype(float)

    # Labels drift between releases ("Public Order" / "Public order"); codes do not.
    latest = df.sort_values("year", kind="stable").drop_duplicates("industry_code", keep="last")
    df["industry"] = df["industry_code"].map(latest.set_index("industry_code")["industry"])

    key = ["year", "level", "industry_code", "variable_code", "variable", "unit"]
    if df.duplicated(key).any():
        raise ContractError(f"{int(df.duplicated(key).sum())} rows share the key {key}")
    return df.drop(columns="value_raw")


def _check_domain(df: pd.DataFrame, column: str, allowed: tuple[str, ...]) -> None:
    if unknown := sorted(set(df[column]) - set(allowed)):
        raise ContractError(f"unknown {column} values: {unknown[:5]}")
