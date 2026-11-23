# EN186–EN200: corrected source, before financial score

188 fixed variations,856 configurations,615 effective signatures. Same strategy,
cash,risk,fee and nomination specification as preserved17,with strict quote
availability and unknown-progress handling corrected in separate modules.
45 mechanics tests PASS;1530 immutable old reference arm-days match;raw arrays
and DB bindings match earlier frozen studies. No financial result reviewed.

Old17 draft is invalid:583 checkpointed records retained with all cache files
and logs in ../2026-11-23-expiry-en186/invalid17-partial.zip. Source17/freeze
unchanged. Use this corrected folder and its fresh cache/results,not a resume
of the old draft. PLAN18.md/IMPL18.md document exact scope and regression.

Default research allowance is dynamic,shared and at most10000 per expiry day;
paid additions cannot recycle used premium or rely on a stop/unrealized profit
as risk credit. Regimes are observable permissions,not certainty. No runtime
capital/Production setting changes. Normalized bar research only;dated exact
contracts and true multi-lot execution unavailable,all history exposed.

From this folder with the existing sentinel-ml-venv Python-B:

```powershell
$researchPython = 'C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe'
& $researchPython -B run18.py score
& $researchPython -B verify18.py
& $researchPython -B audit18.py screens
& $researchPython -B audit18.py aliases
& $researchPython -B stress18.py
& $researchPython -B report18.py
```

Commit the full corrected freeze before score. Preserve checkpoints/started
receipts;do not retune after inspecting results. STATUS18.md has actual phase.
Next:full score,independent finance/marks/wallet/support/alias audits,registered
stress,anatomy/components/lessons and portable archives. No provider/export,
Production,Docker,broker/Telegram,normal F&O,push,deployment or forward change.
