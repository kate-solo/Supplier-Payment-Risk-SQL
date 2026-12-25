-- In which sectors does a supplier wait longest, and where did it change?
select
    sector,
    count(*) filter (where reporting_year = 2025) as reports_2025,
    median(average_days) filter (where reporting_year = 2018) as median_days_2018,
    median(average_days) filter (where reporting_year = 2025) as median_days_2025,
    median_days_2025 - median_days_2018 as change_days,
    median(pct_late) filter (where reporting_year = 2025) as median_pct_late_2025
from {{ ref('fct_payment_reports') }}
group by sector
having count(*) filter (where reporting_year = 2025) >= 100
