# EN574-EN575 family-validator report

One pass on 2026-11-29 through the claude-delegate relay on claude2:
claude-opus-5-5, medium effort, session `e12a8d17-c92c-4431-b0c9-d2783be4a1aa`,
at HEAD 3e57c6c3. The report below is copied unedited; `D` is this folder. Its
line numbers and the BRIDGE.md wording it quotes refer to that commit. The
statement it flags in BRIDGE.md was corrected afterwards.

---

**Verdict: PASS (EN574 and EN575).** The delivered work matches the frozen plan and the numbers reconcile. I changed no tracked file. My scratch scripts and gate outputs are in `D/_local/validator/` (git-ignored). A PASS is not a profit claim or a deployment approval.

- **EN574: PASS.** Every blocking check reproduces. Infrastructure only.
- **EN575: PASS.** The SIGN_ONLY label is correct under the frozen decision rule: T > 0 and T_pb > 0, while p > .05 and T without its two largest dates is below 0.

## Gates re-run

| Gate | Result |
|---|---|
| Engine tests | 42 OK |
| Quote and raw parity | 24 books / 256 orders; 401 chunks / 158,831 packets |
| Bar-lane identity | 3,816 books, 27,659 orders, digest `0560cd26eb7cc6b8…` |
| `sessions574.py verify` | 209 manifests and snapshots |
| Study tests | 22 OK and 9 OK |
| Witness, gates, census, boundary and origin scripts | all 5 outputs byte-identical to the committed receipts |
| `score575.py d0`, `recompute575.py` D0 and T1 | 3 outputs byte-identical; 291 numbers, 0 mismatches |
| Freeze | 31 of 31 frozen files match at f98dbb9b, 3e57c6c3 and the working tree; the count, C2 and score receipts carry its hash |

I did not re-run `score575.py count`, `c2` or `score`. My own code covers their numbers.

## Independent recomputation

`indep.py` was written from sections 4.2–4.5 and reads raw snapshot rows. It imports no study or engine code.

| Number | Reported | Mine |
|---|---|---|
| D0 breaks / returns / counter-day | 692 / 490 / 213 | same, 42 of 42 dates |
| D0 T, p, T_pb | +.453, .0068, +.364 | .4534, .0068, .3640 |
| T1 breaks / returns / counter-day, cue dates | 613 / 432 / 202, 41 | same; all probes equal on 52 dates |
| T1 T, p | +.2054, .1773 | .2054, .17728 |
| T1 without top two, T_pb | -.0042, +.1510 | -.0042, .1510 |
| Per-date x and pullback x | `EN575-results.json` | largest difference 0.0 |
| `TRANSFER.md` per-date table | 52 rows | 0 errors |
| Contrasts B and C, horizons, periods, sides, C3, decile and 300 s T_pb | as listed | all agree |

I checked the paid, refused, 80%-coverage, exact-paise, parity-versus-cash, placebo and drop-one rows in `TRANSFER.md` against the receipt, and they agree. I did not recode those.

## Engine extension on raw tape

- **Fill rule:** on 11 D0 dates I used an artificial entry rule (not S1) with no-better-than-last-print on, at .25 s and 3 s. All 222 attempts (130 fills, rule binding on 96; 92 nonfills) matched my raw-row fill rule, with 0 mismatches.
- **Decision close:** 222 of 222 were exact and ended at t-1. I printed no P&L.

## Challenged judgment calls

1. **`cpf.py` and ties.** It matches section 4.3. My IEEE doubles also reproduce the witness exactly. Exact paise leaves the T1 label unchanged.
2. **`estimand.py`.** It matches section 4.5. A cue on the minute boundary uses the bar ending at t ("at or after", "0–59 s"). That bar's close is still after the U(t-1) the cue uses, so there is no lookahead. Five T1 cues sit at second 0. No T1 minute bar is missing, so the missing-bar rule never acted.
3. **Inferred details.** None is a lookahead or a change to a binding rule. C2's window was unstated but was frozen before T1. Over the full day C2 also passes: 2024 .925 against .034, 2025 .902 against .069. The 2 s entry window and the parity-null reading are D0 diagnostics only.
4. **Extension.** It is opt-in and defaults are unchanged. K, the 09:15 open and minute visibility are tested. One disclosure: K and O are revealed at 09:16:00, as the plan says. A 1 s bar or minute bar ending then would be visible at 09:16:01 under the lag. This has no effect from 13:00.
5. **C1 slip.** Among the study scripts, only `sessions574.py:113` names a C1 date. The others take hard-coded D0, T1 or SX cohorts, and `recompute575.py` and the gate script refuse C1. All 52 C1 manifests are PROSPECTIVE and `allow_session` refuses them. No repeat file remains. That no price was viewed rests on the script and the tester's account.
6. **Wording.** Nothing overstates the result. One minor inaccuracy, left unedited: `BRIDGE.md` ("Not shown") says the archive was queried for D0 and T1 option minute bars only. That holds for the gates. The disclosed snapshot build also read the archive for all 209 dates, including C1.

## Not checked

- SX beyond the hash check and the re-run census.
- C1 beyond manifest labels, hashes and registered row counts.
- A second implementation of the probe-origin matching, the paid population or the parity-versus-cash block.
- `derivation_diagnostics.py` and `boundary_check.py`, which I did not open.

My own archive access was read-only: D0 and T1 one-minute index rows (94 dates, 0 differences from the snapshots), plus the gate script's D0 and T1 option minutes.

## Open questions for the owner

1. Keep the rounding-dependent IEEE tie reading for EN576 onward, or re-register in exact paise?
2. Is the disclosed C1 copy acceptable, leaving that date in the sealed cohort? I found no outcome exposure in the code.
3. Should `sessions574.py` be fixed, and the snapshot guard made to look up the sealed cohort itself, before any rebuild?
4. Should the money stages run? They are open because T > 0, but they reuse T1 and cannot confirm this weak direction result.
