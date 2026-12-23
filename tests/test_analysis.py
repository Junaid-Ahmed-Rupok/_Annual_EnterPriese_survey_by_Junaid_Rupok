import math

import pandas as pd
import pytest

from nz_enterprise import analysis


def test_cagr_known_answer():
    assert analysis.cagr(pd.Series({2014: 100.0, 2016: 121.0})) == pytest.approx(0.10)
    assert math.isnan(analysis.cagr(pd.Series({2014: -5.0, 2016: 10.0})))
    assert math.isnan(analysis.cagr(pd.Series({2014: 5.0})))


def test_national_is_not_a_sum_over_levels(tidy):
    series = analysis.national(tidy)
    expected = analysis.divisions(tidy).groupby("year")["income"].sum()
    pd.testing.assert_series_equal(series["income"], expected, check_names=False)


def test_concentration_bounds(tidy):
    hhi = analysis.concentration(tidy)
    assert hhi.between(10_000 / 6, 10_000).all()


def test_equal_shares_give_minimum_hhi(tidy):
    equal = tidy.copy()
    income = equal["variable_code"].eq("H01") & equal["industry_code"].ne("99999")
    equal.loc[income, "value"] = 100.0
    assert analysis.concentration(equal).to_numpy() == pytest.approx(10_000 / 6)


def test_friedman_finds_the_planted_effect(tidy):
    result = analysis.margin_differences(tidy)
    assert result.kendalls_w > 0.95
    assert result.p_value < 1e-6
    assert (result.industries, result.years) == (6, 12)


def test_friedman_needs_enough_data(tidy):
    with pytest.raises(ValueError, match="at least"):
        analysis.margin_differences(tidy[tidy["year"] == 2024])
