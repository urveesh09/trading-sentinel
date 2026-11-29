# Amendment A1 to EN574–EN583, revision 2: test SENSEX direction before pricing any trade

Status: **revision 2**, 2026-11-29, after independent review of
`AMENDMENT-A1.md`. That file and its review stay unchanged. Every finding and
its resolution is listed in `ISSUES_A1.md`. Author: Claude family-planner
(claude2). Base Dev HEAD 5c9e247f.

This amends `../2026-11-28-expiry-en574-plan/PROPOSAL-R2.md` and its
`REVIEW_RESOLUTION.md`; neither file is edited. They still govern everything
not changed here. Where they differ on order, gates or the items below, this
document governs.

Written **after** EN575 was scored and **before** any SENSEX probe or forward
move was computed for S1 and before any S1 order was priced. No outcome bar and
no tested rule is loosened. The changes add conditions, delay stages, add
disclosure or settle what R2 left unspecified. One data check is redefined
(G1, stamp test (a)); that change and its reason are stated there.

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
* The dates are heavily calendar-exposed. The review reports that older rounds
  priced E03/EN55, EN126 and similar rules on these same 63 dates, and
  [EN467](../2026-11-27-expiry-en461/REPORT.md) is a further SENSEX
  continuation-or-reversal prior (its positive SENSEX case lacked independent
  support). No S1-like rule was found, but a search is not proof. The standing
  is "rule-unseen, calendar-exposed".
* No SX date is a calendar day in D0, T1, C1 or the unused 2026 NIFTY dates
  (`gate-power.json`), so scoring it cannot reveal a sealed day.
* U coverage is better than T1: median 99.8% against 90.0%, 57 of 63 dates at
  least 80% against 36 of 52 (`../2026-11-28-expiry-en574/BRIDGE.md`).
* It needs no order, null replay or engine change.

**What SENSEX is not.** It is not an independent market. 41 of its dates come
from 2026, the period that produced the rule (alternate days, not the same
days). It is also a recent-regime sample: 58 of 63 dates fall from 2025-09-01,
against 9 of 52 in C1, while C1 has 22 dates before 2024-11-20, the only T1
period with a clearly positive T. So this gate screens whether the sign holds in
recent conditions. It does not predict C1, and a pass could reflect 2026
conditions that never held in 2024–25.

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

Sequence: SENSEX stamp test (a) → scorer and separately written recomputation →
committed freeze → count gate (at least 30 SX dates with a counter-day cue, else
UNDERPOWERED) → stamp test (b) per calendar year → score once → recomputation →
report → validator.

**Stamp test (a), redefined.** The R2 resolution requires [s, s+60) to match the
minute bar stamped s on OHLC "in at least 99.9% of minutes" on the 8 SX dates
with a one-second index, without saying which minutes count. A count-only check
(minute labels and row counts; no price column) found that these dates hold
one-second index rows in only 180 minutes each, and that only **510 of those
1,440 minutes have all 60 seconds**. 501 of them are on 2026-09-24, 10-01 and
10-08; the other five dates have 1–4 each. A minute with a missing second may
not reproduce its own high, low, open or close, so gaps alone could fail the
test. The planner proposed the 99.9% rule without checking SENSEX coverage. The
test is now:

* start reading: pool, over the 8 dates, only minutes whose 60 starts in
  [s, s+60) are all present; at least 300 are required;
* pass: all four OHLC values equal in at least 99.9% of them (with 510, that
  allows no mismatch), and in at most 5% under the end reading [s−60, s), using
  only minutes whose 60 starts in that window are all present;
* incomplete minutes are reported, not gated; the tester recounts.

Fewer than 300 is STAMP_UNAVAILABLE. **STAMP_UNAVAILABLE or a failed stamp test,
(a) or (b), leaves the score blocked and returns it to the planner.** Nothing is
priced while it is blocked. It is a data finding, not a result about S1, and it
does not close the line.

### G2. Gate: nothing is priced unless SENSEX passes the frozen four-part rule

SENSEX_PASS means EN575's TRANSFERRED rule applied to SX: **T > 0, placebo
p <= .05, T without its two largest dates > 0 and T_pb > 0.** It must hold under
the frozen IEEE arithmetic **and** under exact paise (G4).

* A scored result without SENSEX_PASS (FALSIFIED, PULLBACK_ONLY, SIGN_ONLY or an
  arithmetic disagreement), or an UNDERPOWERED count gate, closes the S1 line for
  this round. EN576–EN581, the EN582 money stage and EN583 are NOT_OPENED. No S1
  order is priced. C1 stays sealed; R2 condition C4 still allows at most one
  later registration. A closed family is not a losing result, and UNDERPOWERED
  or SIGN_ONLY is not a falsification.
* **Any later S1 pricing needs a new registration.** It states the SENSEX and T1
  results and cannot treat those dates as untouched.
* With SENSEX_PASS, batch J (EN576, EN577, EN581) opens as registered, after G6.
  K, L and M keep their R2 gates plus the conditions here.
* **EN582's money stage opens only after SENSEX_PASS and after EN576 is scored,
  supported and not falsified.** It keeps its R2 conditions and gets its own
  freeze.
* No pooling of T1 with SX for any gate or claim. No side, year, period,
  coverage or paid-population subset can pass the gate or rescue it.
* SENSEX_PASS does not change EN575's label: transfer to 2024–25 NIFTY remains
  not established. It does not replace EN583.

### G3. Two more conditions on the sealed cohort

1. EN583 triggers (ii) and (iii) also require the .25 s T1 net **without its two
   best dates > 0**, under base and under NBLP. R2 required this only on C1, as
   pass criterion (c).
2. C1 is opened only with the owner's explicit approval, given after seeing the
   SENSEX, T1 direction and T1 money results. **The request always states** SX T
   for 2025 and for 2026 separately, each with its cue-date count, t value and T
   without its two largest dates, and says that with about 20 dates a positive
   2025 T is not evidence of support in 2025: with no effect there it is still
   positive about half the time. If 2025 T <= 0, it also says that the support
   comes from 2026 and that prospective expiries are the better next test. This
   is information for the owner, not a numeric gate.

All R2 triggers still apply. Approval cannot override a failed trigger.

**Considered and not adopted:** requiring 2025 SX T > 0 for EN583. With about 20
cue dates it passes about 50% of the time with no 2025 effect, and with a
persistent half-Day-0 effect it would block about 13–26% of the time
(`gate-power-r2.json`). It is too noisy to decide.

### G4. Exact ties: a defect in the planner's derivation

R2 section 4.3 defines the return as the first changed value with
`s·(U − edge) <= 0`, equality included. The planner's derivation computed
U in binary floating point (`derivation_diagnostics.py:339`), so some prices
exactly on the edge compare as beyond it. EN574 found 7 such first returns on D0
(3 counter-day), each 2–52 s earlier in exact paise; break direction and day
class are unchanged ([BRIDGE.md](../2026-11-28-expiry-en574/BRIDGE.md)). The
planner and both reviews missed it.

* This line keeps the frozen IEEE reading as primary: it is the witness EN574
  reproduced. On T1 both readings give T +0.205 (p .177 and .176).
* The SENSEX gate needs both (G2).
* **For money, IEEE is primary for every result and gate.** Exact paise is also
  computed for S1. If S1's .25 s T1 net, base or NBLP, is not > 0 under exact
  paise, EN583 trigger (ii) fails.
* A C1 pass requires its direction criterion under both readings.
* Any new registration uses integer paise and regenerates its witness.

### G5. The copied sealed date stays, with disclosure

`sessions574.py:113-118` repeated the copy for NIFTY 2024-01-11, a C1 date, under
the default EXPOSED label, hashed the file, compared it and deleted it. Rows
moved inside SQLite; the per-kind row counts returned to this caller were
discarded (`../expiry_replay/bar_snapshot.py:51-93`). The same session had read
that date's counts and first and last clocks. No U, probe or move was built, as
far as the code and the tester's account show. The date stays in C1, because
removing it would change a frozen cohort after the fact. Any C1 report discloses
this and also shows the 51-date result without it. The 52-date result is
primary.

### G6. Seal safeguard before batch J

The guard trusts the caller: `snapshot()` hard-codes EXPOSED
(`bar_snapshot.py:22`), `mixed_snapshot` takes the caller's label, and the
EN564 sealed copy of NIFTY 2024-01-11 is itself labelled EXPOSED. **Before
batch J,** `allow_session` (`expiry_replay/bars.py`) and the tape guard in
`expiry_replay/evidence.py` must refuse any date on the committed C1 list unless
the prospective flag is given, whatever exposure the caller declares. Tests
cover `snapshot`, `mixed_snapshot`, `BarTape`, `ParityBarTape`, `Tape` and the
EN564 copy. A new version of the build script moves the repeat-copy key to a T1
date; the frozen script stays for its register receipt. This is a separate
`engine:` commit with all legacy gates rerun. Validators still search new
scripts for direct SQLite reads, which no loader guard can stop. The SENSEX
direction run does not need this, because SX snapshots already exist and verify.

### G7. Stop after a failed or unsupported paid test

If EN576 is falsified or UNDERPOWERED, EN577–EN581, the EN582 money stage and
EN583 are NOT_OPENED. R2 already keeps C1 sealed in that case, so what remains
would be diagnostics. EN577's carry arm, a separate lead, waits for its own
registration.

## 3. What the gate costs

How often the four-part rule passes when per-date values with the Day-0 or the T1
spread are resampled around a stated true effect. The better stand-in for the
registered placebo rescales each spread's **observed** placebo 95th percentile
to the sample size (`gate_power_r2.py` → `gate-power-r2.json`; review finding
M1). Both columns in each cell pair are approximations.

| True effect | SENSEX, 57 cue dates (Day-0 / T1 spread) | C1 direction part alone, 41 (Day-0 / T1 spread) |
|---|---|---|
| none | 2% / 7% | 2% / 7% |
| T1 estimate, .205 | 37% / 31% | 28% / 25% |
| half Day-0, .227 | 43% / 34% | 33% / 29% |
| full Day-0, .453 | 96% / 75% | 88% / 64% |
| full Day-0 on 2026 dates only | **66% / 47%** | as "none": C1 has no 2026 date |

The first version's t-test stand-in (`gate-power.json`) overstated the odds for
the Day-0 spread (52% at .205) and understated them for the T1 spread (25%).

* The SX cue-date count is unknown until its count gate; 57 is the number of SX
  dates with at least 80% coverage. With 45 dates the odds are lower.
* **A real but weak effect will more likely than not fail this gate.** It is also
  a second hurdle: at the T1 estimate, passing both SENSEX and the C1 direction
  part happens about 8–10% of the time, against 25–28% for C1 alone, if the two
  samples are independent and share one effect. That ignores C1's money
  conditions, and section 1 explains why they may not share an effect.
* **A pass can easily be a 2026-only effect:** such an effect of Day-0 size
  passes about half to two-thirds of the time.
* In exchange, with no effect the chance of passing both falls from 2–7% to
  about 0.04–0.5%, and a failed SENSEX read costs no pricing work and no sealed
  day.
* With a t statistic, p <= .05 already implies a positive T without the two
  largest dates at these sizes. The circular-shift placebo does not guarantee
  it, so the condition stays.

Alternatives not chosen: pricing T1 now reuses the dates that gave the weak
direction read and adds no new evidence on the premise; stopping outright leaves
a cheap untouched test unused; a sign-only gate would pass about half the time
with no effect and would be a new threshold chosen after seeing T1.

## 4. Unchanged

All other rules in R2 and its resolution (C1–C5), the cohorts, the S1 rule, the
account and fee contract, and EN575's label. R2 condition C1(b), the per-year
lag correlation on all SX dates after the freeze, is unchanged. Reserved NIFTY
2026-11-23, SENSEX 2026-11-19 and unknown-exposure dates stay closed. No
acquisition, export, live book, setting, migration, push, deployment or
Production access. Nothing here is a profit claim or a qualified successor.

## 5. Review request (round 2, final exchange)

Please reconsider each finding as resolved in `ISSUES_A1.md`, in particular the
redefined stamp test (a) and its blocked-not-closed outcome (H1), the EN582
money order (H2), the corrected odds (M1, M2), the money arithmetic rule (M4),
the safeguard's scope and timing (M5), and the reason for not adopting the 2025
requirement. Check that no new contradiction was introduced. Correct your own
errors. Do not approve because you were asked.
