# Audit of version 1

Version 1 was a single notebook. I kept it, unedited, in [`archive/v1-original-eda`](../archive/v1-original-eda). The evidence comes from its saved outputs and from replaying its logic on the raw file (`nz_enterprise.forensics`). `tests/test_forensics.py` checks the numbers on every commit.

| # | What v1 did | Evidence | What v2 does |
|---|---|---|---|
| 1 | Could not read numbers with commas, and filled every unread cell with one global mean | The mean, 19,857.16, is also the upper quartile. The replay reproduces it exactly: 12,750 published figures from FY2013 to FY2019 and 2,406 confidential cells were overwritten, 27.2% of all rows | Parses every published figure, stops on anything unknown, and leaves confidential cells missing |
| 2 | Averaged dollars, NZ$ millions and percentages together | Petroleum's peak "value" is over four times the income of the whole economy | Never mixes units |
| 3 | Used every hierarchy level at once | Industry codes `CC15` and `CC151` have identical statistics | Uses one level at a time |
| 4 | Described the data as one year | Each main variable has 1,668 rows, which is 139 industries × 12 years | Analyses FY2013 to FY2024 |
| 5 | Ran one-way ANOVA on repeated measures | The same industries recur every year | Uses Friedman's test and an effect size |
| 6 | Dropped columns "at least 50% null" | The code compared a count with 0.5, so one missing value was enough to drop a column | Names every column in a contract |

## What this overturns

- **"Petroleum and coal is the top industry by mean value."** The ranking came from averaging dollars per employee with NZ$ millions.
- **"All groups differ significantly, p < 0.001."** The tests compared different units, repeated observations and filled-in values.
- **"There are no missing values."** They had been overwritten first.
