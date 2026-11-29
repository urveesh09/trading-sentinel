# Amendment A1 to EN574–EN583: test SENSEX direction before pricing any trade

Date 2026-11-29. Author: Claude family-planner (claude2). Base Dev HEAD
5c9e247f. Amends `../2026-11-28-expiry-en574-plan/PROPOSAL-R2.md` and its
`REVIEW_RESOLUTION.md`; neither file is edited. They still govern everything
not changed here. Where they differ on order or gates, this amendment governs.

Written **after** EN575 was scored and **before** any SENSEX probe or forward
move was computed for S1 and before any S1 order was priced. Every change below
adds a condition, delays a stage or adds disclosure. None opens a stage earlier,
loosens a bar or changes a tested rule.

## 1. Why

EN575 ([TRANSFER.md](../2026-11-28-expiry-en574/TRANSFER.md), validator PASS) is
SIGN_ONLY. On the 41 T1 dates with a cue: T +0.205 (Day 0 +0.453), placebo
p .177, -0.004 without the two largest dates, T_pb +0.151. In the predeclared
periods, T is +0.604 before 2024-11-20, -0.042 from then to 2025-08-31 and
+0.008 from 2025-09-01. From 2024-11-20 on, the 26 cue dates average -0.025
(median -0.033; this pooled cut is post hoc and decides nothing).

R2 still opens pricing, because T > 0. It also has a gap I should have closed:
EN583's T1 triggers (ii) and (iii) have no concentration condition. One lucky
T1 date could satisfy them and spend the sealed cohort C1.

SENSEX (SX, 63 exposed expiries, 22 in 2025 and 41 in 2026) is the cheapest new
evidence on the premise:

* S1 has never been computed there. EN574 loaded SX tapes only for the
  availability census, which builds U but computed no probe, day direction or
  forward move. EN564–573 were count-only on SENSEX; the 480 s index diagnostic
  is written only inside a priced book
  (`../2026-11-28-expiry-en564/study.py:260-283`).
  Earlier SENSEX research makes the dates calendar-exposed, the same
  "rule-unseen, calendar-exposed" standing as T1.
* No SX date is a calendar day in D0, T1, C1 or the unused 2026 NIFTY dates
  (`gate-power.json`), so scoring it cannot reveal a sealed day.
* U coverage is better than T1: median 99.8% against 90.0%, 57 of 63 dates at
  least 80% against 36 of 52 (`../2026-11-28-expiry-en574/BRIDGE.md`).
* It needs no order, null replay or engine change.

It is not an independent market, and 41 of its dates come from 2026, the period
that produced the rule (alternate days, not the same days). A pass could reflect
2026 conditions that never held in 2024–25.

## 2. Changes

### G1. Order: EN582 direction stage next, alone

EN582 is already open (EN575 T > 0). The next tester run is its direction stage
only, then family-validator, then stop. **No order is priced in that run.**

Contract, unchanged from R2 sections 4.2–4.5 and EN575's frozen estimand:
counter-day returns, y at 480 s on the SENSEX one-minute index, same-date
every-minute null, per-date upper-median setup ATR, T, the circular-shift
placebo (10,000 draws, `random.Random(20261128)`), the quintile trailing-move
T_pb, EN575's predeclared secondaries (periods that hold no SX date are reported
empty) and the parity-versus-cash check after the freeze. One more predeclared
secondary: T and T_pb for 2025 and for 2026 separately.

Sequence: SENSEX stamp test (a) of the R2 resolution (the 8 SX dates with a
one-second index) → scorer and separately written recomputation → committed
freeze → count gate (at least 30 SX dates with a counter-day cue, else
UNDERPOWERED) → stamp test (b) per calendar year → score once → recomputation →
report → validator. A failed stamp test blocks the score.

### G2. Gate: nothing is priced unless SENSEX passes the frozen four-part rule

SENSEX_PASS means EN575's TRANSFERRED rule applied to SX: **T > 0, placebo
p <= .05, T without its two largest dates > 0 and T_pb > 0.** It must hold under
the frozen IEEE arithmetic **and** under exact paise (G4).

* Without SENSEX_PASS (FALSIFIED, PULLBACK_ONLY, SIGN_ONLY, UNDERPOWERED, a
  failed stamp test or an arithmetic disagreement), the S1 line closes for this
  round. EN576–EN581, the EN582 money stage and EN583 are NOT_OPENED. No S1
  order is priced. C1 stays sealed; R2 condition C4 still allows at most one
  later registration. A closed family is not a losing result, and UNDERPOWERED
  or SIGN_ONLY is not a falsification.
* With SENSEX_PASS, batch J (EN576, EN577, EN581) opens as registered. EN582's
  money stage may then run under its R2 conditions. K, L and M keep their R2
  gates plus G3 and G7.
* No pooling of T1 with SX for any gate or claim. No side, year, period,
  coverage or paid-population subset can pass the gate or rescue it.
* SENSEX_PASS does not change EN575's label: transfer to 2024–25 NIFTY remains
  not established. It does not replace EN583.

### G3. Two more conditions on the sealed cohort

1. EN583 triggers (ii) and (iii) also require the .25 s T1 net **without its two
   best dates > 0**, under base and under NBLP. R2 required this only on C1, as
   pass criterion (c).
2. C1 is opened only with the owner's explicit approval, given after seeing the
   SENSEX, T1 direction and T1 money results. The request states whether SENSEX
   support survives in 2025 alone. If its 2025 T <= 0, it says that support
   comes from 2026 and that prospective expiries are the better next test. This
   is information for the owner, not a new numeric gate.

All R2 triggers still apply. Approval cannot override a failed trigger.

### G4. Exact ties: a defect in the planner's derivation

R2 section 4.3 defines the return as the first changed value with
`s·(U − edge) <= 0`, equality included. The planner's derivation computed
U in binary floating point (`derivation_diagnostics.py:339`), so some prices
exactly on the edge compare as beyond it. EN574 found 7 such first returns on D0
(3 counter-day), each 2–52 s earlier in exact paise; break direction and day
class are unchanged ([BRIDGE.md](../2026-11-28-expiry-en574/BRIDGE.md)). The
planner and both reviews missed it.

* This line keeps the frozen IEEE reading as primary: it is the witness EN574
  reproduced. Exact paise is reported beside it everywhere. On T1 both give
  T +0.205 (p .177 and .176).
* The SENSEX gate needs both (G2). If money stages open, report both for S1; a
  C1 pass requires its direction criterion under both.
* Any new registration uses integer paise and regenerates its witness.

### G5. The copied sealed date stays, with disclosure

`sessions574.py:113-118` repeated the copy for NIFTY 2024-01-11, a C1 date, under
the default EXPOSED label, hashed it, compared it and deleted it. Rows moved
inside SQLite and only per-kind row counts were read back
(`../expiry_replay/bar_snapshot.py:51-93`); the same session had read that
date's counts and first and last clocks. No U, probe or move was built, as far
as the code and the tester's account show. The date stays in C1, because
removing it would change a frozen cohort after the fact. Any C1 report discloses
this and also shows the result without that date. The 52-date result is primary.

### G6. Seal safeguard before C1 is touched again

Before any rebuild of a C1 snapshot and before an EN583 freeze: the snapshot
copy and the session loader must themselves refuse a date on the committed C1
list unless the prospective flag is given, whatever exposure the caller
declares; and a new version of the build script moves the repeat-copy key to a
T1 date. The frozen script stays for its register receipt. This is a separate
`engine:` commit with all legacy gates rerun. The SENSEX direction run does not
need it, because SX snapshots already exist and verify.

### G7. Stop after a failed or unsupported paid test

If EN576 is falsified or UNDERPOWERED, EN577–EN581, the EN582 money stage and
EN583 are NOT_OPENED. R2 already keeps C1 sealed in that case, so what remains
would be diagnostics. EN577's carry arm, a separate lead, waits for its own
registration.

## 3. What the gate costs

`gate_power.py` → `gate-power.json`: how often the four-part rule passes when
per-date values with the Day-0 or the T1 spread are resampled around a stated
true effect. A t test stands in for the placebo, so these are approximations.

| True effect | SENSEX, about 57 cue dates (Day-0 / T1 spread) | C1 direction part alone, about 41 (Day-0 / T1 spread) |
|---|---|---|
| none | 5% / 5% | 5% / 5% |
| T1 estimate, .205 | 52% / 25% | 42% / 21% |
| half Day-0, .227 | 59% / 28% | 48% / 24% |
| full Day-0, .453 | 99% / 69% | 94% / 58% |

* The SX cue-date count is unknown until its count gate; 57 is the number of SX
  dates with at least 80% coverage.
* **A real but weak effect can easily fail this gate.** It is also a second
  independent hurdle: at the T1 estimate, passing both SENSEX and the C1
  direction part happens about 5–22% of the time, against 21–42% for C1 alone.
  This assumes independent samples and ignores C1's money conditions.
* In exchange, with no effect the chance of passing both falls from about 5% to
  about 0.25%, a failed SENSEX read costs no pricing work and no sealed day,
  and an effect too weak for this test had a smaller chance still on C1's fewer
  dates.
* With the t stand-in, passing p <= .05 already implies the without-two
  condition at these sample sizes. The circular-shift placebo does not
  guarantee that, so the condition stays.

Alternatives not chosen: pricing T1 now reuses the dates that gave the weak
direction read and adds no new evidence on the premise; stopping outright leaves
a cheap untouched test unused; a looser sign-only gate would be a new threshold
chosen after seeing T1.

## 4. Unchanged

All other rules in R2 and its resolution (C1–C5), the cohorts, the S1 rule, the
account and fee contract, and EN575's label. Reserved NIFTY 2026-11-23, SENSEX
2026-11-19 and unknown-exposure dates stay closed. No acquisition, export, live
book, setting, migration, push, deployment or Production access. Nothing here
is a profit claim or a qualified successor.

## 5. Review request

Independent family-verifier reconsideration. In particular: is every change
tightening only; is the SENSEX direction stage the right next step and its gate
sound, too strict or too weak given the table and the 2026 overlap in regime;
does G3 close the concentration gap without opening another path; is G4's
treatment of the tie defect right; is G5's keep-and-disclose acceptable; does
anything contradict R2 or its resolution. Correct your own earlier errors. Do
not approve because you were asked.
