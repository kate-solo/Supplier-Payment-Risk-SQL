-- When a company got 10 or more days faster and then slowed down again, was that a new decline or a return to its old payment time?
select
    n.sample,
    count(*) as reports,
    median(f.previous_days) as days_before,
    median(f.average_days) as days_fast,
    median(f.next_days) as days_next,
    count(*) filter (where f.next_days <= f.previous_days + 5) / count(*) as share_not_slower_than_before
from {{ ref('int_next_report') }} as n
inner join {{ ref('fct_payment_reports') }} as f using (report_id)
where n.change_days <= -10 and n.slows_down
group by n.sample
