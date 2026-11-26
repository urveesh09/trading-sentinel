# EN421: returned principal and daily maximum loss are different ledgers

This is a proposed **research contract change**, not a Production fix or permission to loosen a live halt. The existing irrevocable premium ledger remains an unchanged comparison. ₹30000 starting own cash, ₹10000 session loss ceiling, no borrowing, collateral funding, short options, futures positions, top-ups or money from normal F&O.

## Conservative loss-based invariant

Use all-in costs in paise. Allocate an actual buy-order fee once across its filled lots, deterministically preserving every paisa. Match partial sales FIFO and allocate their actual sell-order fee once across sold lots.

- `L`: sum of negative realized **lot** P&L magnitudes, including allocated buy/sell fees. Positive realized lots never reduce `L`.
- `W`: original paid premium plus allocated buy fees for all still-open lots. Do not use their current mark, a stop price, an unrealized profit or a hoped-for fill to reduce it.
- `P`: conservative full-premium/fee reserve for pending buy orders, retained until fill or confirmed cancellation.
- `X`: worst fixed charges for remaining exit orders under the proven at-most-one-order-per-lot exit bound. Variable sale charges are modeled separately and must not exceed the sale's gross proceeds. If the broker tariff/order-count assumption cannot be bounded, admission is unavailable.

Admit only when **L + W + P + X ≤ min(₹10000, the effective continuous-wallet loss allowance)** and actual spendable own-cash/segment credit covers the order and exit escrow. A losing closed lot consumes its actual loss permanently for that day. A confirmed sale releases that lot's original exposure; a submitted/partially unconfirmed sale does not. Entirely writing off every open option must still stay inside the invariant. Partial exits, duplicate/out-of-order fills, disconnects and crash/restart cannot release the same exposure twice.

Campaign-release variation is more conservative: retain its original exposure until the whole campaign is confirmed flat, then replace it by that campaign's realized loss if negative. Partial-sale proceeds cannot create admission room early in that lane. Positive closed campaign P&L never offsets negative campaign losses.

`L` is a gross-loss limit; this is stricter than allowing profitable trades to finance more losses. Do not call it unlimited recycling. A six-campaign/day and twelve-buy-intent/day ceiling prevents unbounded churn; quote capacity, fees and current cash remain independent hard limits. The conservative closed-P&L capital floor and 50% profit sweep do not reset weekly. Daily loss accounting resets only at the next valid session, while the continuous cash/vault/floor persists.

## Spendable cash is a separate constraint

Zerodha documents same-day option-premium credits for new long options in the same segment. That is not authority to spend a projected sale or transfer credit across divisions. Until a verified available-funds/credit classification exists, the conservative paper lane can return **confirmed principal only** and quarantine all newly earned intraday profit. Source: [official premium-credit policy](https://support.zerodha.com/category/trading-and-markets/margins/margin-leverage-and-product-and-order-types/articles/using-options-premium-received), [margin/charges API](https://kite.trade/docs/connect/v3/margins/).

Keep venue/segment credit segregated until broker evidence establishes fungibility. Do not assume BFO/NFO share every credit rule merely because both are equity index options. A live implementation needs verified funds, dated tariff/instruments and rejection handling through the normal review/deployment path. This task makes no live calls.

## Required proof and counterexamples before monetary scoring

1. Independent transition ledger and at least 1000 randomized sequences covering fills/cancels/fees/partial exits/restarts. Derive final total-loss bounds independently of the implementation's admission function.
2. Full-loss-at-every-event adversary: zero every currently open option after each accepted action. Show the actual day's loss plus pending liabilities cannot exceed the declared allowance. Show cash never goes negative and profits do not replenish `L`.
3. Late/double confirmations, split orders versus split exchange fills, an exit that never fills, conflicting sources and missing fee schedules. Unknown means no new entry; exits remain operational.
4. Exact B parity when `controller=LEGACY_TURNOVER`. Do not quietly rescore historical B under the new semantics.
5. Matched source/risk controls: report extra trades, fees, gross losses, tail losses, turnover, true peak open premium, intraday loss and book/vault drawdown. If the new ledger simply funds more losing trades, reject it as a trading improvement even when the accounting proof passes.

The invariant establishes a bounded long-premium research model under its charge/settlement assumptions. It does not establish positive expectancy, perfect stop fills, a broker guarantee or loss-free trading.
