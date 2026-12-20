#!/usr/bin/env python3
"""Pull snapshots from the FEC's OpenFEC API into data/fec/.

Snapshots are raw source material, not ledger facts. A person promotes a number into
ledger/facts.csv (with its source URL, date and method) after checking it.

  FEC_API_KEY=... python3 tools/fec_pull.py          # key from https://api.data.gov/signup/
  python3 tools/fec_pull.py --dry-run                # print the URLs only

Without FEC_API_KEY the script uses DEMO_KEY, which allows only a few calls an hour.
Standard library only.
"""
import argparse, datetime as dt, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://api.open.fec.gov"
CONFIG = ROOT / "tools" / "fec_queries.json"
OUT = ROOT / "data" / "fec"


def get(path, params, key):
    q = dict(params, api_key=key)
    url = f"{BASE}{path}?{urllib.parse.urlencode(q, doseq=True)}"
    req = urllib.request.Request(url, headers={"User-Agent": "no-corruption-fact-ledger"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r), url
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(30)
                continue
            raise
    raise RuntimeError("unreachable")


def redact(url):
    p = urllib.parse.urlsplit(url)
    q = [(k, "REDACTED" if k == "api_key" else v) for k, v in urllib.parse.parse_qsl(p.query)]
    return urllib.parse.urlunsplit(p._replace(query=urllib.parse.urlencode(q)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    key = os.environ.get("FEC_API_KEY") or "DEMO_KEY"
    cfg = json.loads(CONFIG.read_text())
    ok = failed = 0
    for cycle in cfg["cycles"]:
        for q in cfg["queries"]:
            params = dict(q["params"], cycle=cycle)
            if a.dry_run:
                print(BASE + q["path"] + "?" + urllib.parse.urlencode(params))
                continue
            note = None
            try:
                try:
                    data, url = get(q["path"], params, key)
                except urllib.error.HTTPError as e:
                    if e.code in (400, 422) and "sort" in params:
                        params.pop("sort")
                        data, url = get(q["path"], params, key)
                        note = f"API rejected sort ({e.code}); sorted locally by {q.get('local_sort')}"
                    else:
                        raise
                results = data.get("results", [])
                want = q["params"].get("committee_type")
                if want and results and any(r.get("committee_type") not in (None, want) for r in results):
                    note = (note + "; " if note else "") + f"WARNING: results include committee types other than {want}; check the filter before using"
                field = q.get("local_sort")
                if field and results and field in results[0]:
                    results.sort(key=lambda r: r.get(field) or 0, reverse=True)
                snap = {
                    "query": q["name"],
                    "source_url": redact(url),
                    "retrieved": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    "cycle": cycle,
                    "note": note,
                    "pagination": data.get("pagination"),
                    "results": results,
                }
                dest = OUT / str(cycle) / f"{q['name']}.json"
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(json.dumps(snap, indent=1, sort_keys=True) + "\n")
                print(f"ok   {cycle} {q['name']}: {len(results)} rows")
                ok += 1
            except Exception as e:  # keep going; report at the end
                print(f"FAIL {cycle} {q['name']}: {e}", file=sys.stderr)
                failed += 1
    if not a.dry_run:
        print(f"{ok} snapshots written, {failed} failed")
    sys.exit(1 if failed and not ok else 0)


if __name__ == "__main__":
    main()
