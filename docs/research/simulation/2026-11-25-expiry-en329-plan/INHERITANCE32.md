# Implementing this plan after the handover

Start with [PLAN.md](PLAN.md),[FAMILIES32.md](FAMILIES32.md),
[PROTOCOL32.md](PROTOCOL32.md),[DATA32.md](DATA32.md),then
[round31 inheritance](../2026-11-25-expiry-en324/INHERITANCE_UPDATE31.md) and the
[full history map](../2026-11-25-expiry-successor/HISTORY.md).

## What is complete

The owner-supplied November25 ZIP was audited offline:all17 member hashes/ZIP CRCs,
manifest digest,SQLite integrity,3,806,684 rows,220 complete instrument gap masks,
and observation-age coverage. Three audit unit tests passed. No prices,returns,
trade patterns or strategy outcomes from it were inspected. No API calls,recorder
exports,Production changes or download-workspace writes occurred.

The ten-family plan has62 primary parameter cells including declared aliases,
plus named controls. It is **not yet an executable scoring freeze**. No EN329–338
strategy was implemented or scored in this planning task. The archive audit code
is not an execution adapter. Preserve that distinction in the next report.

## Reuse these sources

- B settings:EN319:0007 / EN327:0006 in rounds30/31. Match the actual frozen
  effective settings;do not reconstruct them from prose alone.
- engine31.py and its make_engine31.py/engine-changes31.json:seven counted inert
  quote hooks over the research engine. New hooks must be absent by default and
  preserve full-record parity. Do not change archived parent source files.
- families31.py/hooks31.py:cost gate,selected contract consistency,paid additions,
  FIRST_TRUE exits and corrected random-side control. Do not revive the old
  erroneous EN316 post-randomization side veto.
- data24.py/clock24.py:existing causal native-second bridge,as examples only.
  They point at November24's immutable snapshot. A new adapter must explicitly
  bind November25's input hash and must not silently monkey-patch the old DB path.
- packet31.py/verify31.py:received-depth lifecycle and independent packet fill
  expansion;do not pretend the new OHLC rows have equivalent depth fields.
- verify29.py/verify30.py/verify31.py:separate paise cash/fees,marks,source checks
  and chronological wallets. State any reused formulas instead of claiming a
  wholly independent duplicate implementation.
- archive32.json:source/member/snapshot hashes and metadata-only QA. Actual
  snapshot:_local/candles-1second.sqlite,opened mode=ro&immutable=1.

## Known traps

Preserve elapsed time in3/4/8-minute management windows. Additional array rows
must not accelerate confirmation counters or change detector state accidentally.
Hold2 arms only after8minutes and≥50% current gain;Stall4 arms after doubling.
Distinguish P21,L,C+A,B and native E03.2. Generic anatomy `resized` includes exit
changes;compare actual quantities. Both ordinary and adverse fill books matter.

SENSEX futures sparsity prevents a full fast-input claim. Request-complete is not
grid-complete. Existing source metadata is not an official dated lot master.
Do not merge older overlapping prices without a revision audit. Do not invent
zero returns from missing data or report a partial interval total as a full day.

The archive worker must be tested using a real complete payload and the actual
writer. Round31's first two failures happened at that boundary despite mechanics
tests passing. Preserve failed sources,logs and artifacts. Count-only smoke runs
must never print P&L. A later correction is explicit and cannot silently rescore
or selectively discard outcomes.

## Safe continuation

Create a fresh implementation folder and follow PROTOCOL32. The acceptance here
certifies a plan and supplied-file audit only. No forward candidate,capital
increase,push or deployment follows. Preserve other agents' dirty files and root
documentation tails. Use the GitHub promotion path for any future runtime change;
normal F&O and deployed expiry books remain untouched by this research.
