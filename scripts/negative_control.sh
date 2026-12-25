#!/bin/bash
# Resubmitted reports must not change the result. Damaged data must make a test FAIL.
set -uo pipefail
cd "$(dirname "$0")/.."
export SPR_DB=data/negative_control.duckdb
bad=0
run_case() { # name, SQL that changes the raw data, test, expected result
    rm -f "$SPR_DB"* target/run_results.json; python ingest/load.py >/dev/null
    python -c "import duckdb,sys; duckdb.connect('$SPR_DB').execute(sys.argv[1])" "$2"
    dbt build --profiles-dir . ${SPR_SAMPLE:+--vars '{sample: true}'} >/dev/null 2>&1
    got=$(python -c "
import json
r=[x['status'] for x in json.load(open('target/run_results.json'))['results'] if '.$3' in x['unique_id']]
print(r[0] if r else 'not run')")
    if [ "$got" = "$4" ]; then echo "ok   $1: $3 = $got"; else echo "BAD  $1: $3 = $got, expected $4"; bad=1; fi
}
copy="insert into raw.reports select * replace ((report_id::int + 10000000)::varchar as report_id) from raw.reports where hash(report_id) % 10 = 0"
run_case "10% of reports submitted twice" "$copy" no_overlapping_reports pass
run_case "same report number twice" "insert into raw.reports select * from raw.reports limit 100" unique_stg_reports_report_id fail
if [ -z "${SPR_SAMPLE:-}" ]; then
    run_case "10% of reports submitted twice" "$copy" matches_official_statistics pass
    run_case "one report in five shows 10 days too many" "update raw.reports set average_days = (average_days::double + 10)::varchar where hash(report_id) % 5 = 0" matches_official_statistics fail
    run_case "manufacturing 2019 lost" "delete from raw.reports where period_start between '2018-10-01' and '2019-09-30' and company_number in
        (select company_number from raw.sectors where left(sic_code, 1) in ('1', '2'))" matches_official_statistics fail
fi
rm -f "$SPR_DB"*
exit $bad
