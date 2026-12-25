"""Write a small, committed sample (about 150 companies, numbers replaced by codes) so that CI can run every model."""
import pathlib

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "sample"
OUT.mkdir(parents=True, exist_ok=True)
con = duckdb.connect()
con.execute(f"create temp table pick as select distinct company_number from '{ROOT}/data/raw/reports.parquet' where hash(company_number) % 70 = 0")
con.execute("create temp table codes as select company_number, 'C' || lpad(row_number() over (order by md5(company_number))::varchar, 4, '0') as code from pick")
con.execute(f"""copy (select r.* replace (row_number() over (order by report_id::int)::varchar as report_id, c.code as company_number)
    from '{ROOT}/data/raw/reports.parquet' as r join codes as c using (company_number) order by report_id::int) to '{OUT}/reports.parquet' (compression zstd)""")
con.execute(f"""copy (select c.code as company_number, s.sic_code from '{ROOT}/data/raw/sectors.parquet' as s join codes as c using (company_number)
    order by 1) to '{OUT}/sectors.parquet' (compression zstd)""")
print(con.execute(f"select count(distinct company_number), count(*) from '{OUT}/reports.parquet'").fetchone())
