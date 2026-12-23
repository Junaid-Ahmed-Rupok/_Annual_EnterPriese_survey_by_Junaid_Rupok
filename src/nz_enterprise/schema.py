"""The data contract: every assumption about the source file lives here."""

from __future__ import annotations

from dataclasses import dataclass

SOURCE_PAGE = (
    "https://www.stats.govt.nz/information-releases/"
    "annual-enterprise-survey-2024-financial-year-provisional/"
)
FILE_NAME = "annual-enterprise-survey-2024-financial-year-provisional.csv"
SOURCE_URL = (
    "https://www.stats.govt.nz/assets/Uploads/Annual-enterprise-survey/"
    "Annual-enterprise-survey-2024-financial-year-provisional/Download-data/" + FILE_NAME
)

COLUMNS: dict[str, str] = {
    "Year": "year",
    "Industry_aggregation_NZSIOC": "level",
    "Industry_code_NZSIOC": "industry_code",
    "Industry_name_NZSIOC": "industry",
    "Units": "unit",
    "Variable_code": "variable_code",
    "Variable_name": "variable",
    "Variable_category": "category",
    "Value": "value_raw",
    "Industry_code_ANZSIC06": "anzsic06",
}

LEVELS = ("Level 1", "Level 3", "Level 4")
UNITS = ("Dollars (millions)", "Dollars", "Percentage")
ALL_INDUSTRIES = "99999"
# Stats NZ symbols: confidential, suppressed for quality, not available.
NOT_PUBLISHED = ("C", "S", "..")


class Var:
    """Variable codes used by the analysis. Codes are stable; labels are not."""

    INCOME = "H01"
    EXPENDITURE = "H08"
    OPENING_STOCKS = "H21"
    CLOSING_STOCKS = "H22"
    SURPLUS = "H23"
    ASSETS = "H24"
    EQUITY_AND_LIABILITIES = "H30"


@dataclass(frozen=True)
class Release:
    """Published headline facts, used as known answers for reconciliation."""

    year: int = 2024
    rows: int = 55_620
    industries: int = 139
    first_year: int = 2013
    # NZ$ billions, from the Stats NZ information release of 27 June 2025.
    income_bn: float = 980.0
    expenditure_bn: float = 857.0
    surplus_bn: float = 121.0
    assets_tn: float = 2.9


RELEASE = Release()
