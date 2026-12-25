"""Export results, draw the chart and fill the README. Every number in the README comes from results/headline.json."""
import json
import pathlib
import re

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "results"
RES.mkdir(exist_ok=True)
con = duckdb.connect(str(ROOT / "data" / "spr.duckdb"), read_only=True)


def one(sql: str) -> dict:
    cur = con.execute(sql)
    row = cur.fetchone()
    return dict(zip([d[0] for d in cur.description], row))


head = one("""select max(median_days) filter (where reporting_year = 2018) as days_2018, max(median_days) filter (where reporting_year = 2025) as days_2025,
    days_2025 - days_2018 as change_days, max(slowest_tenth_days) filter (where reporting_year = 2018) as slow_2018, max(slowest_tenth_days) filter (where reporting_year = 2025) as slow_2025,
    max(median_pct_late) filter (where reporting_year = 2018) as late_2018, max(median_pct_late) filter (where reporting_year = 2025) as late_2025 from payment_trend""")
head |= one("select median(average_days) as days_2026_so_far, count(*) as reports_2026_so_far from fct_payment_reports where reporting_year = 2026")
head |= one("select companies as same_companies, median_change as same_median_change, share_faster as same_faster, share_slower as same_slower from trend_same_companies")
head |= one("""select max(median_days_2025) filter (where sector = 'Manufacturing') as manufacturing_2025, max(median_days_2018) filter (where sector = 'Manufacturing') as manufacturing_2018,
    max(median_days_2025) filter (where sector = 'Construction') as construction_2025, max(median_days_2018) filter (where sector = 'Construction') as construction_2018 from trend_by_sector""")
head |= one("""select max(share_slowing_down) filter (where sign like 'all%') as risk_all, max(share_slowing_down) filter (where sign like 'unsteady:%') as risk_unsteady,
    max(share_slowing_down) filter (where sign like 'just got%') as risk_speedup, max(times_average_risk) filter (where sign like 'just got%') as speedup_times_average,
    max(share_of_reports) filter (where sign like 'just got%') as speedup_flags, max(share_of_all_slowdowns) filter (where sign like 'just got%') as speedup_catches,
    max(reports) filter (where sign like 'just got%') as speedup_reports, max(share_slowing_down) filter (where sign like '%at its fastest') as risk_unsteady_fastest,
    max(share_slowing_down) filter (where sign like '%at its slowest') as risk_unsteady_slowest,
    max(share_slowing_down) filter (where sign like 'steady%') as risk_steady, max(share_speeding_up) filter (where sign like 'unsteady:%') as unsteady_speeding_up,
    max(share_slowing_down) filter (where sign like 'more%') as risk_late_up,
    max(share_slowing_down) filter (where sign like 'fewer%') as risk_late_down, risk_unsteady / risk_steady as unsteady_vs_steady,
    1 - risk_speedup as speedup_false_alarms, max(reports) filter (where sign like 'all%') as reports_tested from early_warning where sample = '2022-2026'""")
head |= one("""select max(share_slowing_down) filter (where sign like 'just got%') as old_risk_speedup,
    max(share_slowing_down) filter (where sign like 'all%') as old_risk_all from early_warning where sample = '2018-2021'""")
head |= one("select days_before as back_before, days_fast as back_fast, days_next as back_next, share_not_slower_than_before as back_share from after_sudden_improvement where sample = '2022-2026'")
head |= one("""select max(extra_days) filter (where payer like '%quarter%') as quarter_extra_days, max(financing_cost_gbp) filter (where payer like '%quarter%') as quarter_cost,
    max(extra_days) filter (where payer like '%tenth%') as tenth_extra_days, max(financing_cost_gbp) filter (where payer like '%tenth%') as tenth_cost,
    max(extra_days) filter (where payer like 'typical%') as typical_extra_days from cash_tied_up""")
head |= one("""select count(*) filter (where our_days = median_days) as official_years_equal, count(*) as official_years, max(abs(our_reports / valid_reports - 1)) as official_count_gap,
    count(*) filter (where our_pct_late = median_pct_late) as official_late_equal from check_official_statistics where section = 'ALL'""")
head |= one("""select count(*) filter (where abs(our_days - median_days) <= 1) / count(*) as official_sector_within_1, count(*) as official_sector_cells
    from check_official_statistics where section <> 'ALL'""")
head |= one("""select count(*) as reports_submitted, count(*) filter (where status = 'used') as reports_used, count(*) filter (where status = 'replaced by a later report') as reports_replaced,
    count(distinct company_number) as companies, max(filed_on)::varchar as latest_filing from int_report_checks""")
(RES / "headline.json").write_text(json.dumps(head, indent=2) + "\n")

for t, order in {"payment_trend": "reporting_year", "trend_same_companies": "1", "trend_by_sector": "median_days_2025 desc, sector", "early_warning": "sample, share_slowing_down desc",
                 "risk_by_swing": "sort_order", "risk_by_last_change": "sort_order", "after_sudden_improvement": "sample", "cash_tied_up": "days", "check_official_statistics": "section, year"}.items():
    con.execute(f"copy (from {t} order by {order}) to '{RES / t}.csv'")
con.execute(f"copy (select status, count(*) as reports from int_report_checks group by status order by reports desc) to '{RES}/report_status.csv'")

# --- chart: risk of a slowdown by what happened in the last report ----------------------------------------------------
rows = con.execute("select last_change, reports, share_slowing_down from risk_by_last_change order by sort_order").fetchall()
W, LEFT, TOP, ROW, BAR, PLOT = 860, 190, 104, 40, 22, 480
FILL, INK, MUTED, GRID = "#257de0", "#191919", "#666666", "#e6e6e6"
XMAX = 0.25
H = TOP + ROW * len(rows) + 48
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Share of companies paying 10 or more days later in the next report" '
     f'font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#ffffff"/>',
     f'<text x="20" y="32" font-size="18" font-weight="600" fill="{INK}">A sudden improvement is the clearest warning of the next slowdown</text>',
     f'<text x="20" y="54" font-size="13" fill="{MUTED}">Share of companies that pay 10 or more days later in their next report, reports covering 2022-2026</text>',
     f'<text x="{LEFT - 10}" y="{TOP - 14}" font-size="11" fill="{MUTED}" text-anchor="end">Change in the last report</text>']
for i in range(0, 6):
    x = LEFT + PLOT * i * 0.05 / XMAX
    s.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{TOP - 8}" y2="{H - 44}" stroke="{GRID}"/>'
             f'<text x="{x:.1f}" y="{H - 28}" font-size="11" fill="{MUTED}" text-anchor="middle">{i * 5}%</text>')
x = LEFT + PLOT * head["risk_all"] / XMAX
s.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{TOP - 8}" y2="{H - 44}" stroke="{INK}" stroke-dasharray="4 3"/>'
         f'<text x="{x:.1f}" y="{TOP - 14}" font-size="11" fill="{INK}" text-anchor="middle">average {head["risk_all"]:.1%}</text>')
for i, (swing, n, share) in enumerate(rows):
    y, w = TOP + ROW * i, PLOT * share / XMAX
    s.append(f'<text x="{LEFT - 10}" y="{y + 16}" font-size="12.5" fill="{INK}" text-anchor="end">{swing}</text>'
             f'<path d="M{LEFT},{y} h{w - 4:.1f} q4,0 4,4 v{BAR - 8} q0,4 -4,4 h-{w - 4:.1f} z" fill="{FILL}"/>'
             f'<text x="{LEFT + w + 8:.1f}" y="{y + 16}" font-size="12" fill="{INK}" stroke="#ffffff" stroke-width="5" paint-order="stroke">{share:.1%} <tspan fill="{MUTED}">of {n:,} reports</tspan></text>')
s.append(f'<text x="20" y="{H - 8}" font-size="11" fill="{MUTED}">Companies with at least four reports. Source: UK payment practice reports, own calculation.</text></svg>')
(ROOT / "docs" / "risk_by_last_change.svg").write_text("\n".join(s) + "\n")

# --- README ---------------------------------------------------------------------------------------------------------
template = (ROOT / "docs" / "README.template.md").read_text()
(ROOT / "README.md").write_text(re.sub(r"\{\{(\w+)\|([^}]+)\}\}", lambda m: format(head[m.group(1)], m.group(2)), template))
print(json.dumps(head, indent=1))
