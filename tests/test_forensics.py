"""These numbers back the README's audit claims. If one changes, the README is wrong."""

import json
from pathlib import Path

import numpy as np
import pytest

from nz_enterprise import forensics

NOTEBOOK = Path(__file__).parents[1] / "archive/v1-original-eda/Annual_EnterPriese_survey.ipynb"


def test_global_mean_is_also_a_quartile():
    mean = forensics.global_mean(NOTEBOOK)
    assert mean == 19857.16
    levels = forensics.quartiles(NOTEBOOK, "Industry_aggregation_NZSIOC")
    assert (levels["q3"] == mean).all()


def test_percentages_contain_an_impossible_value():
    units = forensics.quartiles(NOTEBOOK, "Units")
    assert units.loc["percentage", "max"] == forensics.global_mean(NOTEBOOK)
    assert units["count"].sum() == 55_620


def test_twelve_years_not_one():
    variables = forensics.quartiles(NOTEBOOK, "Variable_code")
    assert (variables["count"] == 139 * 12).all()


@pytest.mark.parametrize("pair", [("cc15", "cc151"), ("cc31", "cc311"), ("cc32", "cc321")])
def test_parent_and_child_industries_are_identical(pair):
    codes = forensics.quartiles(NOTEBOOK, "Industry_code_NZSIOC")
    np.testing.assert_array_equal(codes.loc[pair[0]], codes.loc[pair[1]])


def test_headline_totals_match_the_release():
    peak = forensics.quartiles(NOTEBOOK, "Variable_name")["max"]
    assert round(peak["total income"] / 1e3) == 980
    assert round(peak["total expenditure"] / 1e3) == 857


def test_at_least_a_fifth_of_rows_were_filled_in():
    """The 75th and 95th percentiles are both the mean, so every value between them is too."""
    text = NOTEBOOK.read_text(encoding="utf-8")
    assert "Q3: 19857.16" in text
    assert "Top 5% of values exceed 19,857" in text


def test_a_single_industry_cannot_outearn_the_economy():
    """Petroleum's peak 'value' exceeds national income in NZ$ millions: it is another unit."""
    industry = forensics.quartiles(NOTEBOOK, "Industry_name_NZSIOC")
    economy = forensics.quartiles(NOTEBOOK, "Variable_name").loc["total income", "max"]
    assert industry.loc["petroleum and coal product manufacturing", "max"] > 4 * economy


def test_replay_separates_commas_from_confidential_cells(csv, raw):
    result = forensics.replay(csv)
    assert result["confidential"] == (raw["Value"] == "C").sum()
    assert result["real_numbers_lost_to_commas"] == raw["Value"].str.contains(",").sum()
    parts = result["confidential"] + result["real_numbers_lost_to_commas"]
    assert result["overwritten"] == parts


def test_published_replay_reproduces_v1_exactly():
    metrics = json.loads((NOTEBOOK.parents[2] / "results/metrics.json").read_text())
    replayed = metrics["v1_replay"]
    assert replayed["mean"] == replayed["upper_quartile"] == forensics.global_mean(NOTEBOOK)
    assert replayed["real_numbers_lost_to_commas"] == 12_750
    assert replayed["confidential"] == 2_406
