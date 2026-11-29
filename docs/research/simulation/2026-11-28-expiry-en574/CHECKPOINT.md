# EN574-EN583 Batch I checkpoint (state of record)

Resumed 2026-11-29. Resume notes: [INHERITANCE.md](INHERITANCE.md). Plan slice:
[PLAN.md](PLAN.md).

## Status by family

| Family | State |
|---|---|
| EN574 | **TESTED, validation pending.** Every blocking check passes: [BRIDGE.md](BRIDGE.md), [PROBE_ORIGIN.md](PROBE_ORIGIN.md). Infrastructure only. |
| EN575 | **NEXT.** No scorer, freeze, count or T1 result exists. |
| EN576-EN583 | Not part of this run. Later batches, each with its own gate. |

No order was priced, no money result exists and no family-validator has run yet.
On 2026-11-29 the owner allowed one validator pass (claude-opus-5-5, medium,
separate claude2 relay session) after both families are committed. No successor.

Checks added on 2026-11-29: `test_cpf.py` 22 OK; stamp gates pass; census matches
the register on 157 dates with no mismatch; C3 60 of 60 numbers; probe-origin
references 17 of 17; engine tests 42 OK and both parity gates re-run with no
engine file changed since 01e89bb9; 209 snapshot hashes verify. Data touched:
T1 and SX parity tapes were loaded for availability and stamp checks (U built,
no probe, direction or move); the archive was queried read-only for D0 and T1
one-minute option bars. First drafts of receipts are kept in `_local/`; each
differs from the accepted one only by added breakdown fields or comparisons
(gates, census, origin) or the stamp minute window (boundary).

## Commits (local only; not pushed or deployed)

| Commit | Content |
|---|---|
| 2d8af1ca | `engine:` parity underlying, copy-only mixed snapshot, no-better-than-last-print rule, recorded decision close, tests |
| 01e89bb9 | `engine:` U emitted as the double (K + CE) - PE |
| next after 01e89bb9 | this checkpoint: CPF source, S1 policy, session register, D0 witness (see `git log -- .`) |

Base HEAD was 0f00576a.

## Verified by the tester (no validator verdict)

| Check | Result |
|---|---|
| Engine tests before any change | 30 OK |
| Engine tests at 01e89bb9 | 42 OK (30 old, 12 new) |
| Quote parity and raw parity, before and after both engine commits | 24 books / 256 orders match; 401 chunks / 158,831 packets match |
| Retained EN564 F/G/H trade-bar books, before and after both commits (`barlane_identity574.py`) | 3,816 books, 27,659 orders identical to saved JSON; same digest `0560cd26eb7cc6b8...` |
| Mixed snapshots (`sessions574.py build`, then `verify`) | 209 built (D0 42, T1 52, C1 52, SX 63); hashes verify |
| Copied option rows against EN564 sealed rows | D0, T1, SX identical in content; C1 row counts equal (contents not compared) |
| D0 witness through the engine clock loop (`witness574.py`) | 42/42 dates exact: 692 breaks, 490 returns, 213 counter-day; strike, open, side, clocks and D identical |
| Same source driven from the U map | Same probes as the engine path |
| Later-bar independence on real D0 data | 252 checks (42 dates x 3 cuts x removed or replaced future) unchanged |
| S1 emissions on D0 (no orders) | 212 intents, 1 NO_FRESH_LEG |
| D0 U coverage 13:00-15:00 | median 96.7%, minimum 9.4%, 41 of 42 dates at least 80% (planning reported 96.8% and 9.1%; definitions not reconciled) |

## Finding: the frozen witness depends on float rounding at exact ties

The first witness run (`witness574-rejected-exact-paise.json`, kept) matched
all breaks but 7 first returns came earlier. Each is an exact tie: U equals the
probe edge in paise, and section 4.3 says `s*(U - edge) <= 0` returns. The
witness matches all 42 dates only with U = (K + C) - P in doubles. Before the
engine fix, K + (C - P), paise / 100 and exact paise each missed the same 7
dates (scratch comparison; the retained receipt proves the exact-paise case).

**Choice made, before any T1 read:** the primary rule is that IEEE double form,
because the proposal makes exact witness reproduction a blocking gate.
Exact-paise arithmetic is to be reported in EN575 as a labelled sensitivity
that can never replace T. On D0 the two differ on 7 return clocks (2 to 52 s;
3 of them counter-day). Direction and counter-day class are the same on all 7.
**Open for the owner or validator:** whether later batches should keep the
rounding-dependent tie reading.

## Defect to disclose: one C1 date copied without the prospective flag

`sessions574.py` repeats the copy for two dates to show it is repeatable. One of
them, **NIFTY-2024-01-11, is a C1 sealed date**. That repeat copy used the
default EXPOSED label instead of the prospective flag, was hashed, compared with
the sealed copy and deleted. No price passed through Python, and no U, probe,
forward move or outcome was built for it or any C1 date. Earlier the same
session I also queried row counts and first/last clocks for that date and read
its EN564 manifest (identity, lot and tariff fields). The script still names
the date, so a validator's C1 grep will find it. It is left as run so the
register receipt matches its code. Before any rebuild, change that key to a T1
date. The snapshot guard trusts the caller's exposure argument; it does not
know the C1 roster.

## Data touched

* D0: read in full (U, probes, intents). No money.
* T1 and SX: option and minute rows copied inside SQLite and compared with the
  EN564 sealed option rows inside SQLite; aggregate availability recorded. No
  ParityBarTape was loaded, and no U, probe or outcome was built.
* C1: copy-only snapshots, counts and positive-volume flags (see defect above).
* Not opened: reserved NIFTY 2026-11-23 and SENSEX 2026-11-19, unknown-exposure
  dates. No download, broker call, setting change, push, deployment or
  Production access.
* `cpf.py` was written from the proposal text. `derivation_diagnostics.py` was
  never opened. A pattern search printed five lines of `boundary_check.py`
  (a docstring line about the stamp correlation, two function names and two
  lines that record it). No subagent or relay was launched.

## Receipts

| File | SHA256 |
|---|---|
| witness574.json (accepted) | 5ccde57760ea95fcd81b3da92a99e2cdd52886d1c0d586c71a599ad1b21a2cad |
| witness574-rejected-exact-paise.json | 2b9bf21163af800e325e9c53a68f2518817dbcd4863bf4dd83f4de5494055e70 |
| session-register.json (C1 seal register) | 80641febf1e646e77ec8f55ff4ab172e26626a8903b4206566fe12c970c7013e |

The mixed snapshots and manifests are in the ignored `_local/mixed/`. The
register holds their hashes.

## Blockers

None. Every EN574 blocking test passes, so EN575 may be frozen.

## Earlier round, unchanged

EN554-EN563 were processed in their supported stages with result commits
(EN554 registration only, EN563 count only). Their family-validator verdicts
are still pending; see `../2026-11-28-expiry-en554/CHECKPOINT.md`.
