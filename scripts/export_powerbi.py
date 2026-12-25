"""Write the Power BI hand-over package: star schema as Parquet and the expected value of every measure from SQL."""
import json
import pathlib

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "powerbi" / "data"
OUT.mkdir(parents=True, exist_ok=True)
con = duckdb.connect(str(ROOT / "data" / "spr.duckdb"), read_only=True)
BAND = """case when f.report_number < 4 then 'Fewer than four reports' when f.swing_days <= 4 then '0 to 4 days' when f.swing_days < 8 then '5 to 7 days'
          when f.swing_days < 15 then '8 to 14 days' when f.swing_days < 25 then '15 to 24 days' else '25 days or more' end"""
CHANGE = """case when n.report_id is null then 'Not known' when n.change_days <= -10 then '10 or more days faster' when n.change_days <= -5 then '5 to 9 days faster'
            when n.change_days < 5 then 'Less than 5 days' when n.change_days < 10 then '5 to 9 days slower' else '10 or more days slower' end"""
con.execute(f"""create temp table fact as
    select
        f.reporting_year as "Year", f.sector as "Sector", {BAND} as "Swing Band", {CHANGE} as "Last Change", f.company_key as "Company Key", f.period_end as "Period End",
        f.average_days as "Average Days", f.pct_late as "Pct Late", n.slows_down as "Slows Down Next"
    from fct_payment_reports as f left join int_next_report as n using (report_id)
    where f.reporting_year between 2018 and 2026""")
TABLES = {
    "Year": 'select distinct "Year", make_date("Year"::int, 1, 1) as "Year Start", "Year" < 2026 as "Is Complete" from fact order by 1',
    "Sector": 'select distinct "Sector" from fact order by 1',
    "Swing Band": """select * from (values ('0 to 4 days', 1), ('5 to 7 days', 2), ('8 to 14 days', 3), ('15 to 24 days', 4), ('25 days or more', 5),
                     ('Fewer than four reports', 6)) as t("Swing Band", "Sort Order")""",
    "Last Change": """select * from (values ('10 or more days faster', 1), ('5 to 9 days faster', 2), ('Less than 5 days', 3), ('5 to 9 days slower', 4),
                      ('10 or more days slower', 5), ('Not known', 6)) as t("Last Change", "Sort Order")""",
    "Payment Reports": "from fact order by all",
}
for name, sql in TABLES.items():
    con.execute(f"copy ({sql}) to '{OUT / name}.parquet' (format parquet, compression zstd)")

CONTEXTS = {"No filter (all years)": "true", "Year = 2018": '"Year" = 2018', "Year = 2025": '"Year" = 2025',
            "Year = 2025, Sector = Manufacturing": """"Year" = 2025 and "Sector" = 'Manufacturing'""",
            "Sector = Construction": """"Sector" = 'Construction'""",
            "Last Change = 10 or more days faster": """"Last Change" = '10 or more days faster'""",
            "Year = 2024, Last Change = Less than 5 days": """"Year" = 2024 and "Last Change" = 'Less than 5 days'""",
            "Swing Band = 25 days or more": """"Swing Band" = '25 days or more'""",
            "Year = 2024, Swing Band = 0 to 4 days": """"Year" = 2024 and "Swing Band" = '0 to 4 days'"""}
expected = {}
for label, where in CONTEXTS.items():
    cur = con.execute(f"""
        select
            count(*) as "Reports",
            count(distinct "Company Key") as "Companies",
            median("Average Days") as "Median Days",
            quantile_cont("Average Days", 0.9) as "Slowest Tenth Days",
            median("Pct Late") as "Median % Late",
            count(*) filter (where "Average Days" > 60) / count(*) as "Share Over 60 Days",
            count(*) filter (where "Slows Down Next") / nullif(count("Slows Down Next"), 0) as "Slowdown Risk",
            greatest(median("Average Days") - 30, 0) as "Extra Days",
            1000000 * 0.08 * greatest(median("Average Days") - 30, 0) / 365 as "Financing Cost per £1m"
        from fact where {where}""")
    expected[label] = dict(zip([d[0] for d in cur.description], cur.fetchone()))
(ROOT / "powerbi" / "expected.json").write_text(json.dumps({"tolerance": "days and £: 0.01; ratios: 0.000001; counts: exact", "contexts": expected}, indent=2, ensure_ascii=False) + "\n")
print(json.dumps(expected, indent=1, ensure_ascii=False))
