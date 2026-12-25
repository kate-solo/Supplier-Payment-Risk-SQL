-- What was known when a report was filed, and did the company pay 10 or more days later in the next one? Only the past is used as a signal.
select
    report_id,
    case when reporting_year <= 2021 then '2018-2021' else '2022-2026' end as sample,
    swing_days,
    place_in_last_four,
    pct_late - previous_pct_late as change_pct_late,
    average_days - previous_days as change_days,
    pct_over_60 - previous_pct_over_60 as change_pct_over_60,
    next_days - average_days >= {{ var('slowdown_days') }} as slows_down,
    average_days - next_days >= {{ var('slowdown_days') }} as speeds_up,
    coalesce(least(next_days, next_but_one_days) - average_days >= {{ var('slowdown_days') }}, false) as slows_down_for_two_reports
from {{ ref('fct_payment_reports') }}
where report_number >= 4 and follows_previous and has_next
    and previous_days <= 365 and average_days <= 365 and next_days <= 365   -- a six-month report cannot honestly average more than a year
