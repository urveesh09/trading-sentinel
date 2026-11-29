# EN574: where the probes come from (D0 only, exploratory, no orders)

Receipt: `origin574.json`. The 42 D0 dates also have a native one-second index,
so the same CPF source was run on its closes. **D0 is the mined derivation set,
so nothing here is evidence for S1.** It cannot filter S1 or rescue a failed
transfer.

## Matching

Breaks are paired one to one, same side, at most 15 s apart, nearest first, over
all breaks: 692 parity, 927 native, **378 pairs** (recall 40.8%, precision 54.6%,
as in planning). Among pairs, the native break is earlier in 120, in the same
second in 67 and later in 191. Native minus parity: median +1 s, mean +1.2 s;
10th and 90th percentiles -6 s and +9 s.

## The three classes (480 s, counter-day cues)

Each uses the parity date's null and ATR scale, so the three share one measure.
Per-date excess, then the mean over dates.

| Class | Cues | Dates | T (ATR) | t | Without two largest | Points | Day side |
|---|---:|---:|---:|---:|---:|---:|---:|
| Parity cue with a native break | 110 | 38 | +0.651 | 3.91 | +0.527 | +5.98 | 65.5% |
| Parity only | 103 | 38 | +0.376 | 1.33 | +0.133 | +4.51 | 55.3% |
| Native only | 174 | 41 | +0.123 | 0.65 | -0.042 | +1.40 | 52.9% |

All three meet the support floor (3 dates and 10 cues). Native-only leaves out 8
cues on 2026-02-03, where the parity source has no return and so no ATR scale.
Against the native date's own null and scale it has 182 cues on 42 dates:
T +0.127 (t 0.61).

## Planning references (17 of 17 match)

All native-source counts, means and shares reproduce: 295 counter-day cues,
+4.17 points and 59.0% day side; 646 returns, 44.4% continuing.

**Reading note on planning's "native_close" excess.** Its +3.50 points
(t 2.99) reproduces on all six statistics only when native cues are set against
the **parity** date's null. Against the native series' own null the same cues
give **+3.04 points (t 2.76)**. Its median is the upper of the two middle values.

## What it supports

On these dates the larger point estimates belong to cues the parity series
carries, mostly where the native index breaks nearby too. Native-only cues show
little. The class differences were not tested for significance, and these dates
produced the rule. The one decision this diagnostic may inform is which live
series a later forward registration uses: nothing here supports swapping the
parity series for the native index.
