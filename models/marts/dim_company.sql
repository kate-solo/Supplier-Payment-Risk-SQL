-- One row per reporting company: its sector, without its name.
select
    r.company_number,
    dense_rank() over (order by md5(r.company_number)) as company_key,
    coalesce(s.section, 'Unknown') as section,
    coalesce(s.sector, 'Unknown') as sector
from (select distinct company_number from {{ ref('stg_reports') }}) as r
left join {{ source('raw', 'sectors') }} as c using (company_number)
left join {{ ref('sic_section') }} as s
    on try_cast(left(lpad(c.sic_code, 5, '0'), 2) as integer) between s.first_division and s.last_division
