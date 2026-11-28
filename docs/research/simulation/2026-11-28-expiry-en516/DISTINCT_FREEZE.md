## EN521 repeated-display confirmation correction (2026-11-28)

The original confirmation accepted an advanced exchange stamp even when the
displayed bid and ask books were identical. That conflicts with the required
independent confirmation. Retain the original results and freeze an exact
threshold, risk and exit match requiring change in the displayed book at
confirmation. This is a correction on the same exposed date, with the
separately frozen fee stress included. Distinct snapshots are still not a
claim of exchange order IDs or actual replenishment.
