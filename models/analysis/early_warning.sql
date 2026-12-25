-- Which warning sign really comes before a slowdown? Each sign is compared with the average risk, in two separate periods.
with signs as (
    select sample, 'all companies' as sign, slows_down, speeds_up, slows_down_for_two_reports from {{ ref('int_next_report') }}
    union all
    select sample, 'more invoices late (10 points up)', slows_down, speeds_up, slows_down_for_two_reports from {{ ref('int_next_report') }} where change_pct_late >= 10
    union all
    select sample, 'fewer invoices late (10 points down)', slows_down, speeds_up, slows_down_for_two_reports from {{ ref('int_next_report') }} where change_pct_late <= -10
    union all
    select sample, 'already 5 to 9 days slower', slows_down, speeds_up, slows_down_for_two_reports from {{ ref('int_next_report') }} where change_days >= 5 and change_days < 10
    union all
    select sample, 'unsteady: swings of 15 days or more', slows_down, speeds_up, slows_down_for_two_reports from {{ ref('int_next_report') }} where swing_days >= 15
    union all
    select sample, 'just got 10 or more days faster', slows_down, speeds_up, slows_down_for_two_reports from {{ ref('int_next_report') }} where change_days <= -10
    union all
    select sample, 'unsteady, now at its fastest', slows_down, speeds_up, slows_down_for_two_reports from {{ ref('int_next_report') }} where swing_days >= 15 and place_in_last_four = 'fastest'
    union all
    select sample, 'unsteady, now in between', slows_down, speeds_up, slows_down_for_two_reports from {{ ref('int_next_report') }} where swing_days >= 15 and place_in_last_four = 'in between'
    union all
    select sample, 'unsteady, now at its slowest', slows_down, speeds_up, slows_down_for_two_reports from {{ ref('int_next_report') }} where swing_days >= 15 and place_in_last_four = 'slowest'
    union all
    select sample, 'steady: swings of 4 days or less', slows_down, speeds_up, slows_down_for_two_reports from {{ ref('int_next_report') }} where swing_days <= 4
),

rates as (
    select
        sample, sign,
        count(*) as reports,
        count(*) filter (where slows_down) as slowdowns,
        slowdowns / reports as share_slowing_down,
        count(*) filter (where speeds_up) / reports as share_speeding_up,
        count(*) filter (where slows_down_for_two_reports) / reports as share_slowing_for_two_reports
    from signs
    group by sample, sign
)

select
    r.*,
    r.share_slowing_down / a.share_slowing_down as times_average_risk,
    r.slowdowns / a.slowdowns as share_of_all_slowdowns,
    r.reports / a.reports as share_of_reports
from rates as r
inner join rates as a on r.sample = a.sample and a.sign = 'all companies'
