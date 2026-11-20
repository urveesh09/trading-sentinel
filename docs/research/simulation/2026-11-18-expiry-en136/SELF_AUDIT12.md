# Driver self-audit recorded before inspecting candidate money

Original one-shot score is running against immutable freeze fde5939d. No
candidate P&L has been read or used to change any rule/parameter. The following
issues were identified from source and outcome-blind preflight alone:

1. Mixed EN140 geometry has fewer than the proposed five distinct feasible
basket states. The generic driver still computes those nominal-cell outcomes;
these cannot be interpreted as a supported interaction or nominated. Preserve
their raw ledger and flag the preflight protocol shortfall; do not claim it was
a successful test of mixed convexity. Single-child controls are separate.
2. EN144's driver starts its reported book at date60 even though the first
supported fit is later. Its raw history therefore includes fallback dates. A
learning verdict must evaluate from the first supported fit, with S/T fixed
comparators on exactly the same dates/wallet, and require at least60 post-fit
dates. In addition to wallet superiority, require paired net improvement over
BOTH S and T. Do not silently replace or erase the original fallback-inclusive
score. Correct only this evaluation population in a registered successor driver;
all family axes, training support, policy code, model labels/seeds, costs,
brakes and thresholds remain pinned. No outcome-selected start date.
3. The price-only transport helper enumerates dates with rows; a completely
empty intended date would disappear from its exclusion list. Its successor must
enumerate expected manifest expiry dates, report no-option dates and the timed-out
contract, retain the exact three predeclared price-only controls, and never
turn the all-zero SENSEX OI into a usable signal.

Corrective procedure: finish and preserve the raw score; freeze/commit the
small corrective driver and its tests before executing the corrected controller
population or opening new transport outcomes. Reuse unchanged policy ledgers,
not a second parameter search. Report original and corrected evaluation names,
commands and receipts. If source-only or verification issues remain, do not
nominate a policy on them. This note is not a new strategy family or extra grid.
