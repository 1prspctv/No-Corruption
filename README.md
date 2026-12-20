# No-Corruption

A fact ledger for campaign finance reform content. Every number used in a chart, card, video or post lives here once, with its source link, the date it was read, how it was built and a grade, so anything we publish can be traced and checked.

## What's here

| Path | What it is |
|---|---|
| `ledger/facts.csv` | The ledger: one verified fact per row. |
| `ledger/SCHEMA.md` | What each column means, the A/B/C grades and the rules. |
| `tools/validate.py` | Checks the ledger. `--publishable ID ...` refuses facts that are unverified or past their review date. `--due 30` lists facts that need re-checking soon. |
| `tools/fec_pull.py` | Pulls snapshots from the FEC's OpenFEC API into `data/fec/`. Snapshots are raw material; a person promotes numbers into the ledger. |
| `tools/dime_aggregate.py` | Summarizes one cycle of Stanford's DIME donor records: how much of individuals' federal giving came from the largest donors. Run by `dime-pull.yml` on GitHub's machines. |
| `data/dime/` | DIME summaries by cycle (`donor_concentration.csv`). Raw DIME files are never stored here. |
| `data/series/` | Tables built from ledger ids, ready for charts such as the bar chart race. |
| `picks/` | Proposed fact sets for specific pieces. |
| `backlog/candidates.csv` | Figures seen elsewhere that still need a source before they can enter the ledger. |
| `.github/workflows/` | `validate.yml` runs the checks on every change and weekly; `fec-pull.yml` pulls FEC snapshots monthly or on demand; `dime-pull.yml` summarizes DIME on demand (Actions > Summarize DIME donor data > Run workflow). |

## Adding a fact

1. Read the number at its source. Copy it exactly.
2. Add a row to `ledger/facts.csv` with the source URL, where on the page it is, today's date in `retrieved`, the method, any caveats, a grade and a review date.
3. Run `python3 tools/validate.py`.

Grades: **A** primary records (FEC filings, court records, primary nonpartisan survey data), **B** respected secondary research or news reporting of records, **C** a single advocacy source or an unsourced figure. Content uses A and B; C only with attribution.

## FEC API key

`fec-pull.yml` uses the repository secret `FEC_API_KEY` if it exists, and the FEC's shared `DEMO_KEY` otherwise, which allows only a few calls an hour. A free key comes from https://api.data.gov/signup/ and goes in Settings > Secrets and variables > Actions as `FEC_API_KEY`.

## DIME

Donor-concentration figures come from Adam Bonica, *Database on Ideology, Money in Politics, and Elections: Public version 4.0* (Stanford Libraries, 2024), https://data.stanford.edu/dime, used under the Open Data Commons Attribution License (ODC-BY 1.0). The summaries in `data/dime/` are our own calculations from those files; the rules are in `tools/dime_aggregate.py`:

- Gifts from individuals to federal candidates, parties and PACs, netted per DIME donor ID.
- Left out: candidates' own money, joint-fundraising memo entries, transfers, conduit forwards, gifts recorded at ActBlue or WinRed (they reappear at the final recipient), 527 groups, and single gifts over $100,000 to a candidate committee (self-funding or filing errors).
- Some double counting through joint fundraising committees probably remains, which inflates the total and makes the top donors' shares, if anything, too low. Dollar totals are not used as facts for that reason.
- The records are itemized gifts: mostly over $200, plus small gifts that conduits such as ActBlue (from the 2000s) and WinRed (from 2019) itemize, so later cycles include far more small donors.
