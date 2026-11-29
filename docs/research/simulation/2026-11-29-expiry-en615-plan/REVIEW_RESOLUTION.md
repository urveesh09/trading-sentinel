# EN615–EN624: review resolution (governs the run)

One read-only review round by Claude family-verifier (claude-opus-5-5, high,
claude2 account, session `22877bdf-e053-48a7-a0e9-922e1b6834d3`). Verdict:
**PROCEED_PILOT on all ten, subject to C1–C18.** EN622's SENSEX part is
SUPPORT_BLOCKED; EN622 NIFTY money stays DATA_BLOCKED; EN624 part A is conditional.
Owner asked for one round, so there was no second exchange.

Read in this order, the earlier one winning: this file,
[CLAUDE_REVIEW_R1.md](CLAUDE_REVIEW_R1.md) (C1–C18, exact replacement wording),
[PROPOSAL.md](PROPOSAL.md) (SHA256 `0ddf6ed4…b074af`, left unedited so the review
hash still binds).

**All eighteen conditions are accepted and binding, including the two marked
ADVICE (C12, C18).** The table marks what the planner checked against source.

| Condition | What was wrong in the proposal | Planner check |
|---|---|---|
| C1 | B would have been opened before L2/L4/L5 were chosen | agreed by reading the order |
| C2 | futures rows counted across several contracts | agreed; `lab_dates.py` has no contract filter |
| C3 | stamp hazard argued wrongly; "close 14:30" is one minute late | agreed |
| C4 | a proposal cannot authorise its own data opening; "unseen" overstated | agreed |
| C5 | a low measured spread could have rescued closed SENSEX CROSS | agreed; the floor is 20 / 6 ticks |
| C6 | incremental book undefined, could pass on the old CROSS trades | agreed |
| C7 | money code has no NIFTY CROSS path | confirmed at `money606.py:24-31,49` |
| C8 | edge statistic mixed direction with activity; null had no rule | agreed |
| C9 | wrong EN166 cell quoted; alias gate could not fire | confirmed: cell 0004 NIFTY −14,722.22 on 56 trades; random strike −6,365.58 on 54 |
| C10 | quote files: see amendment below | source changed |
| C11, C13, C14, C16, C17 | missing exact statistic, hold, crossing rule, horizon, nesting rule | agreed |
| C15 | SENSEX one-second index exists on 8 dates only | confirmed: `2026-11-29-expiry-en582/SENSEX.md:17` |

## Amendment to C10 (found after the review; not reviewed)

C10 names export `20261117T103003Z`. That export is no longer on this machine; only
`20261127T103004Z` is, and it spans reserved dates. EN616 therefore uses only the 19
retained day files built from the old export through its hash-checked loader:
`2026-11-17-expiry-en/_local/quotes-20261117/quotes-<date>.pkl` (9 NIFTY: Sep 15,
22, 29, Oct 6, 13, 19, 27, Nov 3, 9; 10 SENSEX: Sep 10, 17, 24, Oct 1, 8, 15, 22,
29, Nov 5, 12). Nov 17 is not among them. Read them with `pickle.load` directly on
that fixed list: `qa.load`/`rec2026.sessions` need the missing manifest. Record
each file's SHA256 in the freeze. Never open either export folder. The old hash
check cannot be repeated, so label the spread `RETAINED_DERIVED_QUOTES`. If a
file's structure does not give best bid, ask and quantity, EN616 uses the floor.
Everything else in C10 stands.

Correction to the evidence note: `evidence/quote_and_second_presence.py` opened
quote files of exact cue dates (≤ 2026-10-27) inside `20261127T103004Z` and read
timestamps and contract identity only. No reserved or later date folder was opened.

## Consequences to keep in view

* EN619 is expected to be the main SENSEX question: does the **incremental** book earn
  at 20 ticks?
* EN618's prior is worse than the proposal said: the same settings lost on NIFTY in
  EN166, and its random-strike control lost less. It is priced once and then closed
  or kept.
* Fees explain the random buyer's loss: before fees, at 1 tick, random buyers are
  about +₹10 (SENSEX) and −₹14 (NIFTY) a trade.

## Validation instruction (owner: one round)

One family-validator run on the claude2 account, after all ten families have a
result or a recorded disposition. The brief must list this file, the review, every
freeze and result commit, and ask for: an independent rebuild of every priced book,
truncation and corruption checks for every adapter, a check that B was opened once
and after the A-choice commit, that no date outside the frozen rosters was read, and
that every verdict follows the registered rule. The validator reads source and
receipts itself and does not rely on the tester's summary. Findings are fixed and
committed once. If it returns FIXED or FAIL, the report says so plainly.
