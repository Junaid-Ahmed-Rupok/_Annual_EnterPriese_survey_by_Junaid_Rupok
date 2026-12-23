# Methodology

## The shape of the data

Each row is one published figure: a financial variable, for one industry, in one year. There are 55,620 rows, 139 industry codes and 12 financial years (2013 to 2024). Three properties decide what analysis is valid.

| Property | Consequence | Rule in the code |
|---|---|---|
| Three units share one `Value` column | A mean across units has no meaning | `quality.wide` keeps NZ$ millions only |
| Industries are published at Levels 1, 3 and 4 | Adding levels counts the same business more than once | Totals use Level 1 divisions, and a gate checks that they add up |
| Small cells are confidential, marked `C` | Missingness depends on size, so it is not random | Cells stay missing and are flagged, never filled |

## Quality gates

`aes check` prints evidence for each gate.

1. **Coverage.** Rows, industries and years match the release.
2. **Ledger.** Surplus = income − expenditure + stock change, and assets = equity + liabilities. At least 99% of disclosed cells must balance within NZ$3m, which allows for rounding.
3. **Partition.** Level 1 divisions sum to the all-industries total within 0.5%.
4. **Known answers.** FY2024 totals match the figures Stats NZ announced: NZ$980bn income, NZ$857bn expenditure, NZ$121bn surplus and NZ$2.9tn assets.

A contract violation (unknown unit, unparseable value, duplicate key) stops the run. A failed gate does not. It is written to the results table so that readers can see it.

## Statistics

**Why not one-way ANOVA?** The same divisions are measured every year, so observations are not independent. These are also published totals, not a random sample. The Friedman test compares divisions within each year. Kendall's W reports how consistent the ranking is, from 0 to 1. The p-value describes consistency over these 12 years, not a wider population.

**Concentration** is the Herfindahl-Hirschman index of division income shares. It measures how income is spread across sectors, not competition within a market. Years with a suppressed division are skipped.

**Growth** is compound and in current prices, so it includes inflation.

## Limits

- FY2024 is provisional and may be revised.
- Stats NZ advises caution below NZSIOC Level 4, so this project does not go below it.
- Survey methods and accounting standards changed over the period, so small movements between years can be artefacts.
- Nothing here is causal.

## Sources

- Stats NZ, [Annual enterprise survey: 2024 financial year (provisional)](https://www.stats.govt.nz/information-releases/annual-enterprise-survey-2024-financial-year-provisional/), CC BY 4.0.
- Figure.NZ charts of the same survey, CC BY 4.0. Each row of `data/reference/published_industries.csv` links to its chart.
