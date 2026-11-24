# Effective research contract before money

The100 primary grids retain the registered axes. Controls include the nine EN247 NATIVE_CONTEXT
cells and the six EN257 FROZEN_OI cells in addition to the proposed ablations. There are466 total
configurations. All are research-only. No original source or runtime module is edited.

## Clarifications / changes registered before results

1. **Context sampling.** Counts on the known Nov17 development tape showed1440 decision points,
   12 joint impulses, but zero ten-minute five-second-path efficiency readings above0.55. A direct
   port of a minute-path threshold would be a different, much stronger gate. Therefore the main
   seconds-entry families use the latest fully completed **minute** context (W5/10/20), and genuine
   five-second impulses, with no earlier context time backdating. The original native-path ER design
   remains the named EN247 NATIVE_CONTEXT control. This change uses counts, not financial outcomes.
2. **Clocks.** A source second stamped c is assumed to cover[c,c+1). Since provider candle stamp/
   receipt semantics cannot establish precise live availability, feature readiness is c+2. A native
   order first tries an actual observed opening price no earlier than readiness+1s (index due+3).
   The main decision grid is5s; parent's completed-minute decisions retain their minute schedule.
   Hard-flat intentions remain scheduled by15:14, sales retry only before15:30. That conservative
   cutoff avoids unverified later auction fills; it is not an official settlement verification.
3. **Native feature ages.** Bounded as-of observations may support a feature, tagged with age since
   interval end including receipt lag. They never supply execution volume or a fill. Actual future
   execution candles are held separately, and shared per-candle capacity cannot be reused. Default
   native feature-age cap5s; EN251 explicitly constructs2/5/20s feature views.
4. **Parent bridge.** Rebuild minute OHLCV from actual observations and use the unchanged frozen
   parent signal/threshold/picker functions. NIFTY OI reference thresholds use only the old prior
   sessions, not the reserved day. Universe remains the supplied42 series, including absent series.
   No claim that this derived-minute baseline equals operational quotes or independent provider
   minute bars. New-second entry and later-second execution are different evidence from old minute
   history. Initializer omits unused legacy31-row response hooks, avoiding treating31seconds as31minutes;
   actual open/sell/safety/lease functions and the paise ledger are reused.
5. **Old evidence.** EN246 is minute-exact. EN247, EN255, EN257 and the relevant EN260 OFF cells
   have separate explicitly labelled minute analogues. Other native-time families are unavailable on
   the old minute cohort, rather than interpolated. A sub-minute waiting rule never gains a fictitious
   intra-minute fill. Native full-grid development is Nov17 initially, then Nov19/Nov23 only after the
   preselected central study is scored once and those dates are declared exposed.
6. **Qualification.** Tiny native support cannot qualify a strategy. The primary new-date mechanism
   remains EN247 central W10/age300, main completed-minute-context interpretation, with controls.
   No selection of the best new-date cell can be described as fresh validation. Prior external exposure
   is unknown. All results on the197/63 old cohorts and the later new-date grids are development.
7. **Control support.** Availability thinning probabilities are trained from counts only (first60 old
   sessions per index or Nov17 native development), stored before scoring. No financial threshold is
   fitted. The SMALL add control is fixed1250, an approximate spending control, **not exact average
   exposure matching**. Any claim that stress-based sizing adds information must disclose this gap.
8. **OI.** CHANGE uses the exact EN87 component algebra, on a declared3-minute window and excluding
   the selected strike; LEVEL uses put-minus-call/sum, zero sign threshold. FROZEN_OI retains the
   original15-minute representation and prior-history quantile as a distinct control. No inference
   of buyer/seller initiation or dealer gamma. SENSEX OI studies unavailable.
9. **Missing data / partial dates.** Nov9 remains partial, with40 catalogued options lacking afternoon
   observations. It is not counted as a complete expiry backtest or silently filled. SENSEX Nov23 uses
   Nov26 options and is excluded from the expiry study, not pooled with0DTE. Normal F&O is untouched.
10. **Execution.**20% candle-volume participation is an inherited model capacity assumption, not depth
    or actual book liquidity. Stops are completed-observation decisions with later fills, not guaranteed
    touch fills. Same-bin ambiguity and jump/capacity/delay bounds are reported as stresses. EN259's
    execution-style P&L remains DEPTH_UNAVAILABLE; only observation-rate/marketable-candle timing
    diagnostics can run. Dated-master lot/fee replay is unavailable; normalized65/20 comparison separate.
11. **Risk / allocation.** Every funded/pending purchase reserves full premium plus fees. No financing
    from marks, no recycling after sales, six submissions, two adds, Rs10000 day ceiling, own cash,
    50% sweep. Legacy primary; protected22000/0.25 diagnostic matches both candidate and control.
    New streams cannot add, and retain their own exit split setting; parent settings/sleeves preserved.
12. **Restart.** The inherited Rule encoder loses tuple types inside dataclasses. The new version
    recursively encodes/restores them so full record equality across a JSON restart is testable. This
    changes research serialization only, not ancestor/runtime files or cash behavior.
13. **Episode identity.** Pullback/reversal watches arm once per context episode, not anew on every
    repeated CUSUM burst. NO_HOLD is a structurally redundant control while retracement is capped
    below100%; it is retained and labelled as an alias rather than falsely credited with a new effect.
    Compression chooses its direction at the first simultaneous range crossing, not by hindsight.
14. **Repeated study dates.** After the one central reserved-date comparison, the whole frozen grid
    on those dates is explicitly exposed development. The chronological three-session account is
    separately replayed, not a sum of independently restarted accounts and never appended to the
    different-fidelity197/63 history as if the intervening missing dates had been simulated.

## Files / evidence

round24/families24: namespaces, immutable registry and settings. data24/clock24: native observations,
bounded feature views, completed-minute bridge and elapsed clocks. signals24: causal setup families.
engine24: versioned engine22 copy with inert hooks; inventory24/manage24/decisions24/hooks24:
native clock, safety/lease, failures, stress sizing, retries and allocation. run24: guards, parity,
counts calibration, phase zero, freeze and one scoring. test24: synthetic/prefix acceptance. verify24:
separate finance/mark/capacity/clock/wallet identities and selected local predicates. No network code.

Full source/receipt/data manifests bind the exact version. Final report must list which questions were
answerable, which controls or supports were weak, all failed runs and whether any replay was corrected.
