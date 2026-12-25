-- What does the last change in payment time say about the next one? Newer reports only (2022 onwards).
select
    case
        when change_days <= -10 then '10 or more days faster'
        when change_days <= -5 then '5 to 9 days faster'
        when change_days < 5 then 'less than 5 days'
        when change_days < 10 then '5 to 9 days slower'
        else '10 or more days slower'
    end as last_change,
    min(change_days) as sort_order,
    count(*) as reports,
    count(*) filter (where slows_down) / count(*) as share_slowing_down,
    count(*) filter (where speeds_up) / count(*) as share_speeding_up
from {{ ref('int_next_report') }}
where sample = '2022-2026'
group by last_change
