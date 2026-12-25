-- Do we get the government's own published medians and report counts, per year and per sector, from the same raw data?
with ours as (
    select
        coalesce(section, 'ALL') as section,
        reporting_year as year,
        median(average_days) as our_days,
        median(pct_late) as our_pct_late,
        count(*) as our_reports
    from {{ ref('fct_payment_reports') }}
    where filed_on <= date '{{ var("official_extract") }}'
    group by grouping sets ((reporting_year), (reporting_year, section))
)

select
    o.section, o.year,
    o.median_days, u.our_days,
    o.median_pct_late, u.our_pct_late,
    o.valid_reports, u.our_reports
from {{ ref('official_statistics') }} as o
left join ours as u using (section, year)
