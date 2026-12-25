"""Look up the industry code of each reporting company in the free Companies House snapshot, read as a stream (470 MB zip, nothing stored)."""
import csv
import pathlib
import re
import struct
import urllib.request
import zlib

import duckdb

PAGE = "http://download.companieshouse.gov.uk/en_output.html"
OUT = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"
con = duckdb.connect()
wanted = {r[0] for r in con.execute(f"select distinct company_number from '{OUT}/reports.parquet'").fetchall()}


def lines(url):
    """Unpack the single file inside a zip while it downloads."""
    with urllib.request.urlopen(url, timeout=300) as r:
        header = r.read(30)
        name_length, extra_length = struct.unpack("<HH", header[26:30])
        r.read(name_length + extra_length)
        unpack, rest = zlib.decompressobj(-15), b""
        while not unpack.eof and (block := r.read(1 << 20)):
            *full, rest = (rest + unpack.decompress(block)).split(b"\n")
            yield from (line.decode("utf-8", "replace") for line in full)
        if rest:
            yield rest.decode("utf-8", "replace")


page = urllib.request.urlopen(PAGE, timeout=60).read().decode()
parts = sorted(set(re.findall(r'BasicCompanyData-[\d-]+-part\d+_\d+\.zip', page)))
found = {}
for part in parts:
    rows = csv.reader(lines("http://download.companieshouse.gov.uk/" + part))
    head = [h.strip() for h in next(rows)]
    number, sic = head.index("CompanyNumber"), head.index("SICCode.SicText_1")
    for row in rows:
        if len(row) > sic and row[number] in wanted:
            found[row[number]] = row[sic].split(" - ")[0].strip()
    print(part, len(found), "of", len(wanted), flush=True)
tmp = OUT / "sectors.csv.part"
with open(tmp, "w", newline="") as f:
    csv.writer(f).writerows([("company_number", "sic_code"), *sorted(found.items())])
con.execute(f"copy (select * from read_csv('{tmp}', header = true, all_varchar = true)) to '{OUT}/sectors.parquet' (compression zstd)")
tmp.unlink()
