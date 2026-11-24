# Final verification and scope ledger — rounds27/28

## Executed

- R27 source freeze c35a893d; R28 source freeze b12f92a5. Each precedes its score-start receipt.
- Main fifteen family grids99 cells plus five follow-up grids28 cells; 24 primary financial
  cells lack eligible quote evidence. All registered configurations retained, including aliases.
- 25 +9 mechanics/prefix/restart tests;27 parameterized synthetic quote-policy checks.
- 8 +17 complete archived reference comparisons. The latter includes three correct S60L cohorts.
- Financial files488 +137 =625. Separate reconstruction covers304,919 fee events,
  1,419,739 marks and721,071 per-day reconstructions across independent/delay/wallet arms.
- Sixteen complete funded-day reruns in fresh Python processes match exactly.
- Independent integer day-boundary audit:1,250 wallet paths,160,238 days, checking controller
  allowance, protected-floor ratchet, withdrawal sweep, cash continuity, carry latch and marked DD.
- Old260 array hashes and supplied native SQLite hash match the earlier frozen inputs.
- Acting spread, entry/sell/joint delay, lower participation (main), no-exit (follow-up) and
  funded pending-entry/fill/pending-sale restarts. Exact case counts are in the stress receipts.
- Physical archive restore of all625 ledger files, hashes exact. Archives remain ignored/local.

## Corrections and preserved failures

1. R27 verifier native-loader namespace: verify27b; preserved preaudit27.log failure.
2. R27 verifier reading a trimmed group anchor: verify27c adds a shallow audit view; no stored
   ledger mutation. Original failed verify27.log and frozen source retained.
3. R27 EN292 used inherited EARLY instead of required LEASE. Financial arithmetic passes, but
   its L-integration interpretation is quarantined. All12 affected cell/control configurations
   plus matched reference on all three cohorts were re-frozen/replayed as LEASE_V2 in R28.
   No original source/ledger was edited and no new family slot was consumed by the repair.
4. R28 reference-router omission for COST/EARLY caught by pre-freeze parity and fixed before
   any R28 score; failed parity28.log retained. Final17 reference comparisons pass.
5. Markdown trailing EOF blank line removed from generated anatomy for Git whitespace checks;
   numeric tables/JSON and financial ledgers unchanged.
6. Quote-only primitive review found an IOC could accept a much later first fresh packet.
   New quote_execution27b bounds that evidence to arrival+2s and fails closed on missing inputs;
   four added boundary checks and27 repeated parameterized checks pass. No financial row used
   the quote-only primitive, so no result changed. Frozen original source is retained.

## Important boundaries / differences from the broad proposal

- Quarter-second quote skew/order lifetime cannot be financially established on minute data.
  Quote-only functions are mechanically implemented/tested; the exported depth day has no
  inherited L event. No full observed L quote-lifecycle claim is made for those cells.
- Native clocks are one-second candle proxies with assumed capacity, not quote fills. Only
  three exposed dates; one funded new campaign. A zero-entry date does not validate execution.
- The cost projection uses fixed one-lot friction. The EN289 random veto is ex-ante25%, not an
  exact activity-matched null. Added-lot upfront controls can be affordability-limited. These
  cannot establish isolated equal-exposure predictive improvements.
- Full100-seed searched-null/false-alarm/power qualification from the broad proposal was not
  performed. No family p-value, significance or statistical successor is claimed. The tables
  are development screens on fully exposed dates; no window was relabeled untouched.
- No complete second signal engine; independently rebuilt money/marks and selected predicates,
  archived parity and prefix tests have stated scope. No full runtime/application suite run.
- Four owned daily campaign slots still use the inherited one-active-campaign engine. The
  retrospective opportunity counts do not calculate causal missed profits. Concurrent books
  would require a separate implementation and shared-risk lifecycle test.
- Constant normalized lot/cost assumptions are not verified dated historical tradability.
  No real-money order or passive queue fill is proven by these backtests or paper mechanics.

## State / remaining evidence

No strategy promoted, pushed or deployed. Dev research only, normal F&O/expiry runtime and
Production untouched, no configuration/migration. Remaining for any qualification: actual
executable acquisition evidence and genuinely prospective expiries under a separate registration.
No deployment or capital increase is authorized by a favorable cell in these reports.
