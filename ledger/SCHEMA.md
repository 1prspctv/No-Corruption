# Fact ledger schema

`ledger/facts.csv` holds one fact per row. Every number used in content must point to a row here by its `id`.

| Column | Required | What goes in it |
|---|---|---|
| `id` | yes | Stable slug: lowercase letters, digits and dashes, starting with the source (`fec-`, `brennan-`, `pew-`, `io-`, `derived-`...). Never reuse or rename an id that content has used; retire it instead. |
| `claim` | yes | The fact as one plain sentence that can be quoted as written. |
| `value` | no | The number in machine form (`4426548047`, `0.79`). Several values are separated by `\|`. Empty for status facts. |
| `unit` | yes | `USD`, `share`, `ratio`, `vote`, `status`, `states`... |
| `period` | yes | What the number covers: ISO dates or a range (`2023-01-01/2024-12-31`), a year, or "as of" a date. |
| `scope` | yes | `federal`, `national`, `state (Montana)`... Say whether a dollar figure covers federal races only. |
| `source_name` | yes | Who published it (and authors where useful). |
| `source_title` | yes | Title of the page, report or table. |
| `source_url` | yes | Direct `https://` link to the page the number was read from. |
| `source_location` | yes | Where on that page: table, row, question number, section. |
| `publisher_type` | yes | Government, nonpartisan research, advocacy group (and which side), news... so a reader can weigh it. |
| `published` | yes | Date the source was published (`YYYY`, `YYYY-MM` or `YYYY-MM-DD`). |
| `retrieved` | yes | Date someone read the number at the source (`YYYY-MM-DD`). |
| `method` | yes | How the number was built: survey sample and dates, data source, calculation. |
| `caveats` | no | What it leaves out, how it can be misread, what to pair it with. |
| `grade` | yes | `A` primary records (FEC filings, court records, primary survey data from nonpartisan researchers). `B` respected secondary research or news reporting of records. `C` a single advocacy source or an unsourced figure. Content uses A and B; C only with attribution. |
| `review_by` | yes | Date after which the fact can't be published until someone checks it again. Live legal status gets a short date. |
| `tags` | no | `;`-separated topics, e.g. `dark-money;2024;both-sides`. |
| `status` | yes | `verified`, `needs-review` (found a problem, don't publish), or `retired` (keep the row, never publish). |

## Rules

1. One row per number. If a number changes, retire the old row and add a new one, so old content can still be traced.
2. Copy numbers exactly as the source prints them; put any rounding in `claim`, and the exact figure in `value`.
3. Derived facts (`derived-...`) name the ledger ids they come from in `source_location` and the arithmetic in `method`.
4. When respected sources disagree, add both rows and say in `caveats` which one content should use and why.
5. Keep facts that cut both ways (`both-sides` tag), such as money on each side and union money.
6. `python3 tools/validate.py` must pass before anything merges. Content tools should call `tools/validate.py --publishable ID ...` and refuse any number that fails.
