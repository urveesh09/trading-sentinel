# EN186–EN195: proposed higher-capital expiry research

Ten developer-ready families,156 finite variations. **Design complete; strategies not implemented or scored.** This task records the next research round requested after the owner raised the daily risk ceiling to₹10,000 on an initial₹30,000 wallet. It does not change runtime sizing, Production or existing forward registrations.

Start with [the ten families](FAMILIES.md), [capital/implementation protocol](PROTOCOL.md) and [evidence plus primary-source research](RESEARCH.md). The exact grid is `families.json`; `configurations.json` lists every stable proposed cell. `PLAN.md` records scope/acceptance/rollout; `STATUS.md` records completion and remaining implementation work.

The larger allowance enables testing more lots, nearer contracts, partial cashouts and additions. It does not validate any entry signal. Every mechanism must beat its stronger same-risk parent; merely earning more than an old one-lot position is capital scaling. Default day allowance is no more than one third of the **opening** spendable wallet, capped at₹10,000 and reduced by the existing drawdown controller. The old controller remains a primary control; wider research brakes are explicit in195.

`evidence.py` validates the proposed grids, old source freeze, eight archived records and the one-lot/reserve example. It does not calculate P&L for a new strategy, call a provider, export Production or submit an order:

```powershell
Set-Location 'C:/Users/Urveesh/Desktop/trading-sentinel/docs/research/simulation/2026-11-23-expiry-en186-plan'
& 'C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe' -B evidence.py
```

Result: PASS,10 families/156 cells,8 prior records rechecked,0 new strategies scored. At the literal normalized₹7.70 price, old fee reserves admit4 lots under₹2,500 or19 under₹10,000. This is not a fill-capacity or scaled-profit result. Dated contract and executable depth limitations from the prior studies remain.

Before implementation scoring, build the isolated multi-lot cash/inventory adapter, pass the acceptance checks, reproduce parents and freeze code/effective settings/data/criteria in a new run. Do not treat this design commit as a frozen implementation. Keep all previous archives immutable. No Production/runtime, normal F&O, capital setting, broker/Telegram, Docker, acquisition, push or deployment change. Atlas regenerated315 modules, unchanged. Commit identity and immediate consistency check are in the final delivery/local receipt.
