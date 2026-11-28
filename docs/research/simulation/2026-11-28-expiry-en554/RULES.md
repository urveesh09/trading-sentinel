# Executable rules, EN554-EN563 (versioned freeze 1)

Written 2026-11-28 before any new count, witness or score. Base Dev 4e3552be.
Governing text: PROPOSAL-R2.md (SHA256 5db3913ce4a5a2fb1ad4f5d426288ce3f3eb4e4d0d3290f7c2cb4f13b8621b0a)
plus REVIEW_RESOLUTION.md. Where this file adds an interpretation, it is
marked **[I]**. The five required clarifications are marked **[C1]**-**[C5]**.
Nothing here is selected by the sign of any November 17 result.

## 0. Scope, evidence and claims

- One already exposed received-depth expiry: NIFTY 2026-11-17. Packet,
  instruments and export manifest hashes are bound by the foundation freeze.
  No new export, download or acquisition. NIFTY 2026-11-23 and SENSEX
  2026-11-19 are reserved; the adapter refuses them.
- No successor, qualification, deployment or live-cadence claim. Every
  contrast is a same-date diagnostic. EN554 money is DATA_BLOCKED and EN563
  integration is SUPPORT_BLOCKED.

## 1. Dated adapter and units

DatedSpec parameterizes date, registered instrument universe, underlying and
index filter, lot units, option tick, strike increment, OTM span in strikes,
evidence paths and hashes, terminal calendar and tariff. Lot, tick and the
strike increment must equal the dated catalogue: every option of that
underlying and expiry has the same lot and tick, and the strike gaps have
minimum equal to the increment with every gap a multiple of it. NIFTY only.
November 17: 65 units, five-paise tick, 50-point increment, four-strike
(200-point) OTM span. Terminal calendar: completed index minutes closing
09:16-15:00, new cues 13:00-15:00, flat request 15:13, last modeled sale
15:14. Tariff: the archived NIFTY proxy (fixed 2360 paise per order plus
buy and sell rates). Actual broker charges are unverified. A different date
needs its own dated tariff, catalogue and packet receipts.

## 2. Shared account and execution (unchanged ancestor contract)

- Opening own cash 30,000; shared session all-in loss/exposure 10,000 over
  pending buys, held lots and gross losses on a FIFO lot ledger; one buy fee
  plus at most one fixed exit fee reserved per original lot. No 2,500 ticket,
  no three-lot clamp, no lifetime floor, no top-up, no adds. Same-session
  profits are quarantined; 50 percent of net session profit is swept at a
  flat boundary. One position at a time. At most six admitted buy intents per
  session, including non-fills.
- Decision at a received observation. Buy arrival 0.25s ("ordinary") or 3s
  ("adverse") later, both scenario inputs and not measured latency. TTL 2s
  after arrival, full quantity on one later received packet at or below the
  frozen limit, packet index after the cue packet. Unchanged displayed
  price/size levels stay debited. A non-fill sets ready and reset to the TTL
  end. Confirmed close sets reset to the last sale receipt and ready 60s
  later. A cue is refused while ready is later than its clock, or when its
  break (anchor) is earlier than reset.
- C0: modeled full-position net value at or below -35 percent of paid premium
  requests a stop; at or above +50 percent requests the target; 480s from
  fill; flat request 15:13. Sales arrive after request plus the same delay,
  on a later packet with enough visible bid depth for the whole remaining
  quantity, no later than 15:14. No sale means unresolved lots, which halt the
  book. Marks require full-position liquidation; missing marks stay unknown.
- Size profiles: "one" (one lot, primary) and "full" (all lots allowed by
  decision-time ask depth at or below the limit and the actual remaining
  room).
- Quote validity: received after registration, exchange age 0-2s, not
  crossed. tape.at returns the latest receipt at or before the clock (strictly
  before when strict) only if it is still within the 2s exchange age.

## 3. Fee treatments (3 per policy, each 2 arrivals x 2 sizes = 12 records)

- base: archived proxy.
- pure5 ("pure-cost stress", new and labeled): every order costs 5 rupees
  more. Intents, quantities, limits, buy and sale packets, exit decisions and
  non-fills are frozen from the base record. Each frozen intent is re-offered
  to a new ledger with the higher reserve. If it no longer fits, a
  feasibility receipt records REFUSED_HIGHER_RESERVE and that campaign is not
  funded. Nothing is resized.
- adaptive5 ("adaptive-fee stress"): the whole dispatch, including cue
  affordability, sizing and fee-sensitive exits, is regenerated with 5 rupees
  more per order. The archived EN553 "extra_fee" arm is this treatment.
  No monotonicity is required of its totals.

## 4. EN527 source and serialized fields

The generator is a port of sources49.structural for EN527: at each minute
13:00-14:59 not inside the previous episode's 120s, require five completed
index minutes and eleven for ATR, both with receipts at the edges and no
receipt gap above 5s. K = max(0.05, 0.25 x prior ten-minute ATR); the 0.05
floor is the archived numeric floor, not an option tick. The OTM pair
(nearest within four strikes, two-sided, one lot at or below the one-percent
ceiling and one-lot reserve within 10,000) is selected with strict reads at
the minute start. The first receipt in that minute whose previous receipt was
below threshold + 1e-9 beyond a range edge and which is more than K beyond it
(with no 5s gap) is the break. An unusable original-contract quote at the
break ends the episode without a cue. The limit is the one-percent ceiling of
that break quote. The plain retest is the FIRST later receipt with a newer
exchange stamp and a different index price whose signed distance from the
broken edge is <= 0, before break+120s and 15:00. It does not wait for a
reclaim. retest_bid and the simultaneous opposite controls are ported only
for parity and the EN554 secondary roster.

The old `boundary` field is unchanged: for retest it is the return price.
New immutable per-episode fields: episode ID, side, selection clock, strict
pair packet, range high/low/edge, ATR at break, K, prior and break packets,
break clock/exchange/price, realized displacement side x (break price -
edge), original token, original break limit and break quote packet, window
end, expiry, return packet/clock/exchange/price and return quote packet. K is
never reported as the realized displacement.

## 5. Required clarifications

**[C1] Secondary roster.** Before any new-date outcome, EN554 enumerates
every secondary by ID. Potential members: EN555-B (reclaim K), EN555-C (band
touch), EN557-B (tighter limit), EN557-C (first arrival only), EN558-ATM,
EN558-ITM1, EN559-C (adverse boundary), EN560-B (unproven deadline),
EN560-C (unproven and damaged), EN561-B (range projection), EN561-C (no
target), plus the retest_opposite control and the full-size and +5/order
(pure5 and adaptive5) secondaries. Membership is fixed by the November 17
activation/alias disposition from section 7, never by a money sign. EN554
primary stays unchanged plain EN527 + C0 at one lot, paired against the
first break under each arrival. Management secondaries use identical buys and
are never added to primary wallet profit.

**[C2] Direction control.** The exact simultaneous retest_opposite control
already emitted by sources49 (its own token, cue clock, ceiling and possible
non-fill) is an EN554 secondary, reported as plain retest minus opposite
beside plain retest minus first break. No opposite trade is rebuilt from
later prices and the contracts need not be identical. EN30 showed that a
cheaper second wave can still have no directional skill.

**[C3] Dated ATM.** EN558 rounds with the dated strike increment:
atm = round(spot / increment) x increment, using Python round as the
ancestor does (same tie behavior). No new rounding convention.

**[C4] Latch lifecycle.** After STALE_AT_CHECK discards a latched cue, a
later, distinct, otherwise-admissible cue may latch. The discarded cue is
never resurrected. The inherited refusal of a cue whose break precedes the
last confirmed sale or non-fill reset (cue.anchor < reset) stays, and cues
arriving while the account is occupied are not queued.

**[C5] Excursion scope.** EN556 labels only breaks emitted by this generator,
which already suppresses one break per minute and 120s after a break. The
count report says so; it does not enumerate every market crossing.

## 6. Family definitions

### EN555 return versus reclaim versus band touch
- A: the plain retest (section 4). Reference, not a new policy.
- B (EN555-B): after A's return receipt, the first later receipt, before
  break+120s and 15:00, with a newer exchange stamp than the return, a
  different index price from the return, and side x (price - edge) > K.
  Requires A.
- C (EN555-C): over post-break receipts that are distinct from the break
  (newer exchange stamp and different price, as in the ancestor retest
  filter), the first receipt with 0 <= side x (price - edge) <= K for which
  an earlier distinct post-break receipt had distance > K, before
  break+120s and 15:00. A return is not required. **[I]** The witness must be
  an earlier distinct state; an in-band receipt without that witness does not
  fire and does not block a later qualifying one. The count report also
  gives how often the first in-band receipt lacked the witness.
- Cue quote: original token at the state receipt, original break limit,
  anchor = break clock. An unusable quote means no cue for that episode.
- Same C0, fees, sizes, TTL. No duration or option-bid filter.

### EN556 canonical excursion
- Per side, one anchor: the earliest emitted break, with its five-minute
  high, low and midpoint. A later same-side emitted break keeps the anchor ID
  unless an intervening valid index receipt (after the anchor break, before
  the new break, finite positive price) had side x (price - midpoint) <= 0.
  Then the anchor is closed and the next same-side break starts a new one.
  Opposite sides are independent. State resets each session. Nothing after a
  break relabels it.
- Gate: map the accepted plain-retest books (base fee, one and full, both
  arrivals). **[I]** An actually funded campaign "merges" when an earlier
  admitted intent in the same book has the same excursion ID, so one-intent
  deduplication would remove a funded purchase. The monetary contrast opens
  only if each arrival has at least one such funded merge (in either size
  book). Looser sharing counts are reported separately and do not open it.
- If opened: the original generator with at most one admitted buy intent per
  excursion ID. A non-filled admitted intent consumes it. Refusals that are
  not admissions do not. If not opened: ALIAS_REUSE receipt, no score.
- Restart: the streaming tracker, serialized part way and restored, must
  reproduce the uninterrupted labels.

### EN557 limit and retry
- A: archived original break limit with 2s TTL (reference).
- B (EN557-B): limit = min(original break limit, one-percent ceiling of the
  original token's quote at the return receipt).
- C (EN557-C): original break limit, immediate-or-cancel on the first
  supported post-arrival packet only. **[I]** Supported means a valid receipt
  of the token with a non-empty ask, received at or after arrival, after the
  decision, with packet index after the cue packet, no later than arrival+2s
  and 15:14. If that one packet lacks full-quantity depth at or below the
  limit, it is a non-fill. **[I]** The non-fill keeps the ancestor reset at
  the TTL end, so later decision clocks are identical to A.
- Report break limit minus decision ask and decision ask minus fill VWAP.
  Separate common, cheaper-common, exclusive and non-filled episodes.
- Reset one-campaign cohort: every retest cue, one lot, fresh account, both
  arrivals, base fee, for A, B and C. The same cohort is built for EN555.

### EN558 contract route
- At the original selection clock (the minute start, strict reads, the same
  strictly-prior spot): ATM is offset 0 and ITM1 is offset minus one dated
  increment on the thesis side (CE strike = atm - side x increment). The
  exact strike token must be registered, have a strictly-prior two-sided
  quote with one lot at or below its ceiling and a one-lot reserve within
  10,000. The archived nearest OTM selection is unchanged.
- Each route freezes its own one-percent ceiling from its quote at the break
  receipt (usable required) and cues from its quote at the same retest
  receipt (usable required). Episodes are the original generator episodes
  with an original break quote and a retest.
- Report route availability, affordability, ceiling headroom (limit minus
  decision ask), per-lot premium at risk and one-lot/full aliases. A route
  with no affordable supported lot in any episode stops before money.
- Cohort: same episodes, one lot, fresh account, both arrivals. Whole books:
  one and full.

### EN559 source-specific invalidation
- Level C: calls min(edge - K, return price); puts max(edge + K, return
  price). Never tighter than the archived return boundary and not breached at
  the return observation. No trailing.
- Exit C: the EN541 confirmed rule applied to this level: two distinct
  adverse index receipts at least 1s apart (newer exchange stamp and changed
  price), strictly beyond the level, with current full-position sellable value
  below its value on the entry packet; a non-adverse or non-finite receipt, or
  a missing sale value, resets the pending state. C0 stop, target, time and
  flat remain.
- B is the archived EN541 confirmed return-price exit on EN527 and is reused
  exactly, not re-priced. The pre-money count lists old confirmed exits whose
  trigger receipt was adverse to the return price but not to level C.

### EN560 unproven-thesis deadline
- Check clock = break clock + 120s. If check <= fill receipt:
  DEADLINE_NOT_APPLICABLE and C0. If C0 decides before the check:
  EXITED_BEFORE_CHECK.
- Reclaimed is the EN555-B definition applied through the check: a receipt
  after the return and received at or before the check (break + 120s) with a
  newer exchange stamp than the return, a different price and distance > K.
  RECLAIMED keeps C0.
- **[I]** "Missing fresh index" means no valid index receipt within the 2s
  exchange age at the check, or a receipt gap above 5s between the return
  and the check (the study gap rule). Either gives UNKNOWN_NO_DECISION and
  C0.
- B (EN560-B): otherwise request exit at the check clock.
- C (EN560-C): as B, only if the full-position sellable value on the
  latest fresh token quote at the check is below the entry-packet value; a
  missing value is UNKNOWN_NO_DECISION.
- **[I]** The decision uses state as of the check; the sale uses only packets
  received after the check plus delay. The -35 percent stop, +50 percent
  target, 480s and flat rules stay. EN560-B and EN555-B test one reclaim
  premise; they are not two confirmations.

### EN561 range target
- Level = edge + side x (range high - range low), fixed at break.
- B (EN561-B): C0 without the +50 percent target, plus a request at the first
  post-fill index receipt that crosses the level. **[I]** A crossing is a
  post-fill receipt with side x (price - level) >= 0 whose preceding valid
  index receipt (which may precede the fill) was below the level. So a level
  reached before entry needs a new crossing and no earlier gain is booked.
- C (EN561-C): C0 without any profit target.
- Both keep the -35 percent stop, 480s and flat rules. Only A, B and C.

### EN562 retained state at 1s and 10s
- A: event-driven plain retest (reference). B: 1s decision schedule, phases
  0.0 and 0.5s. C: 10s schedule, integer phases 0-9. Check times are
  phase + n x period in exchange-day seconds. Only entry submission is
  scheduled. Exit monitoring stays event-driven in all arms, which is a
  disclosed optimism for the polled arms.
- Source state is the unchanged generator over all received packets in order.
  When a cue arrives while the account is flat, outside cooldown (cue clock >=
  ready, anchor >= reset) and under six intents, and no cue is latched, it is
  latched for the first check at or after its receipt. Packets received at
  or before a check are ingested before it. Other cues arriving while one is
  latched are SHADOWED_BY_LATCH. They are not queued.
- At the check: at or after 15:00 gives AFTER_ENTRY_WINDOW; check >= break
  + 120s gives EXPIRED_AT_CHECK; no usable original-token quote at the check
  gives STALE_AT_CHECK. Otherwise ordinary admission on the check-time quote
  with the original limit (an ask above the limit is
  ABOVE_CEILING_AT_CHECK), decision clock = check, cue packet = check-time
  packet. The cue fires even if the index has moved back outside. [C4]
  applies. No new index confirmation and no raised limit.
- Report median and worst of the ten 10s phases, and of both 1s phases, per
  arrival, size and fee treatment. Never report a best phase as a candidate.
  Count misses from monitoring (expired, stale, above ceiling, shadowed)
  separately from arrival non-fills.
- Synthetic harness before any exposed replay: known break/return paths
  through the real generator, endpoint-only polling comparison, stale gaps,
  coalescing, occupied-state arrivals, anchor reset, expiry, the 15:00
  boundary, restart from a serialized state, phase shifts, and funded,
  limit non-fill and unresolved-exit dispatch.

### EN563 collision ledger (count only)
- Cues: the exact accepted P21 November 17 intent (feasibility45 p21_clock,
  one-lot, no adds) and the plain EN527 retest cues. Source tags, decision,
  arrival, TTL, 120s episode expiry, and the reservation each would claim.
- State at each P21 cue comes from the accepted retest books: admitted intent
  count, open or pending campaign, cooldown, free cash and remaining room,
  and the P21 one-lot reserve. Shared six-intent cap, first causal cue, tie
  to P21, one position. No per-source quota, no combined P&L, no priority
  optimizer.
- Integration stays SUPPORT_BLOCKED until at least two independently eligible
  new Q dates with funded retests and a frozen P21 adapter on the same lane.

### EN554 registration
Registration document only: primary, estimand, secondary roster [C1][C2],
adapter inputs and an eligibility/omission ledger built from committed
metadata. A reserved next chronological date is RESERVED_AWAIT_OWNER and the
batch stops there. No reserved or new-date outcome is read.

## 7. Gates before money

- Entry arm fingerprint: (episode, cue clock, token, cue packet, limit) of
  every generator cue, under base and adaptive fees. ALIAS_REUSE if equal to
  A or to another listed arm. For EN557-C the fingerprint is the fill rule:
  ALIAS_REUSE only if, for every admitted intent in the accepted retest books
  (base and adaptive fee, both sizes and arrivals), the first supported
  packet gives the same fill packet or non-fill as the 2s TTL rule. By
  induction the whole books would then be identical.
- INACTIVE: no cue with one-lot supported arrival in either arrival scenario.
- UNSUPPORTED: required inputs absent (for a route, no affordable supported
  lot in any episode).
- Exit arms: decision-only dry run (decided clock and reason, no sale
  pricing) on the frozen purchases of the accepted retest books (base and
  adaptive, both sizes and arrivals). ALIAS_REUSE if equal to C0 on every
  purchase (the arm never acts), to the archived EN541 confirmed-boundary
  decisions (EN559-C), or to the family's other arm. EN560 is inactive if
  every funded purchase reclaimed, exited before the check or was not
  applicable.
- EN562 opens after the synthetic harness passes. All twelve phases are
  separate registered policies even if some alias.
- EN556 opens per section 6.
- Budget: at most 24 new policies plus the reference, 12 records each, at
  most 300 whole-book records. Paired cohorts are indexed separately.

## 8. Reporting

Each record: admitted intents, funded, non-fills, refusals by reason,
unresolved lots, realized net, gross premium flow, fees, peak reserved risk,
supported drawdown and unknown marks, campaign list, largest campaign and net
without it. Against the reference: identical-purchase joins, same-episode
same-token equal-unit joins with entry price differences, exclusive fills,
whole-book delta. Exit arms also report paired identical purchases with
recoveries cut and losses saved, kept separate from whole books.

Direction diagnostic (not money, registered here so that entry contrasts test
direction as well as price): signed index move side x (S(t) - S(decision)) in
points at decision+60s, decision+480s (capped at 15:13) and at the C0 exit
decision, using the latest fresh index receipt; unknown stays unknown. It is
reported for funded entries of every entry arm, the first break and the
archived retest_opposite control (signed to its own side).

## 9. Corrections

A demonstrated defect after scoring starts gets a new versioned freeze and a
re-run; the rejected output is preserved. Nothing is retuned, and no
threshold, window, level or limit is searched.
