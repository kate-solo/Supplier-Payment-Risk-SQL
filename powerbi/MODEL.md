# Semantic model

Import mode. Load each file in `data/` as a table with the same name (`Parquet.Document(File.Contents(DataFolder & "Year.parquet"))`,
with `DataFolder` as a text parameter). Company names and numbers are left out; `Company Key` is a neutral code.

## Tables

| Table | Grain | Rows from |
|---|---|---|
| Year | one row per calendar year, 2018-2026; `Year Start` is a date; 2026 is not complete | dimension |
| Sector | one row per industry section | dimension |
| Swing Band | how much the average payment time moved in a company's last four reports; sort by `Sort Order` | dimension |
| Last Change | how the payment time changed against the report before; sort by `Sort Order`; "Not known" when there is no next report or a short history | dimension |
| Payment Reports | one row per usable six-month report | fact |

## Relationships (single direction, dimension filters fact, one to many)

| One side | Many side |
|---|---|
| Year[Year] | Payment Reports[Year] |
| Sector[Sector] | Payment Reports[Sector] |
| Swing Band[Swing Band] | Payment Reports[Swing Band] |
| Last Change[Last Change] | Payment Reports[Last Change] |

Hide `Company Key` and the raw figures on the fact table. Year is a label: do not summarise it. `Slows Down Next` is blank when there is no
following report or fewer than four reports; blanks are not "no". Reporting started in 2017, so 2018 has only
a handful of companies with four reports: read `Slowdown Risk` from 2019 on.

## Measures

| Measure | Business meaning | DAX draft | Format |
|---|---|---|---|
| Reports | Usable six-month reports | `COUNTROWS ( 'Payment Reports' )` | `#,0` |
| Companies | Companies that reported | `DISTINCTCOUNT ( 'Payment Reports'[Company Key] )` | `#,0` |
| Median Days | Days a typical report needs to pay a supplier | `MEDIAN ( 'Payment Reports'[Average Days] )` | `0.0` |
| Slowest Tenth Days | One report in ten is at least this slow | `PERCENTILE.INC ( 'Payment Reports'[Average Days], 0.9 )` | `0.0` |
| Median % Late | Share of invoices paid after the agreed date, typical report | `MEDIAN ( 'Payment Reports'[Pct Late] )` | `0.0` |
| Share Over 60 Days | Reports with an average above 60 days | `DIVIDE ( CALCULATE ( [Reports], KEEPFILTERS ( 'Payment Reports'[Average Days] > 60 ) ), [Reports] )` | `0.0%` |
| Slowdown Risk | Share that pays 10 or more days later in the next report | `DIVIDE ( CALCULATE ( [Reports], KEEPFILTERS ( 'Payment Reports'[Slows Down Next] = TRUE () ) ), CALCULATE ( [Reports], KEEPFILTERS ( NOT ISBLANK ( 'Payment Reports'[Slows Down Next] ) ) ) )` | `0.0%` |
| Extra Days | Median days beyond 30-day terms | `MAX ( [Median Days] - 30, 0 )` | `0.0` |
| Financing Cost per £1m | Cost of waiting those extra days, at an assumed 8% a year | `1000000 * 0.08 * [Extra Days] / 365` | `£#,0` |

Every measure matches [`expected.json`](expected.json): 81 of 81 comparisons, run in Power BI ([check_results.csv](check_results.csv)). The report is in [`report/`](report/), and [REPORT_NOTES.md](REPORT_NOTES.md) lists what changed.
