# V2 source-binding correction (before monetary inspection)

The first frozen run (3539c5c9) was stopped before any new P&L summary was inspected. Its atomic partial ledgers remain under `_local/ledgers`. They are not accepted results. The process tree was positively identified before termination; unrelated processes were not stopped.

Static source review found that the immutable reference dispatcher calls archived settings constructors inside signals30/signals29. That is correct for archival B reproduction, but it discards EN411's altered trend gate. Distinct outer cache identities alone cannot correct it. This is a defect in the new adapter's intended EN411 experiment, not evidence against that hypothesis or a change to historical B results.

V2 keeps all first-freeze source and receipts unchanged. `round38b.py` explicitly builds EN411 with shipped plans23 trend events and the shipped one-lot cost gate under the effective settings and spread scope. Every other case delegates to the identical first-freeze function. A .60/1% explicit control must match B, and raw .55/.65 event populations must actually differ before scoring. A finite all-panel count receipt is saved without new monetary scores.

New source: round38b.py, run38b.py, test38b.py, verify38b.py, report38b.py. Accepted artifacts: `_local/v2/ledgers`, freeze-v2.json, tests-v2.json, preflight-v2.json, ledger-index.json. Score remains once per accepted V2 freeze; partial first-attempt files and this disclosure are preserved. No parameter or pass rule changed because of a profit result. Fresh-process replay and financial verification must import the V2 bootstrap too.
