#!/usr/bin/env python3
"""Check the fact ledger.

  python3 tools/validate.py                 # check every row's format
  python3 tools/validate.py --publishable ID [ID ...]
                                            # also check that these facts can be used in content today
  python3 tools/validate.py --due 30        # list facts whose review date falls within 30 days

Exits non-zero on any error. Standard library only.
"""
import argparse, csv, datetime as dt, re, sys
from pathlib import Path

LEDGER = Path(__file__).resolve().parent.parent / "ledger" / "facts.csv"
COLUMNS = ["id", "claim", "value", "unit", "period", "scope", "source_name", "source_title", "source_url",
           "source_location", "publisher_type", "published", "retrieved", "method", "caveats", "grade",
           "review_by", "tags", "status"]
REQUIRED = [c for c in COLUMNS if c not in ("value", "caveats", "tags")]
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PUB_RE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")
NUM_RE = re.compile(r"^-?\d+(\.\d+)?(-\d+(\.\d+)?)?$")  # a number or a range like 0.09-0.15
GRADES = {"A", "B", "C"}
STATUSES = {"verified", "needs-review", "retired"}


def iso(s):
    return dt.date.fromisoformat(s)


def load(path=LEDGER):
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != COLUMNS:
            raise SystemExit(f"error: columns must be exactly {COLUMNS}\n  found {reader.fieldnames}")
        return list(reader)


def check_rows(rows):
    errors, seen = [], set()
    for n, r in enumerate(rows, start=2):
        where = f"line {n} ({r.get('id') or '?'})"
        for c in REQUIRED:
            if not (r.get(c) or "").strip():
                errors.append(f"{where}: '{c}' is empty")
        fid = r["id"]
        if fid in seen:
            errors.append(f"{where}: duplicate id")
        seen.add(fid)
        if fid and not ID_RE.match(fid):
            errors.append(f"{where}: id must be lowercase-with-dashes")
        if r["source_url"] and not r["source_url"].startswith("https://"):
            errors.append(f"{where}: source_url must start with https://")
        if r["grade"] and r["grade"] not in GRADES:
            errors.append(f"{where}: grade must be A, B or C")
        if r["status"] and r["status"] not in STATUSES:
            errors.append(f"{where}: status must be one of {sorted(STATUSES)}")
        if r["published"] and not PUB_RE.match(r["published"]):
            errors.append(f"{where}: published must be YYYY, YYYY-MM or YYYY-MM-DD")
        for c in ("retrieved", "review_by"):
            try:
                iso(r[c])
            except ValueError:
                errors.append(f"{where}: {c} must be YYYY-MM-DD")
        try:
            if iso(r["retrieved"]) > iso(r["review_by"]):
                errors.append(f"{where}: review_by is before retrieved")
        except ValueError:
            pass
        for v in filter(None, (r["value"] or "").split("|")):
            if r["unit"] != "vote" and not NUM_RE.match(v):
                errors.append(f"{where}: value '{v}' is not a number")
        if fid.startswith("derived-"):
            ids = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)+", r["source_location"])
            if not ids:
                errors.append(f"{where}: derived fact must name its source ids in source_location")
    # derived facts must point at ids that exist
    for r in rows:
        if r["id"].startswith("derived-"):
            for ref in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)+", r["source_location"]):
                if ref not in seen:
                    errors.append(f"{r['id']}: refers to unknown id '{ref}'")
    return errors


def publishable(rows, ids, today):
    by_id = {r["id"]: r for r in rows}
    problems = []
    for fid in ids:
        r = by_id.get(fid)
        if r is None:
            problems.append(f"{fid}: not in the ledger")
            continue
        if r["status"] != "verified":
            problems.append(f"{fid}: status is {r['status']}")
        if iso(r["review_by"]) < today:
            problems.append(f"{fid}: review date {r['review_by']} has passed; re-check the source first")
        if r["grade"] == "C":
            print(f"note: {fid} is grade C; name the source in the content")
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--publishable", nargs="+", metavar="ID")
    ap.add_argument("--due", type=int, metavar="DAYS")
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD)")
    ap.add_argument("--ledger", default=str(LEDGER))
    a = ap.parse_args()
    today = iso(a.today) if a.today else dt.date.today()
    rows = load(Path(a.ledger))
    errors = check_rows(rows)
    if a.publishable:
        errors += publishable(rows, a.publishable, today)
    if a.due is not None:
        horizon = today + dt.timedelta(days=a.due)
        due = sorted((r["review_by"], r["id"]) for r in rows
                     if r["status"] == "verified" and iso(r["review_by"]) <= horizon)
        for d, fid in due:
            print(f"review by {d}: {fid}")
    for e in errors:
        print("error:", e)
    print(f"{len(rows)} facts checked, {len(errors)} errors")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
