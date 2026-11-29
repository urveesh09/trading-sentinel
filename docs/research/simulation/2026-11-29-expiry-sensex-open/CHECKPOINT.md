# Prompt-fill re-test: checkpoint

State: scored once, reported, **validator PASS**. Batch closed. Nothing live, not pushed.
Results: [REPORT.md](REPORT.md). Method: [PLAN.md](PLAN.md).

| Step | Commit |
|---|---|
| Engine switch `fill_at_decision_open` | `60153dcf` |
| Method frozen before scoring | `c05026e2` |
| Results | the commit that adds this file |

Branch `codex/production-correction-hedge-p0`, base `668f7a3f`.

## Reproduce

Python `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B -W error::RuntimeWarning`;
run from this folder with `PYTHONPATH` = this folder, `../2026-11-29-expiry-en604`,
the Dev root, `../2026-11-29-expiry-en584`, `../2026-11-29-expiry-en594`,
`../2026-11-27-expiry-en486`; `OPENBLAS_NUM_THREADS=1`.

```
check_open.py
-m unittest test_promptfill
recompute_pf.py <new.json>        # rebuilds the stored books from raw rows
second_check.py <new.json>
report_v2.py <new.json>           # not promptfill.py report (wrong lookup key)
posthoc_entry.py <new.json>
cue_check.py <new.json>           # about 2 minutes
parity_off.py <new.json>
```

Scored books are in `_local/books/` (138 dates, ignored by Git, hashes in
`results.json`). Do not run `promptfill.py run` again after deleting them: the
books were scored once.

## Open

* Owner decision: whether the next evidence is quotes or one-second data at the
  cue seconds. This data cannot say whether the decision-minute open was
  obtainable. No further historical filter is planned.
* No executable price evidence for the seconds after each cue; held one-second
  data covers 11 of 121.
* 13 NIFTY P21 cue times are unproven.
* The earlier session's owner-rule section in `CURRENT_STATE.md` is still
  uncommitted; this work did not commit it.

## Validator

**PASS**, first and only pass. family-validator, `claude-opus-5-5`, medium,
claude2 account through the claude-delegate relay, new session
`ecf4d11f-8fb7-42d2-9767-ab7ce89751ad`, on results commit `a306b444`. It changed
no repository file (Git status and tracked diff were identical before and
after). Relay result (temporary folder, may be cleared):
`C:/Users/Urveesh/AppData/Local/Temp/claude/f191b6166a36c84a/ae3bf9d3-334e-4ebe-bc4b-3abd08441a82/scratchpad/validator-pf-run/result.json`.
It asked for narrower wording in REPORT.md and CURRENT_STATE; the tester made
those edits afterwards. No number or verdict changed, so it was not rerun. It
did not check: the 13 archive-only P21 cues, the tariff, quotes or latency, or
the sealed-set overlap counts (the tester counted 0 of 52 C1 and 33 T1 from the
cohort register). The code atlas covers runtime folders only, so it is unchanged.
