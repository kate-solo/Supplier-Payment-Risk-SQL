-- One row per usable report, next to the company's previous and next report. This is the table every analysis starts from.
select
    r.report_id,
    c.company_key,
    c.sector,
    c.section,
    r.period_start,
    r.period_end,
    r.filed_on,
    r.reporting_year,
    r.average_days,
    r.pct_late,
    r.pct_0_30,
    r.pct_31_60,
    r.pct_over_60,
    row_number() over company as report_number,
    max(r.average_days) over last_four - min(r.average_days) over last_four as swing_days,     -- slowest minus fastest of the last four reports
    case
        when r.average_days = min(r.average_days) over last_four then 'fastest'
        when r.average_days = max(r.average_days) over last_four then 'slowest'
        else 'in between'
    end as place_in_last_four,
    lag(r.average_days) over company as previous_days,
    lag(r.pct_late) over company as previous_pct_late,
    lag(r.pct_over_60) over company as previous_pct_over_60,
    date_diff('day', lag(r.period_end) over company, r.period_end) between 120 and 245 as follows_previous,
    lead(r.average_days) over company as next_days,
    lead(r.average_days, 2) over company as next_but_one_days,
    date_diff('day', r.period_end, lead(r.period_end) over company) between 120 and 245 as has_next
from {{ ref('int_report_checks') }} as r
inner join {{ ref('dim_company') }} as c using (company_number)
where r.status = 'used'
window
    company as (partition by r.company_number order by r.period_end, r.report_id),
    last_four as (partition by r.company_number order by r.period_end, r.report_id rows between 3 preceding and current row)
