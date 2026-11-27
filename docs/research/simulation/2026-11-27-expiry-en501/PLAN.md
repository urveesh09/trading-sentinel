# EN501–EN515 implementation slice

Dev proposal da56f407. Implement EN501–503 in that order, inventory the
received, trade-bar, constituent and event evidence, then open at most two
supported mechanisms. Preserve P21, B, L and exact dated-cost controls.
Treat every old expiry as exposed history.

- EN501 uses archived cadence masks and synthetic outcomes only. Independently
  check attainability, separate the funded-event gate from sequential evidence,
  and report Monte Carlo intervals, conditional null assumptions and time to
  detection. Fix worlds, effects, seeds and error budget before scoring.
- EN502 binds actual contract/lot evidence, ancestry and exact proxy cash.
  Rebuild all orders, trace top dates to the source and available option menu,
  and keep the attested lane absent if tariff, quantity units or availability
  are not verified. Label conditional cost/exposure limits and unknowns.
- EN503 uses a single predeclared contract route per side and decision, with
  whole lots, explicit fees, later executable observations and flat cutoffs.
  Separate hindsight, source availability, missing coverage, and sampled
  receipt-delay diagnostics from policy P&L.
- Candidate EN504/505 work may stop at mechanics on the single retained
  November receipt date. No forecast fit or progression with insufficient dates.
  Downstream families get registry dispositions, without simulated failures.
- Accept only committed freezes, immutable receipts, dispatcher tests, an
  independent cash/causality check, and source/runtime noninterference.
  Keep a per-tested-family results commit and a durable checkpoint.

Rollout is Dev research only. Rollback is a Dev revert of this research slice.
No settings, migration, broker, provider, fresh export, push or deployment.
The 30,000 opening cash, legacy 22,000 floor and 10,000 maximum session
allowance remain distinct. Any lower simulated risk bound is a separate
synthetic policy reservation, including fees, established before outcomes.
