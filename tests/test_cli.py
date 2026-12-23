import json
import shutil
from pathlib import Path

import pytest

from nz_enterprise import report
from nz_enterprise.cli import main

ROOT = Path(__file__).parents[1]
PNG = b"\x89PNG\r\n\x1a\n"


def test_report_end_to_end(csv, tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(f"before\n{report.START}\nold\n{report.END}\nafter\n")
    out = tmp_path / "results"
    argv = ["--data", str(csv), "report", "--out", str(out), "--readme", str(readme)]
    assert main(argv) == 0

    metrics = json.loads((out / "metrics.json").read_text())
    assert len(metrics["provenance"]["sha256"]) == 64
    figures = sorted((out / "figures").glob("*.png"))
    assert len(figures) == 5
    assert all(f.read_bytes().startswith(PNG) for f in figures)

    text = readme.read_text()
    assert text.startswith("before") and text.endswith("after\n") and "old" not in text
    assert "](results/figures/national.png)" in text


def test_report_embedding_is_idempotent(csv, tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(f"{report.START}\n{report.END}\n")
    argv = ["--data", str(csv), "report", "--out", str(tmp_path / "r"), "--readme", str(readme)]
    main(argv)
    first = readme.read_text()
    main(argv)
    assert readme.read_text() == first


def test_embed_requires_markers(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("no markers")
    with pytest.raises(ValueError, match="markers"):
        report.embed(readme, tmp_path / "RESULTS.md")


def test_check_exit_codes(csv, tmp_path, capsys):
    assert main(["--data", str(tmp_path / "none.csv"), "check"]) == 2
    assert main(["--data", str(csv), "check"]) == 1  # synthetic totals are not the published ones
    assert "FAIL  published income" in capsys.readouterr().out


def test_fetch_skips_existing(csv):
    assert main(["--data", str(csv), "fetch"]) == 0


def test_audit_rebuilds_readme_figures(tmp_path, monkeypatch):
    for part in ("archive", "data", "results"):
        shutil.copytree(ROOT / part, tmp_path / part)
    monkeypatch.chdir(tmp_path)
    assert main(["audit", "--out", "assets"]) == 0
    assert len(list((tmp_path / "assets").glob("*.png"))) == 4
