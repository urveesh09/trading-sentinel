# A1: afternoon coverage on expiry days, not whole-day trading

Owner clarification after planning commit6cb6d977: the goal is useful activity
on more **expiry afternoons**, with P21 plus a causal fallback when it has
no current setup. Morning trading is not required. This supersedes the
midday component of the EN604–613 proposal before implementation or scoring.

* All new source decisions remain 13:00 <= clock <15:00 Asia/Kolkata on
  affirmatively admitted expiry sessions. Liquidation remains15:12/15:14
  or an earlier dated boundary. Do not move those deadlines to find profit.
* EN610 registers afternoon source shadows, not12:00–13:00 observation.
  No old or new morning source is priced or deployed in this delivery.
* EN604–609 and EN611–613 retain their registered mechanism/controls,
  support floors, exposure restrictions and ₹30k/₹10k shared contract.
* The fallback cannot use the future fact that P21 will not trade that day.
  Daily evaluation is required; a mandatory buy/profit is not a test rule.
* Preserve parent policies as controls. Shared-account changes remain
  conditional on supported auxiliary economics and report any displacement.

Implementation is authorized offline in Dev. No new download, Production
export, provider/broker/Telegram call, live book, push or deployment.
The owner waived independent plan review. This does not relabel same-author
test checks as an independent validator verdict.
