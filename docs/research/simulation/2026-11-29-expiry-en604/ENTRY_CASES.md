# Entry cases: what each book did with each cue

Full rows are in [ENTRY_CASES.json](ENTRY_CASES.json): 21 NIFTY phase episodes
and 121 SENSEX CROSS cues, with the chosen and opposite books. Every rupee of
the eight profile totals used there reconciles to the rows. Built by
[entry_cases.py](entry_cases.py) from the frozen ledgers; nothing was replayed.

## NIFTY: why requiring two phases did worse than any one phase

10 dates. "Union" trades the first phase vote; "consensus" waits for a second.

| | Normal | Strict |
|---|---|---|
| Union net | -1,264.36 | -2,229.13 |
| Consensus net | -2,743.11 | -3,346.96 |
| **Gap** | **-1,478.75** | **-1,117.83** |
| From dropping 13 one-vote episodes (9 had traded) | -121.87 | **+239.05** |
| From waiting, then not filling (2 episodes) | -1,034.98 | -1,034.98 |
| From waiting, then a different strike (1 episode) | -321.90 | -321.90 |

The three rows add exactly to the gap. The other kept episodes ended the same.

| Date | First vote | Waited | One-vote entry | Two-vote entry |
|---|---|---|---|---|
| 2026-08-25 | 14:32:11 | 10 s | 24250 CE, -624.19 | 24200 CE, -946.09 |
| 2026-08-25 | 14:48:21 | 50 s | 24250 CE, **+1,085.62** | not filled |
| 2026-09-15 | 14:18:51 | 10 s | 23200 PE, -50.64 | not filled |

(Amounts are the same under both fills for these three.)

* **The wait did most of the harm** (₹1,357 of the gap under either fill).
  Dropping one-vote episodes cost ₹122 under normal fills and **helped** by
  ₹239 under strict fills.
* The registered label shuffle ([EN607-null.json](EN607-null.json)) agrees:
  within their own dates, the episodes that later got a second vote are
  ordinary. 8 of 21 episodes carry the label, only 4 dates hold both kinds, so
  there are just 144 relabellings. Shares at least / at most as high as
  observed: normal 49% / 51%, strict 65% / 36%.
* This is 3 changed trades on 2 dates. It explains this sample; it is not a
  general law about waiting.
