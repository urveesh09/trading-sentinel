# EN554 registration: unchanged plain EN527 retest on new received depth

Registration only. Money is DATA_BLOCKED. Registered 2026-11-28 before any
new-date outcome. Machine record: EN554-registration.json. Governing text:
PROPOSAL-R2.md (SHA256 5db3913c...) with REVIEW_RESOLUTION.md.

## Primary

- Policy: unchanged plain EN527 retest with C0, one lot, 30,000 opening cash
  and a shared 10,000 all-in session ceiling. No adds, ticket cap or lot
  clamp.
- Comparator: the unchanged first-break source on the same supported NIFTY
  dates.
- Estimand: per-date paired net difference, retest minus first break, at one
  lot, separately for 0.25s and 3s arrival. Covered no-cue and no-fill dates
  count with the policy's actual result.
- Missing or unresolved days are reported separately and never zeroed into
  the mean. Any unresolved arm blocks a complete-batch improvement claim.
- Decision rule: "no improvement" if the mean paired difference is not
  positive in either arrival over the fixed batch of the next ten eligible
  NIFTY expiries. Descriptive replication only, not significance or
  qualification.

## Secondary roster (fixed now; membership by activation or alias, never by sign)

| ID | Rule | Member |
| --- | --- | --- |
| EN554-SEC-FIRSTBREAK | first break (primary comparator) | yes, required |
| EN554-SEC-OPPOSITE | the exact sources49 retest_opposite (own token, cue, ceiling, non-fill); report retest minus opposite beside retest minus first break | yes, required [C2] |
| EN554-SEC-FULL | retest and first break at supported full size | yes, required |
| EN554-SEC-PURE5 | +5 rupees per order, frozen intents with feasibility receipts | yes, required |
| EN554-SEC-ADAPTIVE5 | +5 rupees per order, fee-sensitive decisions regenerated | yes, required |
| EN555-B | reclaim above K after the return, before break+120s | yes, ACTIVE |
| EN555-C | band touch [0, K] after an earlier state above K | yes, ACTIVE |
| EN557-B | min(break ceiling, return 1% ceiling) | yes, ACTIVE |
| EN557-C | first supported post-arrival packet only | no, ALIAS_REUSE of the 2s TTL result |
| EN558-ATM | dated ATM route, selected strictly before setup [C3] | yes, ACTIVE |
| EN558-ITM1 | dated one-step ITM route | yes, ACTIVE |
| EN559-C | confirmed adverse boundary at K (identical buys) | yes, ACTIVE |
| EN560-B | 120s unproven-thesis deadline (identical buys) | yes, ACTIVE |
| EN560-C | deadline only when sellable value is below entry (identical buys) | yes, ACTIVE |
| EN561-B | range projection target (identical buys) | yes, ACTIVE |
| EN561-C | no profit target (identical buys) | yes, ACTIVE |

Management secondaries (EN559-C, EN560, EN561) are matched-purchase
analyses. Their returns are never added to the primary wallet. EN555-B and
EN560-B test one reclaim premise and are not independent confirmations. Entry
secondaries are reported with the registered direction diagnostic, not only
price. No member is selected or dropped by its November 17 profit. EN556
dedup and the EN562 schedules are not EN554 secondaries (the proposal does
not list them); their November 17 results stay diagnostics.

## Inputs a new date needs (adapter554.DatedSpec)

Dated expiry, underlying and index filter, lot, tick, strike increment, OTM
span, registered packet and SHA256, dated instrument catalogue and export
manifest, terminal calendar and dated tariff. The catalogue must give a
uniform lot and tick and a strike increment equal to the spec. Required
coverage: eleven completed index minutes with edge receipts and no gap above
5s, original-contract quotes at selection, break, return, arrival and exit
tail, and owner usage authorization. Preconditions: byte-identical November
17 parity (parity.json) and a new freeze for the date. Sources reset each
session. Trade seconds never substitute for received quotes.

## Eligibility and omission ledger (committed metadata only)

| Position | NIFTY expiry | Status | Basis |
| --- | --- | --- | --- |
| 1 | 2026-11-23 | RESERVED_AWAIT_OWNER; batch suspended here | reserved set; session identity in archive24.json; no committed received-quote receipt (received43.json lists only 11-16 and 11-17) |
| 2 | 2026-12-01 | NOT_YET_OCCURRED on 2026-11-28 | registered in the November 17 dated catalogue |
| 3-10 | not enumerated | no committed dated catalogue covers them | |

Eligible new dates: 0 of 10. Position 1 is neither opened nor skipped. No
omission receipt is issued for it, because that would require deciding a
reserved date's eligibility. Whether received depth exists for November 23
was not established: no acquisition or export folder was searched and no
outcome was read. Changing the sealed cohort needs the owner's separate
instruction.

## What would unblock money

The owner decides how position 1 is handled (open it, or authorize a
metadata-only disposition). After that, authorized received-depth receipts
for eligible dates in order, each with a dated tariff and a per-date freeze
under a separate compute budget.
