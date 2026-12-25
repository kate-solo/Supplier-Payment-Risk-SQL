-- Which reports can be used? The rules follow the published method of the official statistics, one column per rule.
with checked as (
    select
        *,
        average_days is null or pct_late is null as is_incomplete,
        period_end < period_start + interval 5 month - interval 1 day or period_end > period_start + interval 7 month as has_wrong_length,
        filed_on < period_end - interval 1 month as is_filed_too_early,
        coalesce(value_paid = 0 or value_late > value_paid, false) as has_impossible_values
    from {{ ref('stg_reports') }}
),

usable as (
    select * from checked where not (is_incomplete or has_wrong_length or is_filed_too_early or has_impossible_values)
),

replaced as (
    -- a later report of the same company that overlaps by more than a month replaces the earlier one
    select distinct a.report_id
    from usable as a
    inner join usable as b
        on a.company_number = b.company_number
        and (b.filed_on, b.report_id) > (a.filed_on, a.report_id)
        and least(a.period_end, b.period_end) > greatest(a.period_start, b.period_start) + interval 1 month
)

select
    c.*,
    r.report_id is not null as is_replaced,
    case
        when is_incomplete then 'figures missing'
        when has_wrong_length then 'period not about six months'
        when is_filed_too_early then 'filed before the period was over'
        when has_impossible_values then 'impossible values'
        when r.report_id is not null then 'replaced by a later report'
        else 'used'
    end as status
from checked as c
left join replaced as r using (report_id)
