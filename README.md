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

The cause was a comma. The official file writes older figures as `541,042` and newer ones as `979594`. Version 1 could not read the commas, treated those figures as missing, and wrote the global average over them.

![12,750 published figures were overwritten, all from 2013 to 2019](assets/lost_numbers.png)

**That wiped out 12,750 real figures**, plus 2,406 cells that Stats NZ keeps confidential. In total, 27% of the dataset was one repeated number. Replaying version 1's logic on the raw file gives 19,857.16 again, to the cent.

| Version 1 said | The evidence | Version 2 |
|---|---|---|
| No missing values | 15,156 cells had been overwritten with 19,857.16 | Every published figure is read. Confidential cells stay missing |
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
**FY2024, all industries:** NZ$980bn income, 12.3% margin, 4.1% return on assets.

**Not published by Stats NZ:** 4.3% of 55,620 cells. They stay missing.

**Do divisions differ in margin?** Friedman chi-squared = 147.5, p = 7.6e-24, Kendall's W = 0.82 (16 divisions over 12 years).

![National series](results/figures/national.png)

![Margin heatmap](results/figures/margin_heatmap.png)

![Margin against spread](results/figures/risk_return.png)

![Suppression](results/figures/suppression.png)

| Division | Income, NZ$bn | Margin | Median margin | Income growth per year |
|---|--:|--:|--:|--:|
| Wholesale Trade | 157.0 | 3.5% | 4.3% | 6.0% |
| Financial and Insurance Services | 136.3 | 36.2% | 36.4% | 7.0% |
| Manufacturing | 127.4 | 5.4% | 5.8% | 2.5% |
| Retail Trade and Accommodation | 119.7 | 5.5% | 4.7% | 5.1% |
| Construction | 103.9 | 7.9% | 7.7% | 9.9% |
| Professional, Scientific, Technical, Administrative and Support Services | 81.7 | 14.3% | 13.6% | 7.0% |
| Agriculture, Forestry and Fishing | 54.8 | 10.0% | 14.7% | 4.3% |
| Rental, Hiring and Real Estate Services | 45.9 | 28.7% | 34.1% | 6.6% |
| Transport, Postal and Warehousing | 37.4 | 6.3% | 9.1% | 5.2% |
| Health Care and Social Assistance | 29.6 | 11.0% | 12.7% | 7.4% |
| Electricity, Gas, Water and Waste Services | 28.1 | 10.6% | 14.0% | 3.9% |
| Arts, Recreation and Other Services | 26.5 | 13.8% | 11.5% | 5.2% |
| Information Media and Telecommunications | 17.2 | 4.5% | 5.6% | 2.1% |
| Education and Training | 6.0 | 6.8% | 9.7% | 5.2% |
| Mining | 5.8 | 9.8% | 15.7% | -3.0% |
| Public Order, Safety and Regulatory Services | 2.4 | 7.5% | 7.2% | 7.7% |

**Quality gates: 10 of 10 passed**

| Gate | Result | Evidence |
|---|---|---|
| row count | pass | 55,620 of 55,620 |
| industry count | pass | 139 of 139 |
| year coverage | pass | 2013-2024 |
| surplus = income - expenditure + stock change | pass | 100.0% of 1,652 disclosed cells |
| assets = equity + liabilities | pass | 100.0% of 1,658 disclosed cells |
| divisions sum to total | pass | largest gap 0.00% over 12 years |
| published income | pass | computed 979.6bn, published 980bn |
| published expenditure | pass | computed 857.0bn, published 857bn |
| published surplus | pass | computed 120.9bn, published 121bn |
| published assets | pass | computed 2.93tn, published 2.9tn |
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
