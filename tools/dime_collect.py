#!/usr/bin/env python3
"""Merge per-cycle DIME summaries (JSON files) into data/dime/donor_concentration.csv.

  python3 tools/dime_collect.py path/to/summaries/*.json
Rows for cycles already in the CSV are replaced; others are kept.
"""
import csv, json, sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "dime" / "donor_concentration.csv"
COLS = ["cycle", "individual_federal_dollars", "donors", "top_100_donors", "top_1000_donors", "top_10000_donors",
        "top_25000_donors", "top_100000_donors", "top_0.01pct_of_donors", "top_0.1pct_of_donors", "top_1pct_of_donors",
        "top_10pct_of_donors", "largest_donor", "largest_donor_usd", "top_1pct_of_donors_count",
        "dollars_without_donor_id_excluded", "rows_read", "source_file", "computed_utc"]
rows = {}
if OUT.exists():
    for r in csv.DictReader(open(OUT, newline="")):
        rows[r["cycle"]] = r
for p in sys.argv[1:]:
    d = json.load(open(p))
    if "error" in d:
        print(f"skip {p}: {d['error']}", file=sys.stderr)
        continue
    r = {c: d.get(c, "") for c in COLS}
    r.update({k: v for k, v in d.get("shares", {}).items() if k in COLS})
    r["largest_donor_usd"] = d.get("thresholds", {}).get("largest_donor_usd", "")
    r["top_1pct_of_donors_count"] = d.get("thresholds", {}).get("top_1pct_of_donors_count", "")
    rows[str(d["cycle"])] = r
OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    for k in sorted(rows, key=int):
        w.writerow(rows[k])
print(f"{len(rows)} cycles in {OUT}")
