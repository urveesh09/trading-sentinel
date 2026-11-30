## Update: EN626/EN631/EN632 pilot on stored one-second rows (2026-11-30, Dev only, not validated)

[Pilot](../../research/simulation/2026-11-30-expiry-en630/EN626P.md) (owner instruction; corrects "not run" below): only 11 of 121 SENSEX CROSS signals have one-second rows. 3-second delay cost 41 ticks on average (middle value 5, three large jumps), above the plan's 40-tick cap but too few for a verdict; quick exits worse; a waiting order filled 9 and missed 2 winners. The 11 made Rs 4,996 of CROSS's Rs 5,763. No verdict, no forward arm.

## EN622-EN635 tested (2026-11-30, Dev only, not validated)

[Report](../../research/simulation/2026-11-30-expiry-en630/REPORT.md) and [checkpoint](../../research/simulation/2026-11-30-expiry-en630/CHECKPOINT.md). No entry confirmed. EN625 opened the 42 older SENSEX expiries once: SUPPORT_BLOCKED (21 CROSS signals; older futures too thinly traded), and what there was lost (chosen -Rs 9,103; index -39 points). EN623 and EN627 fail; EN630 in the money weak on past dates and no verdict on older ones; quick-exit finding did not repeat; EN626/631/632 not run (no one-second data); EN624 not opened; EN629 stays closed. EN628/EN635 registered at `7649e018` with zero observations, all arms control-only; the owner exports TR01 within 35 days of each expiry; the recording tool is not built. No download, nothing pushed or live, Production not edited.

## Latest tester handoff: EN618-EN621 session 2 (2026-11-30, Dev only, not validated)

[Report](../../research/simulation/2026-11-30-expiry-en618/REPORT.md) and
[checkpoint](../../research/simulation/2026-11-30-expiry-en618/CHECKPOINT.md).
EN618: NIFTY CROSS with no price limit fails (-Rs 9,505 at 6 ticks, -Rs 4,972
at 1 tick; direction edge Rs 18 against a Rs 92 cost). EN619: the any-strike,
two-way lattice's added trades lose on both indices (NIFTY -Rs 20,560, SENSEX
-Rs 17,010 at the marks) and add only 1 and 3 afternoons. EN620/EN621 money
stays closed. SENSEX CROSS is unchanged; EN625 test (g) and EN629 do not open.
Separate raw-row rebuilds: 0 mismatches. Next: session 3 (EN626 A, EN627,
EN622). Nothing live, pushed or deployed.

## Latest tester handoff: EN615-EN617 session 1 (2026-11-29, Dev only, not validated)

[Report](../../research/simulation/2026-11-29-expiry-en615/REPORT.md) and
[checkpoint](../../research/simulation/2026-11-29-expiry-en615/CHECKPOINT.md).
EN615: only SENSEX CROSS has direction edge above cost (+122 vs 40 at 1 tick)
and beats random timing. EN616: marks stay NIFTY 6 / SENSEX 20 ticks. EN617:
2019-22 B opened once; NIFTY strike crossing not shown (index-only claim
closed), day direction at 14:30 not shown (p 0.08, low power). The owner chose
the 09:15-15:29 reading of the stamp test before any 2019-22 price. EN620/EN621
money stays closed. Next: session 2, EN618 and EN619. The owner waived the
validator for this session. Nothing live, pushed or deployed.

## Prompt-fill re-test (2026-11-29, Dev only): no arm passes, validator PASS

[Results](../../research/simulation/2026-11-29-expiry-sensex-open/REPORT.md).
Bought and sold at the open of the minute starting at the decision. At 20 ticks
SENSEX CROSS is positive in total and in both years but -Rs 684 without its two
best days. Which trades carry its profit depends on the after-the-fact split, so
no cause is claimed. E03.2 and P21 lose; their earlier positive NIFTY books
depended on the 60 s delay. Default trade-bar fills are one bar late: count
`proxy_open - decision`. One-second rows (11 cues) show 20 ticks is not a safe
upper bound; whether the decision-minute open was obtainable is open. Not live.

## Latest tester handoff: EN604–EN614 completed (validator not run)

[Report](../../research/simulation/2026-11-29-expiry-en604/REPORT.md) and [checkpoint](../../research/simulation/2026-11-29-expiry-en604/CHECKPOINT.md). No successor
qualifies. SENSEX CROSS activity is limited by its in-source Rs 1,250 cap;
the 84 added trades earn +Rs 7,428 with next-open fills and lose Rs 6,567
when never buying below the signal price. NIFTY two-phase entries and the
EN614 veto are rejected; EN611 is an alias of E03; EN610 has zero
observations; EN612/613 were not opened. EN604's first isolation check was
vacuous and was replaced. Money and cues were rebuilt by a second
implementation; there is no external validator verdict. Next: owner's choice,
recommended executable SENSEX buy-price evidence. The planning sections below
are superseded for results.

## Latest planner handoff: EN604–EN613 paid entry coverage (not scored)

[Proposal](../../research/simulation/2026-11-29-expiry-en604-plan/PROPOSAL.md)
and [checkpoint](../../research/simulation/2026-11-29-expiry-en604-plan/CHECKPOINT.md).
After tester162fb5f0: bounded cache/reference audit first, causal as-of
phase agreement and paid controls, separate SENSEX CROSS source-cap test,
locked prospective midday observation and an E03-only native complement.
Shared funding/continuous cash studies require a surviving auxiliary.
Expiry days only, NIFTY/SENSEX separate; current parents/forward freeze and
Gold/non-expiry F&O unchanged. Ten proposed, unimplemented/unscored slots.
Owner waived external plan validation. Source/receipt and planning checks
only; no raw tape, new score, acquisition/export, push or deployment.

## Latest tester handoff: EN594–EN603 delivered (no validator, owner waived)

[Report](../../research/simulation/2026-11-29-expiry-en594/REPORT.md) and [checkpoint](../../research/simulation/2026-11-29-expiry-en594/CHECKPOINT.md). NIFTY E03.2
silence starts in the signal rule, not in contract choice or money. Setups
depend heavily on minute boundaries (EN597). The morning clone (EN598) is a
fragile lead carried by 12 trades in 2026 12:00–13:00; 2024–25 lost. Staged
trend memory (EN599) rejected. SENSEX CROSS holds a Rs 1,250 limit inside the
signal; EN166 history argues against removing it on counts. EN600 and EN602
not opened; EN603 synthetic: parent-first does not preserve parent purchases.
An id-keyed research cache can pass signals between dates. Dev only; nothing
pushed or deployed. The next step is the owner's.

## Latest planner handoff: EN594–EN603 investigate inactivity before more entries

[Proposal](../../research/simulation/2026-11-29-expiry-en594-plan/PROPOSAL.md)
and [checkpoint](../../research/simulation/2026-11-29-expiry-en594-plan/CHECKPOINT.md).
Ten proposed, unimplemented/unscored families after delivery3455c994. The
13:00–15:00 EN585 funnel is not a full-day diagnostic. First map the full
session, simultaneous source predicates, archived-output reconstruction and
feature clocks. Then conditionally test explicitly retimed E03 and certified
trend/pullback states, real expression, paid coverage and parent preservation.
Keep source families, Q/S/M, budget and seal boundaries distinct. Prior
owner plan-review waiver retained; no external review claimed. No market
score, acquisition, push, deployment or Production change.

# Verified navigation checkpoint — 2026-11-29

## Latest tester handoff: EN584–EN593 executed where supported

Read the [report](../../research/simulation/2026-11-29-expiry-en584/REPORT.md)
and [reproduction checkpoint](../../research/simulation/2026-11-29-expiry-en584/CHECKPOINT.md).
The shared engine protects the 52 C1 dates and reserved sessions. EN584
compared E03.2 and P21 source outputs on 76 exposed NIFTY dates with equal
expression and found an E03.2 lead that remains negative in 2026 and ex
best two. EN585 traced 16,680 clocks and found mainly absent theses.
EN586 EARLY-only improved combined P21, remained negative in 2026 and
showed concentration. EN587–592 ended at their gates. EN593 did not open
an integration book. The offline forward registration is committed and
empty. The owner waived external result validation. No acquisition, live
change, push, or deployment. The earlier EN582 direction closure still applies.


## Latest tester handoff: EN582 SENSEX direction is SIGN_ONLY; the S1 line is closed for this round

This supersedes the "next run" in the planner handoff below. Read the
[checkpoint](../../research/simulation/2026-11-29-expiry-en582/CHECKPOINT.md),
then [SENSEX.md](../../research/simulation/2026-11-29-expiry-en582/SENSEX.md).
All three data gates passed. On 57 SENSEX cue dates T was +0.047, p .361, -0.003
without the two largest dates and T_pb +0.058; exact paise reads the same. This
is not SENSEX_PASS, so under A1 EN576-EN581, the EN582 money stage and EN583 are
NOT_OPENED, no S1 order is priced and C1 stays sealed. It is not a falsification
or a money result. family-validator (claude-opus-5-5, medium) returned
[PASS](../../research/simulation/2026-11-29-expiry-en582/VALIDATION.md).

## Planner handoff: Amendment A1, SENSEX direction before any S1 pricing

This governs order and gates for EN576–EN583. Read
[amendment A1](../../research/simulation/2026-11-29-expiry-en582-gate/README.md):
REVIEW_RESOLUTION.md (conditions B1, B2), then AMENDMENT-A1-R2.md, then the
EN574 plan for everything unchanged. **Next run: EN582's SENSEX direction stage
alone**, with a fresh tester, then validator, then stop. No order is priced. Only
a pass of the four-part rule under both tie readings opens batch J, after an
engine safeguard for the sealed dates. A scored miss closes EN576–EN583 for this
round. All eight verdicts are PROCEED_PILOT after two read-only rounds. No SENSEX
probe or forward move has been computed for S1. The open questions in the Batch I
checkpoint are answered in REVIEW_RESOLUTION.md. No successor, push or
deployment.

## Latest tester handoff: EN574 and EN575 tested and validated (PASS)

Batch I is closed (2026-11-29). family-validator (claude-opus-5-5, medium)
returned PASS for both; its open questions are in the checkpoint. Read the
[checkpoint](../../research/simulation/2026-11-28-expiry-en574/CHECKPOINT.md)
first. [EN574](../../research/simulation/2026-11-28-expiry-en574/BRIDGE.md)
passes every blocking check. It is infrastructure: an opt-in parity underlying
in the shared engine. [EN575](../../research/simulation/2026-11-28-expiry-en574/TRANSFER.md)
is **SIGN_ONLY and the transfer is not established**: on T1, T +0.205 against
Day 0's +0.453, placebo p .177, -0.004 without the two largest dates, T_pb
+0.151. No order was priced and there is no successor. T1 outcomes are now
exposed for this direction question. C1 stays sealed; one disclosed copy-only
slip is in the checkpoint. EN576-EN583 are not started.

## Earlier planner handoff: EN574–EN583 (order and gates amended by A1 above)

EN564–573 were implemented and delivered after the snapshot below was written
([report](../../research/simulation/2026-11-28-expiry-en564/REPORT.md),
dae7684b). Every broad-date continuation arm lost, and no successor qualified.
The [EN574–583 plan](../../research/simulation/2026-11-28-expiry-en574-plan/README.md)
(base f956ea8a) is governed by REVIEW_RESOLUTION.md, including binding conditions
C1–C5, and PROPOSAL-R2.md. All ten families are PROCEED_PILOT after two
read-only rounds by the claude2 family-verifier. R1 had left EN583 REVISE.
On the 42 scored 2026 expiries the retest direction more often reverted (43.7%
continuation at 480s), mainly after failed counter-day probes. Candidate S1,
the day-direction leg at that return on a put–call-parity underlying, is mined
from those dates and is not a result. It can be tested on 52 rule-unseen
2024–25 NIFTY expiries (T1). 52 more (C1) stay sealed: open them only through
EN583's triggers, and at most once. Batch I (EN574, then EN575) is next. No new
policy was priced, and there is no successor, push or deployment.

## Previous planner handoff: five carries + EN564–EN573

[Reviewed fifteen-slot plan](../../research/simulation/2026-11-28-expiry-en564-plan/README.md)
supersedes the old planning-only snapshot below. Base b8b523ad. EN554–EN563 was
implemented/scored in its supported stages, but **no old family-validator
verdict is claimed**; current EN554 CHECKPOINT/controller checks govern.
Carry EN554,555,561,562,563 unchanged (saved prior review reused), with remaining
old validation work explicit. Ten new shared-engine families EN564–573 received
actual Claude Opus5.5 high review: nine limited pilots; EN570 money data-blocked.
Read PROPOSAL-R2 + REVIEW_RESOLUTION, especially C1 cohort clocks and C2 event
alias count. Metadata confirms151/127 S-date presence, not eligibility; two
reserved dates stay closed.27 shared tests,24-book parity and old delivery
manifest rechecked. No new policy score, acquisition, export, runtime change,
push, deploy or Production change. This is planning evidence, not a successor.

Read current AGENTS.md and the four root guides before trusting this snapshot.
Changes go to `C:/Users/Urveesh/Desktop/trading-sentinel`; Production at
`C:/Users/Urveesh/Desktop/Production_Trading-sentinel` is not an experiment folder.

## Claude-reviewed proposal EN554–EN563

[Current plan and final review](../../research/simulation/2026-11-28-expiry-en554-plan/README.md)
follow delivery4653b3e3. Read PROPOSAL-R2.md plus REVIEW_RESOLUTION.md; both
original Claude reviews remain preserved. Claude Opus5.5 high, read-only on
claude2 in one persistent session, resolved the hard R1 design issues.
EN555–EN562 may proceed as bounded pilots with count-only gates. EN554's
new-Q monetary replication is DATA_BLOCKED and EN563 integration SUPPORT_BLOCKED;
their registration/collision diagnostics are the supported stages. No new
strategy has been implemented or scored.101 ancestor tests,5,664 modeled
orders and144 retest witness checks passed again. No outcome access, source
acquisition, push, deployment or Production change. Do not allocate EN564+
without first checking intervening work and the current proposal identities.

## Latest ten-family received-depth delivery

The [results](../../research/simulation/2026-11-28-expiry-en553/REPORT.md)
and [checkpoint](../../research/simulation/2026-11-28-expiry-en553/CHECKPOINT.md)
close the ten-family study from 12922aa4. Ten local family commits preserve all
scores and inactive arms. November 17 NIFTY is the sole exposed receipt date.
EN527 plain retest gained at both modeled delays, both sizes and +₹5/order.
EN541's confirmed boundary exit helped EN524 re-entry but reduced plain
retest gains. No supported general trailing or watchlist improvement.
The 95 predecessor and six new mechanics tests pass; 5,664 order rows
reconcile. Keep the two mechanism leads distinct and the reserved days
unopened. No successor, push or deployment.

## Historical proposal after delivery0e3cd1fb

[Review and next-ten plan](../../research/simulation/2026-11-28-expiry-next-ten/README.md):
seven priority and two partial questions resume their old IDs; only EN553
(rolling causal event watchlist) is new. This supersedes an assumption that all
37 slots failed:23 were conditional, including9 explicitly priority-deferred.
The accepted95 tests, financial verifier and delivery manifest pass again.
Only exposed-date count/metadata diagnostics were added; no new money score.
Full family-verifier review and executable implementation freeze remain next.
Owner budget and reserved cohorts are unchanged. Do not allocate EN554+ until
checking for intervening work.

## Accepted EN516–552 execution

The current [delivery](../../research/simulation/2026-11-28-expiry-en516/REPORT.md)
and [checkpoint](../../research/simulation/2026-11-28-expiry-en516/CHECKPOINT.md)
contain fourteen actual tested-family commits and the bound disposition of
every proposal slot. The persistent [family tester playbook](TESTING_PLAYBOOK.md)
is installed for GPT-6.2 Sol high. Configuration and mechanics are verified.

Timestamp-only sustained bids appeared profitable on the single exposed Q
expiry. Requiring a changed book reversed that result in both scenarios.
Literal first-dip and no-pullback challengers also lost.
No matched stop pilot activated. Shared-session budget now reaches actual
P21 initial, late and add consumers on the 109/63 minute-date panels. Full
NIFTY has no extra ordinary funded dates and materially higher 2026 losses.
Larger SENSEX results still come from six funded dates. Native P21,
qualified successor, reserved cohorts and Production status retain their
explicit boundaries. The proposed round below is background as of its
pre-execution freeze.

## Pre-execution research snapshot

Latest accepted scored research is [EN501–515](../../research/simulation/2026-11-27-expiry-en501/REPORT.md),
delivery `e43e83d9`. Only EN501, EN502, EN503 and EN505 reached supported testing;
other dispositions are not losing trading experiments. No successor qualified.
Do not convert a proposed or data-blocked family into a completed negative test.

Next proposal: [EN516–545](../../research/simulation/2026-11-27-expiry-en516-plan/README.md),
with [inactivity/clock diagnosis](../../research/simulation/2026-11-27-expiry-en516-plan/DIAGNOSIS46.md).
The later [budget amendment](../../research/simulation/2026-11-28-expiry-budget-amendment/README.md)
at local commit `3c6da18f` overrides candidate capital restrictions and adds
EN546–552. Its `families47.json` is the effective proposed registry:
**37 families / 111 maximum primary contrasts**, conditional rather than a
requirement to score all cells. No EN516–552 strategy has been scored here.
Fourteen allocation/elapsed-clock contract tests passed. Helpers are research
scaffolding, not integrated P21 or live trading behavior.

The seven additions test shared-session allocation, end-to-end cap propagation,
newly affordable instruments, causal decision speed, fast risk/trail decisions,
same-evidence resolution comparisons, and attribution before integration.
Their rules and no-go conditions are in ADDITIONAL_FAMILIES47.md beside README.

## Owner risk contract, not inherited ticket conservatism

Starting own-cash wallet: ₹30,000. Maximum all-in session loss: ₹10,000 shared
across initials, additions and sources. Candidate policies have no arbitrary
₹2,500 ticket cap, max-three-lot sizing clamp, one-third-free-cash clamp, or
permanent ₹22,000/₹20,000 lifetime floor. Whole lots, available cash, premium,
bounded fees and supported capacity remain real constraints. Legacy controls
keep their archived settings and names. Read AMENDMENT47.md for principal
release, loss accounting and 50% session-boundary profit sweep. A larger wallet
does not manufacture a thesis or prove a larger optimal bet.

## Evidence tiers and actual support

Retained Dev snapshot hashes and aggregate coverage were checked in
[inventory47.json](../../research/simulation/2026-11-28-expiry-budget-amendment/inventory47.json).
Six request-complete **S trade-second** expiry cases: NIFTY Nov 3, 9, 17, 23;
SENSEX Nov 5, 19. Partial: NIFTY Oct 27 and SENSEX Nov 12. SENSEX Nov 23 options
in one archive expire Nov 26: not a same-day expiry case. Older Nov 9 partial
and newer request-complete snapshots are distinct preserved evidence.

Request completion is not gap-free seconds, complete contract choice, full
hold/exit tail, receipt latency or depth. S can test causal timing under stated
execution bounds. **Q received-depth** support in the accepted executable
comparison is one Nov 17 expiry, not all S cases. Inventory the actual input
for each new question. Nov 19/23 outcomes were reserved by older loaders;
metadata verification did not open their outcomes this turn. Verify exposure
before claiming any date is a fresh holdout.

## Keep the references distinct

Exact deployed E03.2, research P21, B and L differ. See INHERITANCE.md and exact
code/config bindings, not marketing names. Latest common-calendar dated-charge
proxy: NIFTY P21 ₹4,858.48 ordinary / ₹4,686.89 adverse on 109 dates; without
its best date both negative. SENSEX P21 ₹11,586.33 / ₹16,859.82 with only six
funded dates per arm. Historical broker tariffs and volume units are not
verified broker cash. No majority-expiry income claim follows.

Production checkout inspected previously was `55b5e942`; this is not a claim
about today's running image or current uptime. These changes did not inspect
or alter runtime. Nothing in this checkpoint was pushed or deployed.

## Updating this checkpoint

After an accepted study, record its exact commit, manifests, supported/blocked
stages, source identities, corrected claims and next actionable plan. Keep
older artifacts immutable. Update the root guides/active plan using the repo
ritual; never overwrite other agents' unsaved guide tails. Check drift before
allocating EN numbers. Definitions may stay installed while these shared
documents evolve; any definition change needs byte/hash reconciliation.
