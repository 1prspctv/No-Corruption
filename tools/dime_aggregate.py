#!/usr/bin/env python3
"""Summarize one cycle of DIME itemized contribution records (uncompressed CSV on stdin).

Source: Adam Bonica, Database on Ideology, Money in Politics, and Elections (DIME), Public
version 4.0, Stanford Libraries, https://data.stanford.edu/dime, licensed ODC-BY 1.0.

Counts only gifts from individuals (contributor.type == "I") to federal recipients
(seat starting with "federal"), nets refunds per donor (bonica.cid) and drops donors whose
net total is zero or less. Writes one JSON summary to stdout: totals, donor counts, the share
of dollars from the largest donors, and breakdowns that help check the filters.

  curl -L URL | gzip -dc | python3 tools/dime_aggregate.py --cycle 2024 --source-file contribDB_2024.csv.gz
"""
import argparse, json, sys, time
import pandas as pd

AMOUNT, CID, CTYPE, SEAT = "amount", "bonica.cid", "contributor.type", "seat"
TOP_N = [100, 1000, 10000, 25000, 100000]
TOP_FRAC = {"top_0.01pct_of_donors": 0.0001, "top_0.1pct_of_donors": 0.001, "top_1pct_of_donors": 0.01,
            "top_10pct_of_donors": 0.10}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cycle", type=int, required=True)
    ap.add_argument("--source-file", required=True)
    ap.add_argument("--chunksize", type=int, default=2_000_000)
    a = ap.parse_args()
    t0 = time.time()
    src = sys.stdin.buffer
    reader = pd.read_csv(src, usecols=lambda c: c in (AMOUNT, CID, CTYPE, SEAT), dtype=str,
                         chunksize=a.chunksize, encoding="latin-1", on_bad_lines="skip", engine="c")
    parts, seat_tot, ctype_tot, rows, cols_seen, no_id = [], {}, {}, 0, None, 0.0
    for chunk in reader:
        if cols_seen is None:
            cols_seen = list(chunk.columns)
            missing = {AMOUNT, CID, CTYPE, SEAT} - set(cols_seen)
            if missing:
                print(json.dumps({"error": f"missing columns {sorted(missing)}", "columns_found": cols_seen}))
                sys.exit(2)
        rows += len(chunk)
        amt = pd.to_numeric(chunk[AMOUNT], errors="coerce").fillna(0.0)
        seat = chunk[SEAT].fillna("")
        ctype = chunk[CTYPE].fillna("")
        for k, v in amt.groupby(seat).sum().items():
            seat_tot[k] = seat_tot.get(k, 0.0) + float(v)
        for k, v in amt.groupby(ctype).sum().items():
            ctype_tot[k] = ctype_tot.get(k, 0.0) + float(v)
        keep = seat.str.startswith("federal") & (ctype == "I")
        cid = pd.to_numeric(chunk.loc[keep, CID], errors="coerce")
        no_id += float(amt[keep][cid.isna()].sum())
        g = amt[keep].groupby(cid).sum()
        parts.append(g)
        if len(parts) >= 8:
            parts = [pd.concat(parts).groupby(level=0).sum()]
        print(f"{rows:,} rows read, {time.time()-t0:,.0f}s", file=sys.stderr)
    if cols_seen is None:
        print(json.dumps({"error": "no rows read"}))
        sys.exit(2)
    donors = pd.concat(parts).groupby(level=0).sum() if parts else pd.Series(dtype=float)
    donors = donors[donors > 0].sort_values(ascending=False)
    total = float(donors.sum())
    n = int(len(donors))
    cum = donors.cumsum()
    out = {
        "cycle": a.cycle,
        "source": "DIME Public version 4.0 (Bonica 2024), https://data.stanford.edu/dime, ODC-BY 1.0",
        "source_file": a.source_file,
        "computed_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "rows_read": rows,
        "filter": "contributor.type == 'I' and seat startswith 'federal'; net per bonica.cid; donors with net > 0",
        "individual_federal_dollars": round(total, 2),
        "donors": n,
        "dollars_without_donor_id_excluded": round(no_id, 2),
        "shares": {},
        "thresholds": {},
        "dollars_by_seat_all_contributors": {k: round(v, 2) for k, v in sorted(seat_tot.items(), key=lambda x: -x[1])[:25]},
        "dollars_by_contributor_type_all_seats": {k: round(v, 2) for k, v in sorted(ctype_tot.items(), key=lambda x: -x[1])},
        "seconds": round(time.time() - t0),
    }
    if n and total > 0:
        for k in TOP_N:
            if n >= k:
                out["shares"][f"top_{k}_donors"] = round(float(cum.iloc[k - 1]) / total, 6)
                out["thresholds"][f"top_{k}_donors_min_usd"] = round(float(donors.iloc[k - 1]), 2)
        for name, frac in TOP_FRAC.items():
            k = max(1, int(round(n * frac)))
            out["shares"][name] = round(float(cum.iloc[k - 1]) / total, 6)
            out["thresholds"][name + "_count"] = k
            out["thresholds"][name + "_min_usd"] = round(float(donors.iloc[k - 1]), 2)
        out["thresholds"]["largest_donor_usd"] = round(float(donors.iloc[0]), 2)
        out["shares"]["largest_donor"] = round(float(donors.iloc[0]) / total, 6)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
