-- Is the improvement real, or did slow companies simply leave the data? Compares the same companies in 2018 and 2025.
with yearly as (
    select company_key, reporting_year, avg(average_days) as days
    from {{ ref('fct_payment_reports') }}
    where reporting_year in (2018, 2025)
    group by company_key, reporting_year
),

pairs as (
    select a.days as days_2018, b.days as days_2025
    from yearly as a
    inner join yearly as b using (company_key)
    where a.reporting_year = 2018 and b.reporting_year = 2025
)

select
    count(*) as companies,
    median(days_2018) as median_days_2018,
    median(days_2025) as median_days_2025,
    median(days_2025 - days_2018) as median_change,
    count(*) filter (where days_2025 < days_2018) / count(*) as share_faster,
    count(*) filter (where days_2025 > days_2018) / count(*) as share_slower
from pairs
