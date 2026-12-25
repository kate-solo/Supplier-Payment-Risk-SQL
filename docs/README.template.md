# Supplier payment risk in the UK

**Business question:** When a large company starts to pay its suppliers later, can the supplier see it coming?

## Answer: {{change_days|+.0f}} days

The median time large UK companies take to pay fell from {{days_2018|.0f}} days in 2018 to {{days_2025|.0f}} in 2025, so the typical payer improved. A sudden slowdown (10 days or more)
is hard to predict, with one useful sign: **unsteady payers slow down {{unsteady_vs_steady|.0f}} times as often as steady ones** ({{risk_unsteady|.1%}} against {{risk_steady|.1%}} per report).
The sign shows uncertainty, not decline: even more of the unsteady payers ({{unsteady_speeding_up|.1%}}) pay 10 or more days *faster* next time.

![Risk of a slowdown by swing in payment time](docs/risk_by_swing.svg)

## What I would recommend to a supplier

1. **Look at the last four reports, not the last one.** If the average payment time moved by 15 days or more, plan with the slowest of the four
   figures and keep a cash buffer. This flags {{unsteady_flags|.0%}} of reports and catches {{unsteady_catches|.0%}} of the slowdowns.
2. **Do not panic over one bad figure.** A jump in late invoices looks alarming ({{risk_late_up|.1%}} slow down next), but a drop in late invoices carries almost the
   same risk ({{risk_late_down|.1%}}). Movement is the signal, not direction.
3. **Plan cash by sector.** Manufacturing customers still take {{manufacturing_2025|.0f}} days, the same as in 2018. Construction went from {{construction_2018|.0f}} to {{construction_2025|.0f}}.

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
- **Both periods agree:** in 2018-2021 the same sign gave {{old_risk_unsteady|.1%}} against {{old_risk_steady|.1%}}.
- **Broken on purpose:** 10% of reports submitted twice do not change the result. Wrong payment times or a missing sector make a test fail, as they should.

## Limits

- {{unsteady_false_alarms|.0%}} of flagged reports are followed by no slowdown. The sign helps to rank customers; it does not predict a single one.
- I chose the 15-day limit after looking at all years, so the comparison of the two periods is a consistency check, not a strict test on unseen data.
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

Power BI report: in progress. The data package and measure definitions are in [`powerbi/`](powerbi/).

## Data and licence

UK Department for Business and Trade, [payment practice reports](https://check-payment-practices.service.gov.uk/export/), {{reports_submitted|,d}} reports from {{companies|,d}} companies, latest filed {{latest_filing|s}}, and
[official statistics 2025](https://www.gov.uk/government/statistics/large-businesses-payment-practices-and-performance-statistics-2025) for the check. Contains public sector information licensed under the
[Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Industry codes: Companies House free company data, which sets no conditions on reuse. Raw data is not stored here. Code: MIT.

This is an independent portfolio project. It uses public data only and does not represent the data, systems or views of any employer or of the UK government.
