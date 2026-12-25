-- The swing is calculated a second way, only from reports that had already ended; any use of a later report shows up here.
with again as (
    select a.report_id, a.swing_days, b.average_days,
        row_number() over (partition by a.report_id order by b.period_end desc, b.report_id desc) as age
    from {{ ref('fct_payment_reports') }} as a
    inner join {{ ref('fct_payment_reports') }} as b on a.company_key = b.company_key and b.period_end <= a.period_end
)

select report_id, any_value(swing_days) as swing_days, max(average_days) - min(average_days) as swing_again
from again
where age <= 4
group by report_id
having any_value(swing_days) <> max(average_days) - min(average_days)
