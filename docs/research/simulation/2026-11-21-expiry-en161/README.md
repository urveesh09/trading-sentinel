# EN161–EN170 — completed development experiment

All ten families and80 variations implemented, frozen, scored and verified.
250 controls and11 references give341 configurations;959 policy/cohort ledgers
are archived. These are variants on already-studied dates, not959 independent
market observations. Local Dev research only; not pushed or deployed.

Read [LESSONS14.md](LESSONS14.md) first, then [ANATOMY14.md](ANATOMY14.md),
[all cells](ANATOMY14-tables.md), [components](COMPONENTS14.md) and
[matched controls](MATCHED_CONTROLS14.md).
[VERIFICATION14.md](VERIFICATION14.md) records checks and limitations.

One modeled19.36x premium cashout demonstrates a retained tail; it does not
establish steady profit. Two equivalent cells pass the fixed development
screen, nominating EN162:0006, but its own controls are better. No replacement
is recommended. A six-trade SENSEX result is an explicitly post-score lead.

## Reproduce verification

Use the existing sentinel-ml-venv Python from this folder. Sibling research
folders and original frozen data paths are required; the archive alone cannot
regenerate absent market history. No credentials, scheduler or broker needed.

```powershell
$researchPython = 'C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe'
& $researchPython -B restore14.py
& $researchPython -B -m unittest test14 test_activity14 test_fast14
& $researchPython -B fast14.py verify
& $researchPython -B fast14.py marks
& $researchPython -B fast14.py aux
& $researchPython -B fast14.py verify-activity
& $researchPython -B verify_model_support14.py
& $researchPython -B finalcheck14.py
```

All pass on the scored checkout. restore14.py checks the committed archive SHA
and reconstructs missing private ledger files without running strategies.
Do not delete the original score marker/checkpoint or replace this score.
finalcheck14.py tests one missing-file restoration and freshly reproduces the
reported SENSEX cell, retaining its checked backup until byte equality.

Regenerate reports without scoring:

```powershell
& $researchPython -B finish14.py report
& $researchPython -B finish14.py insights
& $researchPython -B finish14.py controls
```

results14.json retains the original frozen result. The pre-registered
ACTIVITY14.md correction is separate in activity-map14.json and
final-evaluation14.json; it changes no financial event and leaves nomination
unchanged. FAST14.md discloses checkpointed pure memoization. MODEL_SCOPE14.md
records an inactive training-context limitation. No parameter was changed to
improve a scored result. Existing live books, capital and registrations unchanged.
