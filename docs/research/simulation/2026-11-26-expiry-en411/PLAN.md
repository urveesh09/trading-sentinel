# Round 38: EN411–EN420 implementation contract

Owner request: implement ten follow-up families after round 37, seeking a materially better expiry book. Dev only; no execution, acquisition, export, push, deployment or Production edits. Starting review commit: 08f51621. This is a new research run, not a modification of frozen ancestors.

## Why reopen these slots

The original reserve required new profitable sources/quotes/models before opening several slots. Round 37 did not establish those prerequisites. The owner now explicitly requests ten further families. This plan **redefines** the reserved questions into ten finite, feasible challenges to B. It does not pretend that missing quote or training evidence has appeared. No neural model or weak auxiliary stream is added. A conditional shadow specification can be delivered but cannot earn prospective qualification on exposed history.

## Ten families, four cells each

| Family | Question | Finite variations | Matched control / lesson |
|---|---|---|---|
| EN411 | Is B's trend/no-chase boundary locally stable? | trend gate .55/.65 × price cap .5%/1.5% | original B (.60,1%); count new wins/losses and parameter plateau, not only best net |
| EN412 | Can a single extra lot amortize fixed fees without full upfront doubling? | maximum initial cap 3500/5000 × round-trip fee/premium hurdle 3%/5% | unchanged B and fixed same-cap/no-add controls; same original contract, quantity-specific actual costs |
| EN413 | Does cancelling aged, directionally broken pending entry protect delayed orders? | maximum age 1/2 observed minutes × adverse displacement 0/.5 lagged noise | B under identical delay; do not claim receipt/queue execution from candles |
| EN414 | Do joint underlying reversals identify early failed B entries? | minimum age 3/5 minutes × net debt .15/.30 initial R | B; two contiguous adverse index/futures readings plus opposing 3-minute move, saved losers vs destroyed recoveries |
| EN415 | Can one conditional extension preserve good lease expirations? | extension 4/8 minutes × joint index/futures efficiency .4/.6 | B, unchanged hard safety, positive cash floor, original 40-minute/15:14 limits; only TIME/LEASE_END15 |
| EN416 | Is a bounded one-lot tail after banking preferable to selling everything? | minimum net .5/1R × tail 4/8 minutes | B; only profitable discretionary full exits, at least two lots, bank all but one, keep safety and .25 of current net as campaign floor |
| EN417 | Should same-side retries wait for new structure after an actual loss? | frozen pre-entry extreme 3/5 minutes × lock duration 15/30 minutes | B; unlock at new extreme, opposite side or timeout; no retrospective loser filter |
| EN418 | Can prior B outcomes inform a modest risk tier? | prior window 60/120 dates × dispersion penalty 0/.5 | B, always-3500 control; at least six funded prior dates, robust mean of ordinary/adverse outcome minus penalty × std; unsupported=2500, never guessed confidence |
| EN419 | Can a reversible size throttle reduce repeated-loss drawdown? | cash floor 20000/22000 × drawdown throttle 2000/4000 | B under same account rule; halve day's allowance after drawdown threshold, no capital reset/top-up; recover only through actual wealth |
| EN420 | Can fixed or prior-only combinations improve a real wallet? | fixed age+damage, fixed fee+tail+throttle, prior-only selection at 60/120 dates | B; prior selection uses only earlier independent days, at least four changed dates and positive incremental outcome under both fills; unsupported=B |

The EN412 and EN418 primary profiles retain B's existing paid additions. Quantity controls disable additions explicitly. EN411 changes source thresholds only; all other entry clocks and original contract selection remain B's. EN420 does not choose the full-panel best cell.

## Execution, risk and comparability

Reuse round 37's frozen offline engine, B settings, original ₹2500 picker and synthetic ordinary/adverse execution. Preserve source, contract, limit, fill, policy and integer quantity identities. Lagged noise excludes the current increment. All decisions use completed observations; fills occur later, stops can gap, pending exits retry, risk remains consumed after a sale.

₹30000 opening own cash, maximum ₹10000 full-premium-plus-fees admission reserve per session, no shorts/margin/top-ups. Report independent sessions and continuous wallets separately. PRIMARY retains the inherited protected floor; AUTHORIZED10 uses the inherited ₹20000 floor ratcheted by 25% of new cash peaks, one-third cash ceiling and 50% profit sweep. EN419's declared floor/throttle applies additionally and never expands the allowance. Vault cash cannot fund trading. Exits run during entry halts. Unresolved inventory blocks later entry and is valued separately.

Main panel: same 197 NIFTY and 63 SENSEX exposed sessions. Same normalized lots (65/20), synthetic spreads/volume capacity and historical fee proxies. These results cannot establish actual dated exchange execution. No new ZIP is read or new forward date claimed. No support-count manipulation or reset makes old data unseen.

Arms: ordinary, adverse, entry+1, exit+1, extra half spread, 5% volume participation, OHLC catastrophe. Continuous PRIMARY/AUTHORIZED10 under ordinary/adverse. At least one all-premium-loss bound per funded day. All full paths are reported; common entry sets are separately compared because adverse fills can refuse losing trades.

## Audit and acceptance

Before scoring: audit round-37 source/input/output hashes and matched B control, test every family through actual dispatcher, funded/nonfill/unresolved/restart branches, callback cleanup, causal prefix, exact fee and daily reserve accounting. Freeze code/configuration/tests in Git before score. Do not print new score totals in smoke tests. Preserve failures, fix only demonstrated implementation defects with an explicit new freeze.

After scoring: independently reconstruct every order's fee, premium, inventory, chronology, fill proxy, capacity and cash; daily net and continuous wallet/vault arithmetic; re-evaluate rule traces without calling the trading hook; fresh-process reruns across all families; stress and hash archive/restore. Do not describe bookkeeping as a complete independent alpha-model audit. All remaining omissions must be listed.

Development successor screen: positive continuous result under both fills, incremental gain over B under both fills, marked drawdown no worse than B, no worse 10% date expected shortfall, at least 12 changed dates, no dependence on just the best two incremental dates, and positive delayed-entry continuous net. Also report a separately labelled capital alternative with gain at higher drawdown. No retrospective candidate is prospectively qualified. No result can justify a forced successor or every-expiry profitability.

## Files, rollout and remaining work

All code/outputs live in this folder; `_local` compressed ledgers ignored, content hashes and reports tracked. No runtime schema/config migration. Rollback means stop using this research adapter; production unchanged. Source atlas regenerated before implementation commit. Update four root guide prefixes while preserving unrelated dirty tails; verify after each commit. Full runtime suite not required for isolated research code, but meaningful mechanics, parity, reruns, stress and financial checks are required. Report exact commands, failures, environment, commits, exposure, limits and next steps.
