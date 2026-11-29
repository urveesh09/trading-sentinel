# Prompt-fill re-test: checkpoint

State: scored once, reported; **validator pending**. Nothing live, not pushed.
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

* Validator (below).
* No executable price evidence for the seconds after each cue; held one-second
  data covers 11 of 121.
* 13 NIFTY P21 cue times are unproven.
* The earlier session's owner-rule section in `CURRENT_STATE.md` is still
  uncommitted; this work did not commit it.

## Validator

Not yet run.
