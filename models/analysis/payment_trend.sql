-- Do large companies pay faster than before, and does that hold for the slow payers too?
select
    reporting_year,
    count(*) as reports,
    median(average_days) as median_days,
    quantile_cont(average_days, 0.75) as slowest_quarter_days,
    quantile_cont(average_days, 0.90) as slowest_tenth_days,
    median(pct_late) as median_pct_late,
    count(*) filter (where average_days > 60) / count(*) as share_over_60_days
from {{ ref('fct_payment_reports') }}
where reporting_year between 2018 and 2025
group by reporting_year
