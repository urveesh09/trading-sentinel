# EN619 method: the rolling two-way lattice (the activity family)

Frozen before the score, and before EN618 is scored. Governing: the EN615
plan's resolution, C5-C8 and C12.

**Question.** Do cues that the 13:00 three-strike grid cannot see earn their
cost?

## Cues

CROSS13 is `cross608.events(..., ceiling=None)`. The **lattice** applies the same
bar tests to **any listed strike, in both directions**, for bar-end minutes
13:01-14:59 with at least 31 earlier bars: the spot close crosses the strike
(up for a call, down for a put); the future less the median of the prior ten
bars' basis has crossed too; that strike's option bid rose over the last two
bars; positive noise; and cross608's option-availability test (C6). One cue a
minute, the strike nearest the close; each (strike, side) once a day. Settings
as CROSS13.

**Added cues** = lattice cues of a date whose (clock, strike, right) is not a
CROSS13 cue.

**Classes**, fixed from bars before the cue's minute and reported only. A
"crossing" is any minute close, from 09:15, that passes a listed strike
compared with the previous minute close. RECROSS: this strike was crossed the
other way earlier today. Otherwise CASCADE: the latest earlier minute with any
crossing went the same way, at most 30 minutes before. Otherwise FIRST. The plan
says "previous cross"; this method reads it as the previous spot crossing, not
the previous cue.

## Known before scoring (counts only)

| | Lattice cues / dates | Added cues / dates | Added with a usable contract | Gate (trades) |
|---|---|---|---|---|
| NIFTY (76 dates) | 186 / 68 | 53 / 32 | 53 | at least 20 |
| SENSEX (63 dates) | 227 / 60 | 107 / 47 | 107 | at least 40 on 20 dates |

The planner's 191 and 238 omitted the availability test; it removes 5 and 11.
The test without it reproduces 191/68 and 238/60. One SENSEX CROSS13 cue is not
a lattice cue: at 14:42 on 2026-03-05 the index passed two strikes and the
lattice took the nearer one, so that added cue is a same-minute swap. Most
lattice cues are RECROSS (149 of 186, 200 of 227), because by 13:00 the day has
usually crossed nearby strikes both ways.

## Accounts

The EN618 account (prompt fill, one lot, Rs 30,000, Rs 10,000 day allowance, no
ticket limit, standard management, six attempts) for **three separate lists per
index: CROSS13, lattice, added-only** (its own account, never blocked by
CROSS13), chosen and opposite. NIFTY at 1/6/10/20/40 ticks, mark 6; SENSEX at
1/10/20/40, mark 20.

Reported (C6): CROSS13 cues missing from the lattice; CROSS13 trades the lattice
account does not take; every refusal by cause (position open, cooldown, six
attempts, cash or day allowance); classes with their trades and results;
afternoons newly traded and lost; drawdown. The EN615 yardstick (pairs,
horizons, 200-replicate null, seed 615) is run on the added cues as
description.

## Verdict per index, at the mark

* **Gate:** the added-only account has at least 40 trades on 20 dates (SENSEX),
  or 20 trades (NIFTY). Otherwise GATE_NOT_MET.
* **LEAD** needs all of: the added-only account passes (net > 0; 2025 > 0; 2026
  > 0, 2024 reported only; net > 0 without its two best dates; at least 10
  trades on 3 dates; the added cues' direction edge per pair > 0), **and** the
  lattice account's net is above CROSS13's on the same dates.
* Added-only net ≤ 0: the added trades are falsified; keep the baseline grid.
* **C12:** EN617's L2 (this lattice without the premium test) was not chosen for
  B and its 2019-20 mean was -0.122, so **any NIFTY lead is flagged**.
* No list that contains CROSS13 cues may be called a pass of SENSEX CROSS (C5).

No class, year, hour, side or strike rescue and no second score. A SENSEX lead
would admit EN625's conditional test (g) on the sealed dates, unchanged.
