-- After cleaning, one company may not have two reports about the same months.
select a.report_id, b.report_id as other_report
from {{ ref('fct_payment_reports') }} as a
inner join {{ ref('fct_payment_reports') }} as b
    on a.company_key = b.company_key and a.report_id < b.report_id
    and least(a.period_end, b.period_end) > greatest(a.period_start, b.period_start) + interval 1 month
