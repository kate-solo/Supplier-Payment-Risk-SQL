"""Read the full export of UK payment practice reports as a stream and keep only dates and figures (no names, no free text).

The export is one CSV of over 100 MB. It is never written to disk.
"""
import csv
import io
import pathlib
import urllib.request

import duckdb

URL = "https://check-payment-practices.service.gov.uk/export/csv/"
OUT = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"
KEEP = {"Report Id": "report_id", "Company number": "company_number", "Policy Regime": "policy_regime", "Start date": "period_start", "End date": "period_end", "Filing date": "filed_on",
        "Payments made in reporting period": "payments_made", "Average time to pay": "average_days", "Total value invoices paid within 30 days": "value_0_30",
        "Total value invoices paid between 31 and 60 days": "value_31_60", "Total value invoices paid later than 60 days": "value_over_60",
        "% Invoices paid within 30 days": "pct_0_30", "% Invoices paid between 31 and 60 days": "pct_31_60", "% Invoices paid later than 60 days": "pct_over_60",
        "Total value invoices paid later than agreed terms": "value_late", "% Invoices not paid within agreed terms": "pct_late",
        "% Invoices not paid due to dispute": "pct_disputed", "Shortest (or only) standard payment period": "standard_days", "Maximum contractual payment period": "maximum_days"}

csv.field_size_limit(10_000_000)
OUT.mkdir(parents=True, exist_ok=True)
tmp = OUT / "reports.csv.part"  # figures only, a few MB, deleted at the end
with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "python"}), timeout=300) as response, open(tmp, "w", newline="") as f:
    reader = csv.DictReader(io.TextIOWrapper(response, encoding="utf-8-sig", newline=""))
    missing = set(KEEP) - set(reader.fieldnames)
    if missing:
        raise SystemExit(f"The export has changed, columns not found: {missing}")
    writer = csv.writer(f)
    writer.writerow(KEEP.values())
    for row in reader:
        writer.writerow([row[c] for c in KEEP])
con = duckdb.connect()
con.execute(f"copy (select * from read_csv('{tmp}', header = true, all_varchar = true)) to '{OUT}/reports.parquet' (compression zstd)")
tmp.unlink()
print(con.execute(f"select count(*) as reports, count(distinct company_number) as companies, max(filed_on) as latest from '{OUT}/reports.parquet'").fetchone())
