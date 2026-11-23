# Exact implementation and registration semantics

Main proposal72cc487b supplies156 variations186–195. Owner also authorizes five
extra families, registered before financial review:1966 gain-limited addition
variants;1976 realized/marked admission guards;1986 prior-volume allocation
variants;1996 first/second campaign reservations;2008 same/nearer addition
variants. Total188 cells,856 configurations including controls/references,
615 declared effective-policy signatures before cohort routing. Signatures
retain every effective risk/cash/guard/management field; explicit BANK_ALL
hysteresis equivalence is a predeclared alias. Post-score alias audit required.

All existing history exposed. Scope197 NIFTY/63 main SENSEX/24 separate SENSEX
transport; secondary195 union260 dates,nonoverlapping and incomplete history.
No winner is qualified or deployed. Exact dated lot/tick/freeze quantities and
fees unavailable; normalized65/20 lots and existing positive fee model bound.
No new provider calls, source export, Production or live book/config change.

## Shared accounting and controls

Use paise actual cash and irreversible BUY-premium commitment. Reserve the
actual buy fee plus one fixed sell-order fee and one-paise rounding slack per
lot. Every sell event charges its actual fixed+variable fee exactly once;
variable sell expense is funded by proceeds under the verified positive rate
less-than-one model. Fixed sell charges consume escrow; an unspent fixed-fee
reserve can release, purchase commitment cannot. No stop or profitable mark
releases risk. Day cash/commitment invariants hold at every event,including
pending orders and all core/wing/add groups. All fills whole lots,long-only.

Default D=min(day_ceiling*legacy_scale,opening_spendable_cash/3),floored to
paise; defaultceiling10000,legacy drawdown1500/3000/4000. Freeze D for the day.
Only195 tests named wider controllers/fixed cash caps. A 25%-D realized
negative closed-campaign admission guard is common;197 explicitly varies it.
Only fully closed campaign outcomes enter that guard; a wing remains part of
its core campaign. Marked197 uses drawdown from its day's observed close-mark
peak. Guard blocks new risk,never liquidation. Wallet sweep is the existing
50% of positive cumulative new-high profit,floored to one paise so a half-paise
never overdraws the profit sweep; vault excluded from cash. The old floating
round-to-nearest references remain unchanged and separately labelled. An
unresolved position is valued at full premium loss separately from fills and
blocks later chronological admissions without invented reconciliation.

Two primary campaign submissions/day,six BUY child submissions total,three
tranches/campaign. An initial rejection consumes its submission; a rejected
add stage cannot repeatedly chase. Buys underfilled by the declared capacity
are final partial buys; the unfilled remainder cancels rather than acquiring
a future fill for free. No new buy while any sell is pending. Known pending
adds cancel immediately upon exit intention. Core has priority over wing.
Every sell order can fill over later observations but at least one whole lot
per fill; reserved maximum sell orders is therefore one per original lot.

## Reused strategy versus changed capital contract

Cache original parent decision episodes,side,metadata,contract and chase
limit through shipped frozen15/16/14 pure functions. BANK=SHARED on NIFTY and
CROSS on SENSEX; LEASE=exact180:0003 before explicit new management. Thus its
source lease applies only to the NIFTY late sleeve and to SENSEX,not all early
bankers. A192 wing explicitly forces the tail manager even for an early core.
NATIVE=corrected strict native reference. No new entry side forecast invented.

Original selector room/put multipliers are retained for selecting the original
contract/episode. Actual new quantity uses the named cash cap and explicit
ONE/THREE/RESERVE_CAPACITY override,not hidden old three/ten-lot caps,slots or
double-put sizing. A genuine dated exchange freeze would still constrain an
exact execution track,which is unavailable here. The exact old-capital/old
executor references are separately reproduced; new gross-commitment,guard and
fee-rounding contracts are not passed off as old full-day economic parity.

Actual lot IDs and per-tranche prices/fees remain separate. Initial R includes
the new reserve and is immutable. Add permission uses the original filled
core's hypothetical liquidation value,never a reset weighted-average entry.
Common exits manage the original core's technical state and all added lots;
any armed floor also checks actual aggregate campaign net. Added campaigns
use nonsplit baseline management,including upfront/no-add controls. This
keeps an original core from being fully banked while added lots remain with
no valid manager. It does not remove the native split in186's native track.

Multi-lot188 and191 use their explicit partial policies.192 core/wing groups
can exit independently but share one inventory/cash/capacity ledger. Same
contract core/wing initial buys are two charged child orders here,not two
claims on one fill.193 replacement bypasses the ordinary five-minute re-entry
cooldown only for its one fresh registered opportunity; its new cutoff is
min(original end,14:55,flat−4minutes). Replacement proof uses its candidate
contract and new post-exit index/future extremes,not just the old contract.

190 SPEND_MATCH holds the requested strike distance and selects the feasible
whole-lot quantity nearest the original contract's reserve at equal room.
The plan's ambiguous search over all three contracts would always select the
original exactly. This clarification is registered before scoring; actual
spend differences stay visible. Forced-nearer choices clip at current ATM;
missing contracts stay unavailable,no synthetic premium.

189 uses one cash-gain denominator/target. Its MIXED control retains gross
doubling versus a net lease arm,with the same proof/time and post-arm floor.
Arming is processed before cashout. Its lower hysteresis boundary applies
only on a later observation. A modest profitable time decision may continue
with the same fixed JOINT proof in both lease arms;BANK_ALL never continues.
188's chosen remaining net floor is explicit and does not silently become a
different original quarter-R floor.191 reductions leave a whole runner when
possible; a second confirmed damage episode liquidates the remainder.

## Five extra families

196:core starts1250;first arm{.5,1}R;each of at most2 adds capped at2500 AND
{.5,1,2} times original-core current net gain. This is an allocation permission,
not credit against risk. NO_ADD and fixed2500-add controls isolate its value.

197:same LEASE/core5000;admission guard{.10,.25,.50}D crossed on{closed negative
campaign outcomes,drawdown from observed marked day peak}. GUARD_OFF and
same-threshold REALIZED controls. Existing exits unchanged. No resetting D.

198:LEASE initial allowance10000;requested lots capped by{1%,5%,10%} times
minimum recorded completed volume over prior{1,3}minute observations. Never
use future volume to request size. Controls unthrottled and one lot. Actual
next-open capacity is still an explicitly ex-post bar proxy,not exchange proof.

199:BANK;first campaign earmark{.25,.5,.75}D;second fixed remaining share or,
only after banking a profit,also access unspent first earmark. Spent purchase
commitment never returns. UNRESERVED and FIXED_SECOND controls. Tests whether
keeping risk for a later opportunity helps rather than just shrinking all bets.

200:fixed central scout1250/.5R/2500-add;additional contracts{same,one nearer},
cap{.5,1}times original-core net gain,confirmation{1,2}complete readings. Its
common core/exit clock never resets. SAME,NO_GAIN_CAP,NO_ADD controls isolate
contract response versus merely paying for more delta after the move.

## Execution, marks, reproducibility and secondary stress

Completed-bar decisions fill the next eligible open; actual elapsed time,
cutoffs and original flat. Bar volume capacity is shared across ALL orders
in the same contract/bar,including buys and sells,conservatively. Defaults20%.
Source quote/fee functions retained; no passive fill model,quote refresh credit,
subsecond timing or guaranteed stop price. Reserve/cash rechecked at fills.
Current day low-based liquidation marks use actual inventory and all exit
fees;missing quotes are full premium loss marks. Marked book DD is the prior
closed-equity peak versus current day low mark,as explicitly reported,not an
inferred exact intrabar peak sequence. Actual filled cash and unresolved
writeoffs remain separate. Restart snapshots preserve NaN/tuple/rule types,
anchor identity,pending reservations and event order idempotently.

Synthetic cash-translation test proves that outcomes depend on D rather than
opening cash when opening cash>=D: commitment guarantees room<=free cash.
The scorer may reuse a same-policy/day/scenario/D result with every cash field
translated by the opening difference. Independent verifier reconstructs all
events/marks at the translated balances. No parameter or economic path reused
across different D,delays,ticks or capacity scenarios.

Full grid:ordinary/adverse/catastrophe independent days,ordinary/adverse
chronological wallets,one-minute entry and exit delay. Registered secondary
stress panel:first/middle/last and highest-wallet cell per family/index,all
189cells,and screen nominees,plus their matched comparators. Panel cases:
two-minute entry/exit delay,±one/two adverse tick perturbations,and1/5/10%
execution participation. This is a declared panel,not a secretly omitted full
second grid. Each panel ledger gets absolute cash/fee/mark verification.

Source freeze includes every source,criteria,proposal,data/dependency binding,
effective rule,canonical identity and preflight. No candidate financial P&L
review before freeze. Activity preflight counts causal opportunities/affordable
lots,not hypothetical independent trades. Record no-op axes before money.

## Frozen decision checks

Management families187/188/189/191/193/196/200 require10 changed activated
states on10 sessions and2years; other families20 changed funded campaigns
over2years. Monetary event signatures ignore reason labels; modified/removed
campaigns count once via maximum unmatched paths,not twice for old/new copies.
All ordinary/adverse wallets positive,nonhalting and resolved;independent and
wallet gain versus own matched parent;marked DD no worse;recent40 paired>=0;
entry+1 paired>0;net and paired gain positive without their respective best
day;2/3 adjacent one-axis neighbours improve. Also require beating predeclared
static-size controls where present:187UPFRONT,188SELL_ALL,192ALL_CORE,
193LARGER_INITIAL,194FIXED_HIGH,196FIXED_ADD,on net,wallet and DD. At most2
unique DEVELOPMENT nominees across both indices;186 is CAPITAL_SCALING only.
These are descriptive exposed-history screens,not calibrated significance.

Independent money/marks/wallet audits,independent classification/alias audit,
fresh first/middle/last/highest-wallet complete reruns,portable archives and
hashes required. Preserve failed tests/run exits and explicit corrections.
