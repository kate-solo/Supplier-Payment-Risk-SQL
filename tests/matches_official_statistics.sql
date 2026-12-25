-- The published medians per year must come out within one day / one point, and the number of valid reports within 1%.
{{ config(enabled=not var('sample', false)) }}
select * from {{ ref('check_official_statistics') }}
where section = 'ALL'
    and (abs(our_days - median_days) > 1 or abs(our_pct_late - median_pct_late) > 1 or abs(our_reports / valid_reports - 1) > 0.01)
union all
-- sectors with at least 100 reports: within one day as well (sector codes change over time, so report counts may differ)
select * from {{ ref('check_official_statistics') }}
where section not in ('ALL', 'Unknown') and valid_reports >= 100 and coalesce(abs(our_days - median_days), 99) > 1
