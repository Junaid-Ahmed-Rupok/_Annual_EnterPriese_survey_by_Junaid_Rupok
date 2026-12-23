from pathlib import Path

import pandas as pd
import pytest

from nz_enterprise import ingest, synthetic
from nz_enterprise.schema import FILE_NAME


@pytest.fixture(scope="session")
def raw() -> pd.DataFrame:
    return synthetic.suppress(synthetic.frame())


@pytest.fixture(scope="session")
def csv(raw: pd.DataFrame, tmp_path_factory: pytest.TempPathFactory) -> Path:
    return synthetic.write(tmp_path_factory.mktemp("raw") / FILE_NAME, raw)


@pytest.fixture(scope="session")
def tidy(csv: Path) -> pd.DataFrame:
    return ingest.load(csv)
