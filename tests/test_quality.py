import pandas as pd

from nz_enterprise import ingest, quality, synthetic


def _result(checks, name):
    return next(c for c in checks if c.name == name)


def test_identities_and_partition_hold(tidy):
    checks = quality.run_checks(tidy)
    for name in (
        "surplus = income - expenditure + stock change",
        "assets = equity + liabilities",
        "divisions sum to total",
        "year coverage",
    ):
        assert _result(checks, name).passed, name


def test_gates_catch_a_broken_ledger(tidy):
    broken = tidy.copy()
    surplus = broken["variable_code"].eq("H23") & broken["industry_code"].eq("AA")
    broken.loc[surplus, "value"] += 500
    check = _result(quality.run_checks(broken), "surplus = income - expenditure + stock change")
    assert not check.passed


def test_partition_check_catches_double_counting(tidy):
    extra = tidy[tidy["industry_code"].eq("AA")].assign(industry_code="ZZ", industry="Overlap")
    checks = quality.run_checks(pd.concat([tidy, extra], ignore_index=True))
    assert not _result(checks, "divisions sum to total").passed


def test_reconciliation_rejects_wrong_totals(tidy):
    assert not _result(quality.run_checks(tidy), "published income").passed


def test_duplicate_branches_are_counted(tmp_path):
    clean = ingest.load(synthetic.write(tmp_path / "clean.csv", synthetic.frame(n_divisions=4)))
    assert quality.duplicated_industries(clean) == 4


def test_global_mean_imputation_distorts_the_median(tidy):
    bias = quality.imputation_bias(tidy).loc["Dollars (millions)"]
    assert bias["suppressed_share"] > 0
    assert bias["imputed_median"] != bias["disclosed_median"]
