"""Load the reports and industry codes into DuckDB as raw tables. SPR_SAMPLE=1 uses the small committed sample (for CI)."""
import os
import pathlib

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / ("sample" if os.environ.get("SPR_SAMPLE") else "raw")
con = duckdb.connect(str(ROOT / os.environ.get("SPR_DB", "data/spr.duckdb")))
con.execute("create schema if not exists raw")
for t in ("reports", "sectors"):
    con.execute(f"create or replace table raw.{t} as select * from '{SRC}/{t}.parquet'")
    print(t, con.execute(f"select count(*) from raw.{t}").fetchone()[0])
