-- One row per submitted report, typed, with the calendar year in which most of its period falls.
with typed as (
    select
        report_id::integer as report_id,
        company_number,
        period_start::date as period_start,
        period_end::date as period_end,
        filed_on::date as filed_on,
        try_cast(average_days as double) as average_days,
        try_cast(pct_late as double) as pct_late,
        try_cast(pct_0_30 as double) as pct_0_30,
        try_cast(pct_31_60 as double) as pct_31_60,
        try_cast(pct_over_60 as double) as pct_over_60,
        try_cast(value_0_30 as double) + try_cast(value_31_60 as double) + try_cast(value_over_60 as double) as value_paid,
        case when policy_regime <> 'Regime-1' then try_cast(value_late as double) end as value_late      -- older reports hold a filler zero
    from {{ source('raw', 'reports') }}
)

select
    *,
    -- the day in the middle of the period decides the year; an exact tie goes to the first year
    year(period_start + cast(floor(date_diff('day', period_start, period_end) / 2) as integer)) as reporting_year
from typed
