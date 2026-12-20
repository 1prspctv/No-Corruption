# Proposed facts: Citizens United anniversary, Thursday January 21, 2027 (17 years)

Status: proposal, not approved. Every number below is a row in `ledger/facts.csv`.
Before publishing, run:

```
python3 tools/validate.py --publishable scotus-citizens-united brennan-2006-dark-money brennan-2024-dark-money \
  fec-2012-ie-total fec-2024-ie-total derived-ie-growth-2012-2024 brennan-2024-dark-by-party \
  io-2025-ie-corruption io-2025-ie-corruption-rep pew-2023-spending-limits mt-i194-passed mt-i194-status
```

## Core story

Seventeen years ago the Supreme Court let corporations and unions spend without limit on elections. Spending exploded, much of it from donors no one can see, on both sides. Most voters of both parties call it corruption, and states are now testing fixes.

## Lead facts

| Role | Fact (ledger id) | Why it works |
|---|---|---|
| The hook | On January 21, 2010, the Court ruled 5–4 in Citizens United (`scotus-citizens-united`) | The date is the news peg. |
| Before and after | Dark money was under $5 million in 2006 (`brennan-2006-dark-money`); it topped a record $1.9 billion in 2024 (`brennan-2024-dark-money`) | The single most striking contrast. Present it as "from under $5 million to more than $1.9 billion", not as a multiple, because the two estimates use different methods. |
| Growth since the ruling | Independent expenditures rose from $1.25 billion in 2012 to $4.43 billion in 2024 (`fec-2012-ie-total`, `fec-2024-ie-total`); about 3.5 times, or about 2.6 times after inflation (`derived-ie-growth-2012-2024`) | All FEC, grade A, and the full 2012–2024 series in `data/series/fec-outside-money-by-cycle.csv` feeds the bar chart race. |
| Both sides | Dark money groups backing Democrats spent about $1.2 billion and those backing Republicans about $664 million (`brennan-2024-dark-by-party`) | Keeps the piece from reading as partisan, which the cross-party polling depends on. |
| The public agrees | 79% say big independent spending creates corruption or its appearance, including 74% of Republicans (`io-2025-ie-corruption`, `io-2025-ie-corruption-rep`); 72% want limits on campaign spending (`pew-2023-spending-limits`) | Cross-partisan majorities, one from a reform group's YouGov poll and one from Pew. |
| What to do | Montana voters passed I-194, barring corporate election spending, 65% to 34% (`mt-i194-passed`); a federal ruling is expected around mid-February (`mt-i194-status`) | Ends on action, not despair. |

## Optional supporting facts

- Strong candidate for a lead slot: the 100 largest individual donors gave under 1% of individuals' federal giving in 2008 and about 16% in 2024 (`dime-2008-top100-share`, `dime-2024-top100-share`, `derived-dime-top100-growth-2008-2024`). This is our own calculation from Stanford's DIME data, so cite it as "analysis of Stanford's DIME data", and say "from under 1% to about 16%" rather than quoting the multiple.

- Super PACs raised $824 million in 2012 and $5.10 billion in 2024 (`fec-2012-superpac-receipts`, `fec-2024-superpac-receipts`).
- Dark money groups gave $1.3 billion to super PACs in 2024, more than the two previous cycles combined (`brennan-2024-dark-to-superpacs`).
- Big donors on each side: Elon Musk spent at least $277 million backing Republicans (`musk-2024-277m`); Future Forward USA Action gave more than $304 million on the Democratic side (`brennan-2024-future-forward`). Use them together or not at all.
- The Court is still loosening the rules: in June 2026 it struck down limits on party spending coordinated with candidates, 6–3 (`scotus-nrsc-v-fec`).
- Cost-of-living link: 72% say health care and drug companies have too much influence through their money (`io-2025-healthcare-influence`).

## Check before January 21

- `mt-i194-status` and `me-superpac-cap-status` expire on January 15: re-check the Montana docket (the law takes effect January 1 unless blocked) and whether the First Circuit has ruled on Maine.
- Confirm Montana's 65% against the official state canvass.
- `brennan-2024-harris-top10` is grade C (no source given); don't use it until it's verified.

## Avoid

- Multiplying the 2006 and 2024 dark money figures together into "380 times"; the methods differ.
- Using the Trump top-10-donor share without a Democratic-side counterpart.
- "Campaign finance" as the lead phrase; lead with corruption and who pays.
