# Focused reconsideration (R2): EN554–EN563

**Proposal:** `C:/Users/Urveesh/Desktop/trading-sentinel/docs/research/simulation/2026-11-28-expiry-en554-plan/PROPOSAL-R2.md` with `packet-r2.json` (revision 2).
**SHA256 bound:** `5db3913ce4a5a2fb1ad4f5d426288ce3f3eb4e4d0d3290f7c2cb4f13b8621b0a`. This is the value supplied by the planner and recorded in `packet-r2.json`. I could not recompute it (no shell).
**Base HEAD:** 9a5ecacd.
**Reviewer:** Claude Code family-verifier, `claude-opus-5-5`, same read-only session on the claude2 account. This is the second and final focused exchange. The R1 review (bound to `a661f057…3dfe`) stays as it is and does not cover this hash.

## What I inspected versus what the planner executed

**My read-only inspection this round:**
- `ISSUES_R2.md` (the delta table) and the full `PROPOSAL-R2.md`.
- `packet-r2.json`: ten families EN554–EN563, `qualified_profit=false`, shared 30,000/10,000 budget, no ticket cap.
- `WORKFLOW.md` in full.
- Bounded prefixes of `SYSTEM_GUIDE.md` (1–60), `NEXT_AGENT_PLAN.md` (1–60), `HANDOVER_CHECKLIST.md` (1–50) and `SYSTEM_CODE_ATLAS.md` (1–40). These confirm the EN553 delivery is Dev research only, with no settings change, push or deploy.
- `2026-11-17-expiry-en/ANATOMY3.md` lines 105–154 (EN13, EN14) and `ANATOMY4.md` lines 115–164 (EN29–EN32).

From R1 I carry forward my own reads of `sources49.py`, `book49.py` (60–340), `witness49.py` (1–102), `quotes46` and `dispatch46.first_fill` excerpts, `EN548.md`, and the `EN527-Q.json retest|full|adverse|base` trace.

**Planner-executed, not repeated by me:** the hash and packet validation, `tests46` (95 tests), `test49` (6 tests; 101 total), `deliver49` verify (5,664 order rows) and `witness49` (144 entry witnesses plus alias counts).

**Still unchecked:**
- Byte comparison of the saved R1 review against my R1 output.
- Root guides beyond their prefixes; `CHECKPOINT.md`; `compare49`/`study49`/`audit49`; Ledger and fee internals; the other EN527 ledger slices.
- Q availability for any new date; S inventory; P21 Q adapter feasibility.
- The other cited priors (EN05, EN10/12, EN18/34/53, EN25/28/57, EN275, EN300, EN304/305, EN422/476/502, EN545/552), apart from the LINEAGE43 and INHERITANCE summaries.
- No market data, reserved outcome or Production was accessed.

## New evidence from the older reports

**EN14 (second wave)** beat chasing the first impulse in all three development years, but still lost in two of three. Its lesson: if a burst is traded at all, the second wave is the less bad entry.

**EN30 (second wave at a held base)** beat EN14 by +5,332 in development. On fresh data it was −2,816 NIFTY / −1,757 SENSEX, roughly its random-side null (−2,733 / −2,004). The report's lesson: "a held retrace is a better entry than a breakout. But … the next direction is a coin toss on fresh data."

This is the closest historical analogue to the EN527 lead and to EN555-B:
- EN554's primary estimand (retest minus first break) can be positive while both arms have no direction skill, which is exactly the EN30 trap.
- EN555 is a changed trigger and data contract (received-depth ticks, a five-minute range with K=0.25·ATR, a 120 s episode, the break ceiling). It does not reopen EN30 on fresh data. Its one-date result cannot overturn EN30's fresh null.

**EN32** (ATM/ITM instead of OTM for the range trade) cut losses by 20–99% but still lost everywhere. That frames EN558 as an expression or risk question, not an edge.

## Resolution of the R1 issues

| # | Fam | R1 finding | R2 change (verified in text) | Status |
|---|---|---|---|---|
| 1 | 554 | Hard-coded date/lot/tick/strike/root | Dated adapter parameterizes date, universe, underlying, lot/tick, increment, paths and calendar; byte-identical Nov 17 ledgers plus the 5,664-row audit before any other date; old files untouched; NIFTY-only | Resolved |
| 2 | 554 | Reserved Nov 23 | RESERVED_AWAIT_OWNER suspends the batch at that position; no opening, no skipping | Resolved; owner-gated |
| 3 | 554 | Estimand | Per-date paired A−B at one lot, each arrival; nonpositive mean in either arrival means no improvement; unresolved days reported separately and block any batch claim | Resolved |
| 4 | 559–561 | Range edge not serialized | Old `boundary` kept for parity; new fields (edge/high/low/ATR/K, realized displacement, clocks, return price) asserted against `witness49.prefix` | Resolved |
| 5 | 555 | Reclaim/band ambiguity | B needs reclaim > K after the return; C uses band [0,K] and needs an earlier strictly post-break state > K; both before break+120 s; reports C-before-A and C-only | Resolved |
| 6 | 556 | Weak alias rules | One per-side midpoint-reset excursion ID; only data after a break can close it; dedup opens only if funded campaigns merge in both arrivals, else ALIAS_REUSE | Resolved; sign checked (side·(price−mid)≤0) |
| 7 | 557 | Question mismatch | Restated as price protection/retry; one-lot primary; size effect separate; first-packet alias check for C; headroom and VWAP reported | Resolved |
| 8 | 558 | Strict selection / headroom | Exact original selection clock with strict reads; dated one-step ITM; headroom and one-lot/full aliases reported | Resolved; see minor item b |
| 9 | 559 | D undefined / breached at entry | Call level = min(edge−K, return), put level = max(edge+K, return); never tighter than the return price; labeled post-hoc | Resolved |
| 10 | 560 | Cancel clause | DEADLINE_NOT_APPLICABLE keeps C0; purchases never altered; shares the EN555-B reclaim definition; not an independent confirmation | Resolved |
| 11 | 562 | Latch semantics | Earliest admissible cue while flat latches; fires at the next check with a fresh quote, original ceiling and room; STALE_AT_CHECK and EXPIRED_AT_CHECK; no queued cues while occupied | Resolved; see minor item c |
| 12 | All | Variant/ledger cap | 24 new (including 12 phases) plus 1 reference = 25 policies, at most 300 records (=25×12); table sums to 24 | Resolved |
| 13 | All | In-sample selection | No best-on-Nov-17 choice; EN527+C0 stays primary; activated alternatives become declared secondaries | Resolved; see minor item a |
| 14 | 563 | Six-attempt semantics | One cap shared across sources, counting admitted intents including non-fills (matches `book49` counting); displacement recorded; no per-source rescue | Resolved |
| 15 | Review | Verification limits | Planner's runs disclosed as planner-only | Resolved as disclosure |

## Remaining items (none hard)

- **(a) Registration consistency (EN554).** The EN554 section names only EN561's exit alternatives as pre-registered secondaries, while the shared section makes all activated EN555/557/558 entry alternatives and the EN559/560 exit alternatives secondaries. Before any new date, the registration must enumerate the exact secondary set. Membership is fixed by Nov 17 activation counts, never by sign.
- **(b) EN558 ATM rounding.** Use the dated strike increment, not a literal 50.
- **(c) EN562 wording.**
  - A STALE_AT_CHECK drop should still allow later, distinct cues to latch.
  - State explicitly that the inherited rule refusing a cue whose break came before the last sale (`cue.anchor < reset`) still applies.
- **(d) EN556 scope.** Excursion state runs on the generator's own break cues (after its 120 s skip and one-per-minute rule). Crossings the generator suppresses are not observed. Say so in the count report.
- **(e) EN30 lesson.** Add the already-generated simultaneous opposite-side retest control (`retest_opposite`, already produced by `sources49`) as a declared EN554 secondary, reported as A minus opposite. This is not a new rule. Fresh-data direction skill was what EN30 lacked; a retest-versus-break gain alone cannot show it.

## Per-family disposition

- **EN554 — DATA_BLOCKED.** Money waits for authorized new eligible NIFTY Q dates. The registration stage may proceed now with items (a) and (e).
- **EN555 — PROCEED_PILOT.** Count-only witness first (returns, band touches, reclaims, A→B lags against both arrivals), then a paired plus whole-book run on Nov 17. B is the received-depth analogue of EN30. A Nov 17 result is a one-date mechanism, not a reversal of EN30's fresh null.
- **EN556 — PROCEED_PILOT** (upgraded from REVISE). Count-only mapping of the midpoint-reset excursion IDs onto archived attempted and funded campaigns. The single dedup contrast runs only if funded campaigns merge in both arrivals; otherwise ALIAS_REUSE with no score.
- **EN557 — PROCEED_PILOT.** Count-only check of limits and packets first. ALIAS_REUSE for C if the first packet matches the archived first eligible packet in both arrivals. One-lot primary.
- **EN558 — PROCEED_PILOT.** Route availability and affordability witness at the original selection clock first; stop unsupported routes before money. Per EN32 and EN548, read the result as expression or risk, not edge.
- **EN559 — PROCEED_PILOT.** Post-hoc single-level diagnostic. Count EN541-on-EN527 confirmed exits lying between the return price and the new level before any money.
- **EN560 — PROCEED_PILOT.** Deadline activation witness first; inactive means no score. Report jointly with EN555-B.
- **EN561 — PROCEED_PILOT.** Lowest priority. Target-attainability witness first. B/C carry forward only as pre-registered secondaries.
- **EN562 — PROCEED_PILOT.** Synthetic harness first, then Nov 17 replay of all 12 phases, reporting median and worst. This is an implementation feasibility study, not a change to live cadence.
- **EN563 — SUPPORT_BLOCKED.** Integration waits for at least two funded new EN554 dates and a frozen P21 adapter. The count-only Nov 17 collision ledger, under the shared six-intent cap, may proceed.

## Whole-plan checks

- **Budget and coverage:**
  - Shared 30,000/10,000 budget; no ticket or lot clamp.
  - One verdict for each of the ten families; no Cartesian mixture.
  - Budget arithmetic consistent; EN555-B and EN560-B correctly declared as one premise.
  - Future EN554 dates and EN563 integration need their own freezes and budgets.
- **Exact next stage that may proceed (Dev only):**
  1. Build the dated adapter and the serialization layer as new files.
  2. Prove Nov 17 parity: byte-identical EN527 retest and break ledgers at both arrivals, both size profiles and all fee arms; the 5,664-row audit; the 144 witness checks.
  3. Run the count-only preflights in the order EN555 → EN556 → EN557, then the pre-money difference witnesses for EN558–EN561, the EN562 synthetic harness, the EN563 collision ledger and the EN554 registration document.
  4. Each family's money stage opens only after its own count-only freeze, with aliases stopped first.
- **Limits of this review:**
  - Proceed means bounded research or pilot scope only. It is not a qualified successor, not an expected profit, not authorization to open reserved or unopened data, and not a deployment decision.
  - Any further substantive edit needs a new hash and a new review.
