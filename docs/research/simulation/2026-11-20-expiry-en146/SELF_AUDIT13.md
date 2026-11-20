# Source-only study-driver audit, before candidate financial inspection

While the frozen run13 score is running, source review identifies:

1. EN148 continuous wallets correctly call allowance for taper/ceiling/static
   controls, but score_one's independent sessions and bar-delay stresses pass
   the generic2500 budget. For ceiling1250 or fractional static controls this
   does not implement their intended independent day budget. Corrected view
   must use allowance(c,30000,drawdown0) for those day experiments, preserving
   the original outputs and correct wallet paths. No policy/axis is changed.
2. A risk-only taper with ceiling2500 is intentionally identical to the base
   on independent reset days at drawdown0. The uniform nomination's positive
   independent-paired gate is therefore structurally unavailable to that arm.
   Report risk-path comparisons separately; do NOT relax that registered gate
   or claim a new predictive edge because a differently funded wallet improves.
3. EN151 confirms two dated rolling-window OI innovations, with nonzero change
   over their windows. It does not independently verify two new exchange quote
   arrivals or a last-step change in every constituent. Historical minute OI
   cannot prove such event freshness. Limit the claim accordingly; no dealer
   positioning or real-time flow qualification is established.

risk_audit13.py and test_study13.py are separately bound and committed before
running this correction. Correct only independent budget dispatch for EN148;
all candidate parameters, fees, execution, risk brakes and original nomination
rules stay fixed. Re-derive final checks using the corrected independent view,
while retaining the original study/evaluation names. No extra family/search.
