# Additional independent wallet audit

wallet_audit24.py is a post-score acceptance checker,not trading/selection code. It independently
implements the registered controllers in integer paise,checks exact threshold boundaries,ratchets
the protected floor without resetting it,and reconstructs cash/sweeps and daily commitments. It
does not call the trading engine's allowance function. The frozen general verifier is unchanged.

The first supplemental checker was too strict for the declared risk contract:it required every
variable sale charge,even on profitable large sales,to have been reserved from the initial wallet.
Its first refusal was May8,2025:actual all-fee gross spending2198.85 versus maximum risk commitment
2194.85. That assertion was incorrect,not a strategy ledger/cash failure. The original attempt and
trace are retained under _local/wallet-audit24-attempt1.py/.log. No strategy is rescored.

The source risk17 contract,used unchanged throughout the ancestral studies,sets aside full bought
premium and buy fees plus one fixed sell-order fee(and1paise cushion)per lot. It never recycles
sale proceeds into new admission headroom. Variable sale charges are deducted from gross sale
proceeds and are verified nonnegative and no greater than those proceeds. Therefore they cannot
increase loss beyond bought premium,buy charges and fixed exit charges. It is the worst possible
loss commitment that is capped at10000,not the sum of all lifetime sale taxes on profitable exits.

The corrected supplemental checker reconstructs premium,buy fees,fixed sale fees,variable sale
fees and outstanding-lot escrow from individual events. At each event it checks the reconstructed
risk commitment against the recorded maximum and allowance. It separately verifies all variable
sale charges are funded by the sale itself. This clarifies the original plan's shorthand
"premium-plus-fee commitment";it changes no policy,fee,ledger or cash result.

Acceptance/reporting must distinguish this independent-checker correction from the separately
preserved invalid quote diagnostic in DEPTH_ERRATA24.md. Neither changed the main score.
