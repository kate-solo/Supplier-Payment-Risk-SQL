-- The swing and the place in the last four reports are calculated a second way, only from reports that had already ended;
-- any use of a later report shows up here.
with again as (
    select a.report_id, a.swing_days, a.place_in_last_four, a.average_days as latest, b.average_days,
        row_number() over (partition by a.report_id order by b.period_end desc, b.report_id desc) as age
    from {{ ref('fct_payment_reports') }} as a
    inner join {{ ref('fct_payment_reports') }} as b on a.company_key = b.company_key and b.period_end <= a.period_end
)

select report_id
from again
where age <= 4
group by report_id
having any_value(swing_days) <> max(average_days) - min(average_days)
    or (any_value(place_in_last_four) = 'fastest') <> (any_value(latest) = min(average_days))
