# Supplier payment risk in the UK

**Business question:** When a large company starts to pay its suppliers later, can the supplier see it coming?

## Answer: {{risk_speedup|.0%}}, about 1 in 5

of companies that suddenly pay **10 or more days faster** slow down by 10 or more days in their very next report. The average risk is {{risk_all|.1%}}. So the clearest warning I found is good news, not bad news:
it is mostly a return to old habits, not a new decline. In the typical case the payment time went from {{back_before|.0f}} days to {{back_fast|.0f}} and back to {{back_next|.0f}}.
Overall, large UK companies did get faster: the median went from {{days_2018|.0f}} days in 2018 to {{days_2025|.0f}} in 2025.

![Risk of a slowdown by change in the last report](docs/risk_by_last_change.svg)

## What I would recommend to a supplier

1. **Do not relax payment terms because of one fast report.** Wait until the improvement has lasted.
2. **Plan cash with the slowest of the last four reports,** not the latest. Among customers with an unsteady record, {{risk_unsteady_fastest|.0%}} slow down when they are at their fastest, and only
   {{risk_unsteady_slowest|.0%}} when they are at their slowest.
3. **Do not panic over more late invoices.** After a jump in late invoices {{risk_late_up|.1%}} slow down, but after a drop it is almost the same ({{risk_late_down|.1%}}).
4. **Plan by sector.** Manufacturing customers still take {{manufacturing_2025|.0f}} days, the same as in 2018. Construction went from {{construction_2018|.0f}} to {{construction_2025|.0f}}.

What waiting costs: for £1 million owed on 30-day terms, a payer at the edge of the slowest quarter keeps the money {{quarter_extra_days|.0f}} extra days, about £{{quarter_cost|,.0f}} at an
assumed 8% borrowing cost. At the edge of the slowest tenth it is {{tenth_extra_days|.0f}} days and £{{tenth_cost|,.0f}}.

## Data model

```mermaid
erDiagram
    dim_company ||--o{ fct_payment_reports : company_key
    fct_payment_reports {
        int reporting_year
        double average_days
        double pct_late
        double previous_days
        double swing_days
        double next_days
    }
```

`staging` types the reports and marks the ones that cannot be used, `marts` holds one row per usable report next to its neighbours in time, `analysis` answers the
questions. DuckDB + dbt; all calculations are SQL.

## Queries worth reading

- [`int_report_checks.sql`](models/staging/int_report_checks.sql): the official cleaning rules in SQL. A corrected report is filed as a new one, so {{reports_replaced|d}} older versions had to go.
- [`fct_payment_reports.sql`](models/marts/fct_payment_reports.sql): `lag`, `lead` and a four-report window per company.
- [`early_warning.sql`](models/analysis/early_warning.sql): every warning sign next to the average risk, in two separate periods.

## How it was checked

- **Against official statistics:** the government publishes its own medians from the same data. Mine are equal in {{official_years_equal|d}} of {{official_years|d}} years for payment time and in {{official_late_equal|d}} of {{official_years|d}} for late
  invoices, and the number of valid reports is within {{official_count_gap|.1%}}. By sector, {{official_sector_within_1|.0%}} of {{official_sector_cells|d}} medians are within one day. The one different year is 2025 (31 against 32 days): the median falls right between the two.
- **Both periods agree:** in 2018-2021 the same sign gave {{old_risk_speedup|.1%}}, against an average of {{old_risk_all|.1%}}. The numbers above are for 2022-2026 ({{speedup_reports|,d}} sudden improvements).
- **Broken on purpose:** 10% of reports submitted twice do not change the result. Wrong payment times or a missing sector make a test fail, as they should.

## Limits

- {{speedup_false_alarms|.0%}} of sudden improvements are not followed by a sudden slowdown, and the sign comes before only {{speedup_catches|.0%}} of all slowdowns. It tells a supplier where to be careful; it does not predict.
- {{back_share|.0%}} of these slowdowns end at or below the old payment time (within 5 days). The rest are slower than before.
- I chose this sign after looking at the results of all years. That it holds in both periods is a consistency check, not a strict test on unseen data.
- Among {{same_companies|,d}} companies present in both 2018 and 2025 the typical change is only {{same_median_change|+.0f}} day: {{same_faster|.0%}} pay faster, {{same_slower|.0%}} slower. Part of the overall gain comes from companies entering and leaving the data.
- Companies report their own figures and nobody audits them. An average also hides which suppliers wait longest.
- "Today" means 2025, the last full year. The {{reports_2026_so_far|,d}} reports for 2026 so far also give {{days_2026_so_far|.0f}} days.
- The sector comes from the current company register; companies that no longer exist are "Unknown".
- This describes the whole market. No company is named or ranked.

## Run it

```bash
pip install -r requirements.txt && python ingest/stream_reports.py && python ingest/stream_sectors.py   # about 10 minutes, keeps 2 MB
python ingest/load.py && dbt build --profiles-dir .
python scripts/export_results.py && python scripts/export_powerbi.py
```

## Power BI report

[![First page of the Power BI report for different sectors; over all sectors a typical report needs 32 days to pay a supplier in 2025, down from 35 in 2018](docs/powerbi-demo.gif)](docs/powerbi-1.png)

Open `powerbi/report/SupplierPayments.pbix` in Power BI Desktop: the data is inside. To use the project version, open `powerbi/report/SupplierPayments.pbip`, set the `DataFolder` parameter to your local `powerbi/data/` folder and refresh.

More pages: [sectors](docs/powerbi-2.png), [warning signs](docs/powerbi-3.png). Model, measures and checks: [`powerbi/`](powerbi/MODEL.md), [notes](powerbi/REPORT_NOTES.md).

## Data and licence

UK Department for Business and Trade, [payment practice reports](https://check-payment-practices.service.gov.uk/export/), {{reports_submitted|,d}} reports from {{companies|,d}} companies, latest filed {{latest_filing|s}}, and
[official statistics 2025](https://www.gov.uk/government/statistics/large-businesses-payment-practices-and-performance-statistics-2025) for the check. Contains public sector information licensed under the
[Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Industry codes: Companies House free company data, which sets no conditions on reuse. Raw data is not stored here. Code: MIT.

This is an independent portfolio project. It uses public data only and does not represent the data, systems or views of any employer or of the UK government.
