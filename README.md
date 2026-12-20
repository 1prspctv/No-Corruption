# No-Corruption

A fact ledger for campaign finance reform content. Every number used in a chart, card, video or post lives here once, with its source link, the date it was read, how it was built and a grade, so anything we publish can be traced and checked.

## What's here

| Path | What it is |
|---|---|
| `ledger/facts.csv` | The ledger: one verified fact per row. |
| `ledger/SCHEMA.md` | What each column means, the A/B/C grades and the rules. |
| `tools/validate.py` | Checks the ledger. `--publishable ID ...` refuses facts that are unverified or past their review date. `--due 30` lists facts that need re-checking soon. |
| `tools/fec_pull.py` | Pulls snapshots from the FEC's OpenFEC API into `data/fec/`. Snapshots are raw material; a person promotes numbers into the ledger. |
| `data/series/` | Tables built from ledger ids, ready for charts such as the bar chart race. |
| `picks/` | Proposed fact sets for specific pieces. |
| `backlog/candidates.csv` | Figures seen elsewhere that still need a source before they can enter the ledger. |
| `.github/workflows/` | `validate.yml` runs the checks on every change and weekly; `fec-pull.yml` pulls FEC snapshots monthly or on demand. |

## Adding a fact

1. Read the number at its source. Copy it exactly.
2. Add a row to `ledger/facts.csv` with the source URL, where on the page it is, today's date in `retrieved`, the method, any caveats, a grade and a review date.
3. Run `python3 tools/validate.py`.

Grades: **A** primary records (FEC filings, court records, primary nonpartisan survey data), **B** respected secondary research or news reporting of records, **C** a single advocacy source or an unsourced figure. Content uses A and B; C only with attribution.

## FEC API key

`fec-pull.yml` uses the repository secret `FEC_API_KEY` if it exists, and the FEC's shared `DEMO_KEY` otherwise, which allows only a few calls an hour. A free key comes from https://api.data.gov/signup/ and goes in Settings > Secrets and variables > Actions as `FEC_API_KEY`.
