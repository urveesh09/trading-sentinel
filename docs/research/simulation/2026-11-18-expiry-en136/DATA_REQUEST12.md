# Requested Breeze evidence for November 19, 2026

This is a shopping list and budget, NOT an executed download target. Download
agent: use the expiry-download and breeze-history-download procedures. Do not
change their pins, ledger, pause, original targets or the 4,800 ordinary cap.
Use one guarded worker and the shared original database; do not call the SDK
ad hoc. All attempts, probes, opening lookups, failures and retries share the
same daily budget. No requests have been made by this proposal.

The provider documents 5,000 daily calls. The local normal cap is 4,800, leaving
200 untouched. Earlier 4,990/4,995 permissions were explicitly date-bound and
do not apply tomorrow. New scope needs a dated target through the skill's
supported maintainer procedure, not an invented script or command pasted here.

## Evidence already present — don't buy it twice

The November 18 downloader reference reports 46 NIFTY 2026 expiry dates
processed, 40 complete minute grids; 68 SENSEX dates processed, 59 complete
grids. SENSEX processing reached July 29, 2025; July 22 is partial, with 9 of
42 contracts saved. Its frozen SENSEX calendar has 111 dates ending backward at
October 4, 2024. These are receipt statements, not a fresh full database audit.
The same reference records 4,800 attempts already spent on November 18.

First produce a free coverage/receipt plan. Existing complete keys are skipped.
Do not silently reissue finished empty/rejected requests or run repair-ceiling.
An apparently missing candle inside a completed request can be a provider gap;
it is not automatically an authorized retry. Keep partial/empty evidence.

## Priority and maximum budget

| Priority | Evidence | Maximum attempts |
|---|---|---:|
| A | Current/forward expiry inputs and specific underlying gaps, 1 minute | 300 |
| B | Finish SENSEX older afternoon chains, 1 minute | 1,900 |
| C | Synchronized 1-second index/future/selected actual option contracts | 2,600 |
| Total ordinary allowance | All three, including overhead | 4,800 |
| Untouched safety reserve | No calls | 200 |

These are ceilings, not an instruction to spend everything. Freeze the actual
missing-key manifest before calls. Unused A/B allowance may go only to already
listed C keys, within 4,800 shared attempts, with the transfer in the receipt.
If B exceeds 1,900, preserve the unfinished list; don't consume C silently.
Stop on the workflow's failed probe, bad expiry, auth, memory or error gates.
No new date/strike search to use up spare calls.

## A — restore the inputs needed to evaluate new expiries

For both indices: full-session **one-minute index and front-month futures
OHLCV**, and futures OI when actually provided. Include the relevant next-front
warm-up according to the existing strategy's contract switch. Missing/zero
SENSEX futures activity remains a source limitation, not an invented price.

Check the previously reported gaps explicitly:

- NIFTY: November 3, 9 and 17, 2026.
- SENSEX: October 29, November 5 and 12, 2026.
- Each index's actual expiry sessions after the latest complete source receipt
  through November 18; request only missing inputs.
- November 19 SENSEX **only after that session actually closes**, if the
  exchange calendar and provider confirm that expiry. A morning download must
  not mark that afternoon complete. Complete it in a separate same-day slice
  if allowance/auth permits, otherwise leave it pending for the next day.

For an actually new expiry, request **12:00 to the verified contract close**,
one-minute expiring options: both CE/PE, opening-ATM ±10 strike steps (42
contracts), retaining raw OHLCV and OI. NIFTY steps50; SENSEX steps100. Opening
ATM uses only the opening index reference. Add index/futures warm-up if absent.
No requests into a later auction than that contract actually trades in.

The request includes all expiries in the frozen date list, including no-signal
days; don't download only days that retrospectively look profitable. The
chronological forward runner/EN55 registration stays unchanged. New variants
must be registered before any genuinely prospective scoring begins.

## B — finish the already-defined SENSEX afternoon target

Continue **July 22, 2025 backward to October 4, 2024**, using the exact actual
expiry calendar already frozen in targets/afternoons-20261118.json. Resume the
partial July 22 contracts and remaining older sessions; count existing receipts
instead of assuming every earlier date is empty. About 43 untouched target
dates remain in addition to the partial boundary, but only the free manifest
can establish the exact request count.

Per date: 12:00–verified close, **42 one-minute option contracts**, opening ATM
±10 steps, CE and PE, raw OHLCV/OI, with verified index/future minute inputs in A.
At most one afternoon request per contract if within the provider row ceiling.
Do not infer old SENSEX expiry weekdays from today's Thursday convention.

Keep newly acquired, never-inspected dates sealed: counts/timestamps/coverage
only until a candidate and evaluation contract are frozen. Check an exposure
registry first: a new download is not a fresh date if that date's outcomes were
already inspected elsewhere. Record partial previous exposure explicitly.
Older SENSEX is an additional historical transfer test, not a chronological
future test; NIFTY/SENSEX dates sharing the same market day are dependent.

Why useful: current improvements are NIFTY-centric and some contract choices
worsen SENSEX. More complete independent-index evidence is more useful than
another broad scan of the same NIFTY 2023–26 outcomes.

## C — buy resolution at tradable contracts, not just opening ATM

Maximum26 sessions (13 per index), selected by calendar recency, not P&L.
This is the first frozen cohort, already present in the existing target:

**NIFTY**: 2026-11-17, 11-09, 11-03, 10-27, 10-19, 10-13, 10-06, 09-29,
09-22, 09-15, 09-08, 09-01, 08-25.

**SENSEX**: 2026-11-12, 11-05, 10-29, 10-22, 10-15, 10-08, 10-01, 09-24,
09-17, 09-10, 09-03, 08-27, 08-20.

Alternate newest NIFTY, newest SENSEX, then next pair. Existing complete
one-second windows cost zero; preserve them. Missing underlying inputs in A
come before C. No replacement date picked after seeing a loss or provider gap.

For each date request genuine **one-second OHLCV** (OI only when supplied)
from **12:30 to the verified close**, synchronized for:

1. The index.
2. The front future identified by the frozen contract calendar.
3. Up to six distinct expiring options chosen below.

**Exact strike selection, before second-level prices are opened:** derive the
funded parent instrument keys from three literal, already-frozen round-11
reference policies: for NIFTY, REF:B0, EN126:0002 and EN129:0011; for SENSEX,
the price-only REF:B1, EN126:0009 and EN126:0010. The SENSEX trio are labelled
transport controls, not substitutes for missing OI-based S/T evidence. Each
can have at most two parents, so the union is at most six contracts per date. This uses causal
minute-policy contract decisions on a fixed calendar cohort, never the day's
largest winner/high/low. If an anchor lacks its required OI it supplies no keys;
do not substitute an invented OI series or silently change the anchor.

Use a metadata-only planning pass that emits date, expiry, strike, right,
instrument, source/missing status and request count; no P&L or ranking. If no
anchor funds a contract, retain index/future evidence and request no speculative
extra options for that date. Do not fill unused slots with hindsight winners.
Freeze the union manifest before any new second-level data is analysed.

This cohort supports management comparisons at those anchors' actual contracts.
It **does not cover every contract a new entry policy might choose**. Report
unsupported parents and missing windows; compare policies on a common covered
date set and separately bound full-intent results. No silent survivor filtering.

With a close no later than15:40, a12:30 start requires at most12 windows of
≤16minutes per series (≤961 possible inclusive seconds). At most8 series ×12
windows ×26 dates = **2,496 calls**, leaving104 inside C for counted lookups,
approved probes and boundary overhead. This is an upper planning estimate,
not guaranteed completeness or availability. Recompute from the verified close
and existing keys. Preserve holes and overlapping endpoints without duplicate
consumption. Never upscale minute candles into seconds. Derive10-second bars
with raw coverage provenance, retaining incomplete bins as incomplete.

Why useful: EN137 tests fast profit capture without fast-stop noise; EN142
tests persistence of adverse moves. Whole-afternoon paths also distinguish
native signal timing from an engine/order delay. One-second OHLC still cannot
identify within-second high/low order or executable spread/depth.

## What I do NOT want requests spent on tomorrow

- NIFTY2020–22: past attempts found no expiry chains; don't repeatedly probe
  it without a newly supported availability reason and owner-selected scope.
- Re-downloading complete opening-ATM seconds while funded strikes are absent.
- More next-week contracts already ruled unaffordable at these ticket sizes.
- Stock/news feeds unrelated to these ten hypotheses.
- Supposed historical bid/ask, queue position or exchange acceptance: these
  candle calls do not provide them. Existing live packet exports are a separate
  operation and are not assumed authorized here.

## Deliverables required from the download agent

Frozen missing-key/date/contract manifest; actual attempted-call ledger by
priority; quota/transfer receipt; returned expiry validation; OHLC/OI schema
checks; raw/deduplicated row counts; per-instrument minute/second coverage;
first/last timestamp and gap mask; source-close calendar; checksum archive;
date-exposure/seal status; and a pending/rejected list. Report zero versus
missing OI separately. Hash manifests and read through a sealed research mirror
only after the worker stops. A successful API response isn't a complete chain.

Request and row-limit references: [official Breeze SDK](https://github.com/Idirect-Tech/Breeze-Python-SDK)
and [API reference](https://api.icicidirect.com/breezeapi/documents/index.html).
Public material and observed SENSEX support differ in scope; the existing
validated BFO/BSESEN route and guarded provider checks govern these requests.
Never silently redirect a failed SENSEX request to another instrument/provider.
