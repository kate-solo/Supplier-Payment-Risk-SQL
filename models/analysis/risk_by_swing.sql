-- How does the risk of a slowdown grow with the swing in a company's last four reports? Newer reports only (2022 onwards).
select
    case
        when swing_days <= 4 then '0 to 4 days'
        when swing_days < 8 then '5 to 7 days'
        when swing_days < 15 then '8 to 14 days'
        when swing_days < 25 then '15 to 24 days'
        else '25 days or more'
    end as swing,
    min(swing_days) as sort_order,
    count(*) as reports,
    count(*) filter (where slows_down) / count(*) as share_slowing_down
from {{ ref('int_next_report') }}
where sample = '2022-2026'
group by swing
