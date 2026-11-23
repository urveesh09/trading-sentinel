# EN171–EN180 — next ten families

Research/specification completed November23,2026.80 proposed variations across
ten families, with matched controls, exact transitions and a stronger success
protocol. NOT implemented/scored; no new return claims. Prior results are
revalidated and decomposed from committed557115e7 without changing that run.

Read [RESEARCH.md](RESEARCH.md) for measured lessons and primary-source research,
[FAMILIES.md](FAMILIES.md) for developer instructions and
[PROTOCOL.md](PROTOCOL.md) before implementation. [PLAN.md](PLAN.md) records
scope/acceptance/rollout. family-grid.json and enumerated-cells.json list all80
nominal cells; aliases and inactivity still need implementation preflight.

| Family | Question | Variations |
|---|---|---:|
|171|Must progress earn another block of holding time?|8|
|172|Can confirmed underlying damage trigger extra profit protection?|8|
|173|Does accepted/retested crossing beat the first strike touch?|8|
|174|Which affordable strike buys useful response for the cost?|8|
|175|Can one fresh, bounded retry recover an unfilled opportunity?|8|
|176|Does shared early/late capital beat the early banker alone?|8|
|177|Can observed path efficiency choose banking versus continuation?|8|
|178|Should we exit when the underlying moves correctly but the option fails to pay?|8|
|179|Can bounded marketable exit limits improve actual quote execution?|8|
|180|Do fixed central components complement the strongest parent books?|8|

Highest priority:171/172/177 for the NIFTY exit mechanism,173/174 for the
SENSEX lead.179 requires qualified quotes and remains unavailable/inconclusive
if they cannot support its fine clock; no bar interpolation or acquisition
is authorized by this document. All80 cells must be accounted for honestly.

## Validation performed

Using C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B, from this folder:

```powershell
& 'C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe' -B evidence.py
& 'C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe' -B validate_plan.py
```

Both exit0:16 existing record decompositions/six paired comparisons and prior
PASS/source bindings; ten IDs/eight variations each/80 unique nominal cells;
local links and all proposal/evidence hashes. These checks validate the plan
and copied evidence, not the profitability or implementation of future cells.

No runtime/configuration/migration, capital, registration, normal F&O,
Production, provider/download, push or deployment change. Other agents' dirty
work preserved. Source atlas has no runtime declaration changes. Result identity
is the Git commit containing this proposal/validation, rather than an embedded
self-referential SHA. Existing strategy status remains that of557115e7.
