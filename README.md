<p align="center"><img src="assets/banner.svg" alt="Half a million businesses, one honest ledger. New Zealand Annual Enterprise Survey, FY2013 to FY2024" width="100%"></p>

<p align="center">
<a href="https://github.com/Junaid-Ahmed-Rupok/_Annual_EnterPriese_survey_by_Junaid_Rupok/actions/workflows/ci.yml"><img src="https://github.com/Junaid-Ahmed-Rupok/_Annual_EnterPriese_survey_by_Junaid_Rupok/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
<img src="https://img.shields.io/badge/python-3.11%2B-338ced" alt="Python 3.11 or later">
<img src="https://img.shields.io/badge/types-mypy-00a888" alt="Type checked with mypy">
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-9887ef" alt="MIT license"></a>
</p>

New Zealand's Annual Enterprise Survey is the country's most complete picture of business finances. This project turns its raw CSV into tested, reproducible results. It started as an audit of my own first analysis, which turned out to be wrong.

## The number that gave it away

Version 1 of this project was a notebook with tidy charts and p-values below 0.001. But its mean was also its upper quartile, to the cent.

![Quartiles of 14 financial variables. In four of them, a quartile equals 19,857.16, the global mean](assets/imputation_fingerprint.png)

Stats NZ hides confidential cells behind a `C`. Version 1 had filled each one with the same global average, so **at least one row in five was a number nobody reported**. That average also mixed dollars, millions of dollars and percentages.

| Version 1 said | The evidence | Version 2 |
|---|---|---|
| No missing values | They had been overwritten with 19,857.16 | Missing stays missing, and is measured |
| Petroleum is the top industry | One "value" was four times the whole economy's income, because it was in another unit | One unit at a time |
| The data covers one year | 139 industries × 12 years | FY2013 to FY2024 |
| ANOVA proves the differences | The same industries repeat every year | Friedman test with an effect size |

The [full audit](docs/AUDIT.md) covers six faults. Each piece of evidence is [locked in by a test](tests/test_forensics.py).

## What the economy looks like

![Income and expenditure of three industries, indexed to 2014. Computer system design reached 2.85 times its 2014 income](assets/sector_growth.png)

![Income left after expenditure in six industries. Non-residential property 33.4%, food manufacturing 4.1%](assets/sector_margin.png)

Food manufacturing earns almost twice as much as non-residential property and keeps about a quarter as much of it.

## How it works

![Pipeline: fetch, contract, gate, analyse, publish](assets/pipeline.svg)

- **The books must balance.** For each industry and year, surplus has to equal income minus expenditure plus stock change.
- **The answers are known in advance.** FY2024 totals are checked against the figures Stats NZ announced: NZ$980bn income and NZ$2.9tn assets.
- **The numbers are not typed.** The results section below is generated from the data, with the file's SHA-256 recorded.

## Results from the full dataset

<!-- results:start -->
This section is written by the pipeline. To fill it, run `aes fetch` and then `aes report --readme README.md`, or start the **Publish results** workflow from the Actions tab.
<!-- results:end -->

## Run it

```bash
git clone https://github.com/Junaid-Ahmed-Rupok/_Annual_EnterPriese_survey_by_Junaid_Rupok.git
cd _Annual_EnterPriese_survey_by_Junaid_Rupok
pip install -e ".[dev]"

aes fetch                       # download the official CSV (8.4 MB)
aes check                       # run the quality gates
aes report --readme README.md   # figures, tables and the section above
aes audit                       # rebuild the figures that need no download
pytest                          # tests use synthetic data, no network needed
```

<details>
<summary><b>Project layout</b></summary>

```text
src/nz_enterprise/
  schema.py      data contract and published reference values
  ingest.py      download, parse, enforce the contract
  quality.py     accounting, partition and reconciliation gates
  analysis.py    margins, growth, concentration, Friedman test
  forensics.py   audit of version 1 from its saved outputs
  plots.py       figures (theme.py holds the visual system)
  report.py      metrics, tables, README embedding
  cli.py         the aes command
tests/           unit, end-to-end and audit tests
docs/            methodology and audit
archive/         version 1, kept as it was
```

</details>

## Limits

FY2024 is provisional. Values are in current prices, so growth includes inflation. These are published industry totals, not firm-level records, and nothing here is causal. The [methodology](docs/METHODOLOGY.md) explains each choice.

## Author

**Sarder Junaid Ahmed**, computer science graduate and researcher in causal and trustworthy machine learning, Dhaka.
[Portfolio](https://junaid-ahmed-rupok.github.io/My-World/) · [LinkedIn](https://www.linkedin.com/in/sarder-junaid-ahmed-059b68240/) · [GitHub](https://github.com/Junaid-Ahmed-Rupok)

Code is under the [MIT License](LICENSE). Data © Stats NZ, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), partly accessed through [Figure.NZ](https://figure.nz).
