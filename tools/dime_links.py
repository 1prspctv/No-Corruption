#!/usr/bin/env python3
"""Read the official DIME page and print a GitHub Actions matrix of contribDB_<year>.csv.gz links.

  python3 tools/dime_links.py all          # every cycle on the page
  python3 tools/dime_links.py 1980,2024    # only these cycles
"""
import html, json, re, sys, urllib.request

PAGE = "https://data.stanford.edu/dime"
want = sys.argv[1] if len(sys.argv) > 1 else "all"
req = urllib.request.Request(PAGE, headers={"User-Agent": "no-corruption-fact-ledger"})
text = html.unescape(urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace"))
links = {}
for url, year in re.findall(r'href="(https://[^"]+?contribDB_(\d{4})\.csv\.gz[^"]*)"', text):
    if "dropbox.com" in url and year not in links:
        links[year] = url.replace("dl=0", "dl=1")
if not links:
    sys.exit("no contribDB links found on " + PAGE)
years = sorted(links) if want == "all" else [y.strip() for y in want.split(",") if y.strip() in links]
if not years:
    sys.exit(f"none of {want} found; available: {sorted(links)}")
print(json.dumps({"include": [{"cycle": int(y), "url": links[y], "file": f"contribDB_{y}.csv.gz"} for y in years]}))
