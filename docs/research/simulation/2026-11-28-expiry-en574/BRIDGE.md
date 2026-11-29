# EN574: parity-underlying bridge and sealed cohort register

Outcome: **every blocking check passes.** The shared engine can read the
expiries that have only one-second option bars and a one-minute index, and it
reproduces the S1 probe source on all 42 derivation dates. This is
infrastructure. It prices no order and claims no market edge. family-validator:
PASS ([VALIDATION.md](VALIDATION.md)).

## Blocking checks

| Check | Result |
|---|---|
| Engine extension (2d8af1ca, 01e89bb9) is opt-in | 42 tests OK (30 old, 12 new); quote parity 24 books / 256 orders; raw parity 401 chunks / 158,831 packets. All 3,816 retained EN564 F/G/H trade-bar books (27,659 orders) rebuilt identical at both engine commits |
| Source and policy rules | `test_cpf.py`, 22 OK |
| Day-0 witness through the engine clock loop (`witness574.json`) | 42/42 dates exact: 692 breaks, 490 returns, 213 counter-day |
| Later bars cannot change earlier U, probes or intents | 252 checks on real D0 data, plus engine tests |
| Stamp gate 1, D0 index (`gates574.json`) | start stamp: 99.99% of 15,769 minutes equal on OHLC; end stamp: 0.36% of 15,739 |
| Stamp gate 2, T1 options 2024 | within one tick: start 85.7%, end 13.8% (6,400 leg-minutes each) |
| Stamp gate 2, T1 options 2025 | start 79.0%, end 14.5% (6,656 each) |
| C1 seal | 52 manifests `PROSPECTIVE`, hashes in `session-register.json`; the engine refuses them without the flag |

Gate 2's D0 calibration reproduces planning exactly (77.1% of 10,742 against
12.0% of 10,735). Gate 1's counts differ from planning (15,720 minutes, all
equal). The one unequal minute is the 15:30 bar of 2026-03-17, which has a
single 1 s row. All 15,731 minutes stamped 09:15-15:29 are equal. The remaining
difference of 11 in the planner's count is not explained by its stated rule.

## Witness depends on float rounding at exact ties

All 42 dates match only with U = (K + CE) - PE in doubles. In exact paise, 7
first returns come 2-52 s earlier (3 counter-day). Each is a price exactly on
the probe edge. Direction and counter-day class are unchanged on all 7. The
first run is kept in `witness574-rejected-exact-paise.json`. The double form is
primary because exact witness reproduction is a blocking gate; this was chosen
before any T1 outcome was read. EN575 reports exact paise as a labelled
sensitivity. Whether later batches should keep this tie reading is open for the
owner or validator.

## Availability census (`census574.json`)

U coverage is the share of clocks 13:00:00-14:59:59 at which U(t-1) exists.
The tapes match the frozen cohort register on lot, tick, series count, complete
strikes, minute-index rows, thinner-leg rows and 15:13-15:14 tail on all 157
D0, T1 and SX dates. K is within half a strike step of the 09:15 open on all.

| Cohort | Dates | Median U | Minimum | Dates at least 80% |
|---|---:|---:|---:|---:|
| D0 | 42 | 96.7% | 9.4% | 41 |
| T1 | 52 | 90.0% | 0.0% | 36 |
| SX | 63 | 99.8% | 0.0% | 57 |
| C1 | 52 | not built | not built | not built |

Two dates have no U at all in the window because the source option rows stop in
the morning: T1 2024-07-11 (about 11:28; it also has no one-minute option bars)
and SX 2025-10-16 (about 09:44). No date is dropped; they can hold no probe.
C1 shows counts only from the register: two option series on each date, at least
27,045 option rows and 382 one-minute index rows. Planning reported D0 coverage
of 96.8% and 9.1%; the definitions have not been reconciled.

## Boundary seconds, condition C3 (`boundary574.json`)

All 60 numbers of `boundary-check.json` reproduce. Written without opening the
planner's script (an earlier search had printed five of its lines). Counter-day
cues at seconds 0-5: 30 of 213. Excluding them moves D0 T from .453 to .622 and
the S1 next-print gap from -0.126 to -0.073 rupee a unit at .25 s. The
exclusion is not adopted anywhere.

Two details are not stated in the resolution and were identified by matching its
counts: the entry gap uses the engine's 2 s fill window from arrival (211 and
212 entries), and the stamp correlation uses minute starts 13:00-15:07 (4,805
and 4,807 minutes; 13:00-14:59 would give 0.916 and 0.056).

## Disclosed process defect

`sessions574.py` repeats a copy to show it is repeatable, and one of its two
dates, NIFTY 2024-01-11, is in C1. That repeat used the default `EXPOSED` label,
was hashed, compared and deleted. No price passed through Python and no U, probe
or outcome was built for any C1 date. The same session had also read that date's
row counts, first and last clocks and EN564 manifest. The script is left as run
so the register receipt matches its code; change that key to a T1 date before a
rebuild. The snapshot guard trusts the caller's exposure argument.

## Not shown

No queue, depth, receipt time or size claim. U is a synthetic close-only series.
T1 and SX tapes were loaded for the census and the stamp gate, which build U in
memory; EN574 computed no probe, day direction or forward move on them. The
study's scripts read the archive in two places: the snapshot build, which copied
all 209 D0, T1, C1 and SX dates inside SQLite (see the defect above for its
repeat copy), and the stamp gate, read-only for D0 and T1 option minute bars.
K and O are revealed at 09:16:00, as the plan says, although a bar ending then
is visible at 09:16:01 under the 1 s lag. S1 starts at 13:00 and is unaffected;
check this before a morning rule uses the parity lane.

## Commands

`PY=C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe`,
`D=docs/research/simulation/2026-11-28-expiry-en574`; each script writes a new
file and refuses to overwrite.

```bash
$PY -B -W error::RuntimeWarning $D/test_cpf.py
$PY -B $D/sessions574.py verify
$PY -B -W error::RuntimeWarning $D/witness574.py <out.json>
$PY -B -W error::RuntimeWarning $D/gates574.py <out.json>
$PY -B -W error::RuntimeWarning $D/census574.py <out.json>
$PY -B -W error::RuntimeWarning $D/boundary574.py <out.json>
$PY -B -W error::RuntimeWarning $D/origin574.py <out.json>
```
