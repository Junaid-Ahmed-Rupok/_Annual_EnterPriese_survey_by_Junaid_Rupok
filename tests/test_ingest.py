import pytest

from nz_enterprise import ingest, synthetic
from nz_enterprise.schema import FILE_NAME


def test_suppressed_cells_stay_missing(raw, tidy):
    assert tidy["suppressed"].sum() == (raw["Value"] == "C").sum() > 0
    assert tidy.loc[tidy["suppressed"], "value"].isna().all()
    assert tidy.loc[~tidy["suppressed"], "value"].notna().all()


def test_thousands_separators_are_parsed(raw, tidy):
    commas = raw["Value"].str.contains(",")
    expected = raw.loc[commas, "Value"].str.replace(",", "").astype(float)
    assert (tidy.loc[commas, "value"] == expected).all()


@pytest.mark.parametrize(
    ("column", "value", "message"),
    [
        ("Value", "n/a?", "unparseable"),
        ("Units", "Euros", "unknown unit"),
        ("Industry_aggregation_NZSIOC", "Level 9", "unknown level"),
    ],
)
def test_contract_violations_fail_loudly(tmp_path, column, value, message):
    bad = synthetic.frame()
    bad.loc[0, column] = value
    with pytest.raises(ingest.ContractError, match=message):
        ingest.load(synthetic.write(tmp_path / "bad.csv", bad))


def test_missing_column_and_duplicate_key(tmp_path):
    raw = synthetic.frame()
    with pytest.raises(ingest.ContractError, match="missing columns"):
        ingest.load(synthetic.write(tmp_path / "a.csv", raw.drop(columns="Units")))
    raw.loc[len(raw)] = raw.loc[0]
    with pytest.raises(ingest.ContractError, match="share the key"):
        ingest.load(synthetic.write(tmp_path / "b.csv", raw))


def test_download_is_atomic_and_reuses_file(tmp_path):
    source = tmp_path / "source.csv"
    source.write_text("hello")
    target = ingest.download(tmp_path / "raw", url=source.as_uri())
    assert target.name == FILE_NAME and target.read_text() == "hello"
    assert not list(target.parent.glob("*.part"))
    source.write_text("changed")
    assert ingest.download(tmp_path / "raw", url=source.as_uri()).read_text() == "hello"


def test_label_drift_is_resolved_to_the_latest_name(tmp_path):
    raw = synthetic.frame()
    old = raw["Year"].eq("2013") & raw["Industry_code_NZSIOC"].eq("AA")
    raw.loc[old, "Industry_name_NZSIOC"] = "DIVISION a"
    df = ingest.load(synthetic.write(tmp_path / "drift.csv", raw))
    assert set(df.loc[df["industry_code"].eq("AA"), "industry"]) == {"Division A"}
