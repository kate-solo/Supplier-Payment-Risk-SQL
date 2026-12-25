-- What does a slow payer cost a supplier? For a £1 million receivable, against 30-day terms and an assumed 8% cost of borrowing.
with payers as (
    select 'typical (median)' as payer, median(average_days) as days from {{ ref('fct_payment_reports') }} where reporting_year = 2025
    union all
    select 'slowest quarter starts at', quantile_cont(average_days, 0.75) from {{ ref('fct_payment_reports') }} where reporting_year = 2025
    union all
    select 'slowest tenth starts at', quantile_cont(average_days, 0.90) from {{ ref('fct_payment_reports') }} where reporting_year = 2025
)

select
    payer,
    days,
    greatest(days - 30, 0) as extra_days,
    round(1000000 * 0.08 * greatest(days - 30, 0) / 365) as financing_cost_gbp
from payers
