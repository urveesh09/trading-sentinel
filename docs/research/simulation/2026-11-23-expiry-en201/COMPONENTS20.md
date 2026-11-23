# Round 20 component contrasts (every cell against its matched comparator)

Paired = independent adverse sessions, candidate minus comparator. Tickets = campaigns matched by session and campaign order; a changed ticket has a different fill path. Core/add deltas split the changed tickets into the original position and the added tranches.

## EN201:0001|NIFTY — {"allowance": 4000, "use": 0.25, "profile": "INITIAL_ONLY"} vs LEGACY
Status **FAIL**, phase zero ACTIVE. Failed checks: delay, neighbours, paired, paired_without_best.
Paired -149,434 (without best -153,132, without best two -156,065); 37 changed campaigns on 35 sessions ['2023', '2024', '2025', '2026']; activated states 0. By year {'2023': -2021.79, '2024': -132252.83, '2025': -28127.74, '2026': 12968.36}. Wallet Δ 14,317, DD Δ -3,309.
Tickets: 23 changed (Δ -124,473: core -124,473, adds 0; on comparator losers 31,507, on comparator winners -155,980); 0 added (0); 14 removed (24,961).
Best: 2024-02-29 3,698 (STOP→STOP); 2023-06-15 2,933 (STOP→STOP); 2024-01-11 2,796 (STOP→STOP). Worst: 2024-03-28 -110,066 (FLAT_TIME→FLAT_TIME); 2024-06-27 -15,789 (LEASE_END15→LEASE_END15); 2025-08-07 -8,668 (TARGET→TARGET).

## EN201:0001|SENSEX — {"allowance": 4000, "use": 0.25, "profile": "INITIAL_ONLY"} vs LEGACY
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, recent, support, wallet, without_best.
Paired -37,598 (without best -41,212, without best two -41,752); 6 changed campaigns on 6 sessions ['2025', '2026']; activated states 0. By year {'2025': -30840.22, '2026': -6758.04}. Wallet Δ -26,165, DD Δ -3,746.
Tickets: 1 changed (Δ -13,720: core -13,720, adds 0; on comparator losers 0, on comparator winners -13,720); 0 added (0); 5 removed (23,878).
Best: 2025-09-25 -13,720 (LEASE_END15→LEASE_END15). Worst: 2025-09-25 -13,720 (LEASE_END15→LEASE_END15).

## EN201:0002|NIFTY — {"allowance": 4000, "use": 0.25, "profile": "STAGED"} vs LEGACY
Status **FAIL**, phase zero ACTIVE. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, wallet.
Paired -42,541 (without best -43,727, without best two -44,656); 37 changed campaigns on 35 sessions ['2023', '2024', '2025', '2026']; activated states 0. By year {'2023': -1480.17, '2024': -37414.49, '2025': -7800.44, '2026': 4154.14}. Wallet Δ -44,257, DD Δ -3,147.
Tickets: 23 changed (Δ -33,450: core -31,221, adds -2,230; on comparator losers 7,734, on comparator winners -41,185); 0 added (0); 14 removed (9,091).
Best: 2024-07-18 1,136 (STOP→TARGET); 2024-02-29 925 (STOP→STOP); 2025-03-06 685 (STOP→STOP). Worst: 2024-03-28 -27,516 (FLAT_TIME→FLAT_TIME); 2024-06-27 -4,401 (LEASE_END15→LEASE_END15); 2023-06-22 -2,845 (TARGET→TARGET).

## EN201:0002|SENSEX — {"allowance": 4000, "use": 0.25, "profile": "STAGED"} vs LEGACY
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, recent, support, wallet, without_best.
Paired -10,276 (without best -11,513, without best two -11,724); 6 changed campaigns on 6 sessions ['2025', '2026']; activated states 0. By year {'2025': -7899.02, '2026': -2377.35}. Wallet Δ -10,276, DD Δ -1,368.
Tickets: 1 changed (Δ -2,287: core -2,287, adds 0; on comparator losers 0, on comparator winners -2,287); 0 added (0); 5 removed (7,990).
Best: 2025-09-25 -2,287 (LEASE_END15→LEASE_END15). Worst: 2025-09-25 -2,287 (LEASE_END15→LEASE_END15).

## EN201:0003|NIFTY — {"allowance": 4000, "use": 0.5, "profile": "INITIAL_ONLY"} vs LEGACY
Status **FAIL**, phase zero ACTIVE. Failed checks: delay, neighbours, paired, paired_without_best.
Paired -125,682 (without best -128,918, without best two -131,459); 37 changed campaigns on 35 sessions ['2023', '2024', '2025', '2026']; activated states 0. By year {'2023': -1895.73, '2024': -111198.62, '2025': -23683.14, '2026': 11095.65}. Wallet Δ 28,448, DD Δ -2,293.
Tickets: 36 changed (Δ -126,675: core -126,675, adds 0; on comparator losers 33,180, on comparator winners -159,856); 0 added (0); 1 removed (-993).
Best: 2024-02-29 3,236 (STOP→STOP); 2023-06-15 2,542 (STOP→STOP); 2024-01-11 2,490 (STOP→STOP). Worst: 2024-03-28 -91,722 (FLAT_TIME→FLAT_TIME); 2024-06-27 -13,816 (LEASE_END15→LEASE_END15); 2024-02-22 -7,908 (TARGET→TARGET).

## EN201:0003|SENSEX — {"allowance": 4000, "use": 0.5, "profile": "INITIAL_ONLY"} vs LEGACY
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -31,529 (without best -34,501, without best two -34,912); 6 changed campaigns on 6 sessions ['2025', '2026']; activated states 0. By year {'2025': -25818.18, '2026': -5710.37}. Wallet Δ -22,382, DD Δ -3,104.
Tickets: 6 changed (Δ -31,529: core -31,529, adds 0; on comparator losers 3,383, on comparator winners -34,912); 0 added (0); 0 removed (0).
Best: 2025-08-19 2,972 (STOP→STOP); 2026-01-01 411 (TIME→TIME); 2025-12-04 -5,662 (LEASE_END15→LEASE_END15). Worst: 2025-10-09 -11,696 (FLAT_TIME→FLAT_TIME); 2025-09-25 -11,433 (LEASE_END15→LEASE_END15); 2026-05-27 -6,121 (LEASE_END15→LEASE_END15).

## EN201:0004|NIFTY — {"allowance": 4000, "use": 0.5, "profile": "STAGED"} vs LEGACY
Status **FAIL**, phase zero ACTIVE. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, wallet.
Paired -18,789 (without best -19,763, without best two -20,425); 35 changed campaigns on 33 sessions ['2023', '2024', '2025', '2026']; activated states 0. By year {'2023': -1354.11, '2024': -16360.28, '2025': -3355.84, '2026': 2281.43}. Wallet Δ -30,126, DD Δ -2,132.
Tickets: 34 changed (Δ -19,782: core -16,467, adds -3,316; on comparator losers 4,830, on comparator winners -24,612); 0 added (0); 1 removed (-993).
Best: 2026-03-02 974 (TRAIL→TRAIL); 2024-02-29 462 (STOP→STOP); 2026-09-01 441 (STOP→STOP). Worst: 2024-03-28 -9,172 (FLAT_TIME→FLAT_TIME); 2024-06-27 -2,427 (LEASE_END15→LEASE_END15); 2024-07-18 -2,418 (TARGET→TARGET).

## EN201:0004|SENSEX — {"allowance": 4000, "use": 0.5, "profile": "STAGED"} vs LEGACY
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -4,207 (without best -4,801, without best two -4,883); 5 changed campaigns on 5 sessions ['2025', '2026']; activated states 0. By year {'2025': -2876.98, '2026': -1329.68}. Wallet Δ -6,493, DD Δ -726.
Tickets: 5 changed (Δ -4,207: core -4,019, adds -188; on comparator losers 677, on comparator winners -4,883); 0 added (0); 0 removed (0).
Best: 2025-08-19 594 (STOP→STOP); 2026-01-01 82 (TIME→TIME); 2025-12-04 -1,132 (LEASE_END15→LEASE_END15). Worst: 2025-10-09 -2,339 (FLAT_TIME→FLAT_TIME); 2026-05-27 -1,412 (LEASE_END15→LEASE_END15); 2025-12-04 -1,132 (LEASE_END15→LEASE_END15).

## EN201:0005|NIFTY — {"allowance": 4000, "use": 1.0, "profile": "INITIAL_ONLY"} vs LEGACY
Status **FAIL**, phase zero ACTIVE. Failed checks: delay, neighbours, paired, paired_without_best.
Paired -76,191 (without best -78,059, without best two -79,908); 37 changed campaigns on 35 sessions ['2023', '2024', '2025', '2026']; activated states 0. By year {'2023': -1342.76, '2024': -67691.2, '2025': -14319.94, '2026': 7162.64}. Wallet Δ 32,547, DD Δ -1,317.
Tickets: 36 changed (Δ -77,185: core -77,185, adds 0; on comparator losers 21,109, on comparator winners -98,293); 0 added (0); 1 removed (-993).
Best: 2024-01-11 1,868 (STOP→STOP); 2024-02-29 1,849 (STOP→STOP); 2023-06-15 1,564 (STOP→STOP). Worst: 2024-03-28 -55,033 (FLAT_TIME→FLAT_TIME); 2024-06-27 -7,895 (LEASE_END15→LEASE_END15); 2024-02-22 -5,272 (TARGET→TARGET).

## EN201:0005|SENSEX — {"allowance": 4000, "use": 1.0, "profile": "INITIAL_ONLY"} vs LEGACY
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -18,917 (without best -20,701, without best two -20,947); 6 changed campaigns on 6 sessions ['2025', '2026']; activated states 0. By year {'2025': -15490.91, '2026': -3426.23}. Wallet Δ -12,057, DD Δ -1,783.
Tickets: 6 changed (Δ -18,917: core -18,917, adds 0; on comparator losers 2,030, on comparator winners -20,947); 0 added (0); 0 removed (0).
Best: 2025-08-19 1,783 (STOP→STOP); 2026-01-01 246 (TIME→TIME); 2025-12-04 -3,397 (LEASE_END15→LEASE_END15). Worst: 2025-10-09 -7,017 (FLAT_TIME→FLAT_TIME); 2025-09-25 -6,860 (LEASE_END15→LEASE_END15); 2026-05-27 -3,673 (LEASE_END15→LEASE_END15).

## EN201:0006|NIFTY — {"allowance": 4000, "use": 1.0, "profile": "STAGED"} vs LEGACY
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, support, wallet.
Paired -2,684 (without best -3,157, without best two -3,157); 7 changed campaigns on 7 sessions ['2023', '2024', '2025']; activated states 1. By year {'2023': -277.56, '2024': -2597.01, '2025': 190.62, '2026': 0.0}. Wallet Δ -2,678, DD Δ -1,137.
Tickets: 7 changed (Δ -2,684: core -333, adds -2,351; on comparator losers 473, on comparator winners -3,157); 0 added (0); 0 removed (0).
Best: 2025-11-11 473 (STOP→STOP); 2025-06-12 -26 (TIME→TIME); 2025-09-02 -257 (TARGET→TARGET). Worst: 2024-07-18 -1,611 (TARGET→TARGET); 2024-08-08 -532 (TARGET→TARGET); 2024-06-27 -454 (LEASE_END15→LEASE_END15).

## EN201:0006|SENSEX — {"allowance": 4000, "use": 1.0, "profile": "STAGED"} vs LEGACY
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -188 (without best -188, without best two -188); 1 changed campaigns on 1 sessions ['2026']; activated states 0. By year {'2025': 0.0, '2026': -187.6}. Wallet Δ -188, DD Δ 0.
Tickets: 1 changed (Δ -188: core 0, adds -188; on comparator losers 0, on comparator winners -188); 0 added (0); 0 removed (0).
Best: 2026-05-27 -188 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -188 (LEASE_END15→LEASE_END15).

## EN201:0007|NIFTY — {"allowance": 8000, "use": 0.25, "profile": "INITIAL_ONLY"} vs LEGACY
Status **FAIL**, phase zero ACTIVE. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best.
Paired -125,682 (without best -128,918, without best two -131,459); 37 changed campaigns on 35 sessions ['2023', '2024', '2025', '2026']; activated states 0. By year {'2023': -1895.73, '2024': -111198.62, '2025': -23683.14, '2026': 11095.65}. Wallet Δ 29,883, DD Δ -1,315.
Tickets: 36 changed (Δ -126,675: core -126,675, adds 0; on comparator losers 33,180, on comparator winners -159,856); 0 added (0); 1 removed (-993).
Best: 2024-02-29 3,236 (STOP→STOP); 2023-06-15 2,542 (STOP→STOP); 2024-01-11 2,490 (STOP→STOP). Worst: 2024-03-28 -91,722 (FLAT_TIME→FLAT_TIME); 2024-06-27 -13,816 (LEASE_END15→LEASE_END15); 2024-02-22 -7,908 (TARGET→TARGET).

## EN201:0007|SENSEX — {"allowance": 8000, "use": 0.25, "profile": "INITIAL_ONLY"} vs LEGACY
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -31,529 (without best -34,501, without best two -34,912); 6 changed campaigns on 6 sessions ['2025', '2026']; activated states 0. By year {'2025': -25818.18, '2026': -5710.37}. Wallet Δ -22,382, DD Δ -3,104.
Tickets: 6 changed (Δ -31,529: core -31,529, adds 0; on comparator losers 3,383, on comparator winners -34,912); 0 added (0); 0 removed (0).
Best: 2025-08-19 2,972 (STOP→STOP); 2026-01-01 411 (TIME→TIME); 2025-12-04 -5,662 (LEASE_END15→LEASE_END15). Worst: 2025-10-09 -11,696 (FLAT_TIME→FLAT_TIME); 2025-09-25 -11,433 (LEASE_END15→LEASE_END15); 2026-05-27 -6,121 (LEASE_END15→LEASE_END15).

## EN201:0008|NIFTY — {"allowance": 8000, "use": 0.25, "profile": "STAGED"} vs LEGACY
Status **FAIL**, phase zero ACTIVE. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, wallet.
Paired -18,789 (without best -19,763, without best two -20,425); 35 changed campaigns on 33 sessions ['2023', '2024', '2025', '2026']; activated states 0. By year {'2023': -1354.11, '2024': -16360.28, '2025': -3355.84, '2026': 2281.43}. Wallet Δ -28,691, DD Δ -1,154.
Tickets: 34 changed (Δ -19,782: core -16,467, adds -3,316; on comparator losers 4,830, on comparator winners -24,612); 0 added (0); 1 removed (-993).
Best: 2026-03-02 974 (TRAIL→TRAIL); 2024-02-29 462 (STOP→STOP); 2026-09-01 441 (STOP→STOP). Worst: 2024-03-28 -9,172 (FLAT_TIME→FLAT_TIME); 2024-06-27 -2,427 (LEASE_END15→LEASE_END15); 2024-07-18 -2,418 (TARGET→TARGET).

## EN201:0008|SENSEX — {"allowance": 8000, "use": 0.25, "profile": "STAGED"} vs LEGACY
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -4,207 (without best -4,801, without best two -4,883); 5 changed campaigns on 5 sessions ['2025', '2026']; activated states 0. By year {'2025': -2876.98, '2026': -1329.68}. Wallet Δ -6,493, DD Δ -726.
Tickets: 5 changed (Δ -4,207: core -4,019, adds -188; on comparator losers 677, on comparator winners -4,883); 0 added (0); 0 removed (0).
Best: 2025-08-19 594 (STOP→STOP); 2026-01-01 82 (TIME→TIME); 2025-12-04 -1,132 (LEASE_END15→LEASE_END15). Worst: 2025-10-09 -2,339 (FLAT_TIME→FLAT_TIME); 2026-05-27 -1,412 (LEASE_END15→LEASE_END15); 2025-12-04 -1,132 (LEASE_END15→LEASE_END15).

## EN201:0009|NIFTY — {"allowance": 8000, "use": 0.5, "profile": "INITIAL_ONLY"} vs LEGACY
Status **FAIL**, phase zero ACTIVE. Failed checks: beats_wide, delay, drawdown, neighbours, paired, paired_without_best.
Paired -76,191 (without best -78,059, without best two -79,908); 37 changed campaigns on 35 sessions ['2023', '2024', '2025', '2026']; activated states 0. By year {'2023': -1342.76, '2024': -67691.2, '2025': -14319.94, '2026': 7162.64}. Wallet Δ 55,761, DD Δ 682.
Tickets: 36 changed (Δ -77,185: core -77,185, adds 0; on comparator losers 21,109, on comparator winners -98,293); 0 added (0); 1 removed (-993).
Best: 2024-01-11 1,868 (STOP→STOP); 2024-02-29 1,849 (STOP→STOP); 2023-06-15 1,564 (STOP→STOP). Worst: 2024-03-28 -55,033 (FLAT_TIME→FLAT_TIME); 2024-06-27 -7,895 (LEASE_END15→LEASE_END15); 2024-02-22 -5,272 (TARGET→TARGET).

## EN201:0009|SENSEX — {"allowance": 8000, "use": 0.5, "profile": "INITIAL_ONLY"} vs LEGACY
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -18,917 (without best -20,701, without best two -20,947); 6 changed campaigns on 6 sessions ['2025', '2026']; activated states 0. By year {'2025': -15490.91, '2026': -3426.23}. Wallet Δ -9,770, DD Δ -1,652.
Tickets: 6 changed (Δ -18,917: core -18,917, adds 0; on comparator losers 2,030, on comparator winners -20,947); 0 added (0); 0 removed (0).
Best: 2025-08-19 1,783 (STOP→STOP); 2026-01-01 246 (TIME→TIME); 2025-12-04 -3,397 (LEASE_END15→LEASE_END15). Worst: 2025-10-09 -7,017 (FLAT_TIME→FLAT_TIME); 2025-09-25 -6,860 (LEASE_END15→LEASE_END15); 2026-05-27 -3,673 (LEASE_END15→LEASE_END15).

## EN201:0010|NIFTY — {"allowance": 8000, "use": 0.5, "profile": "STAGED"} vs LEGACY
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_wide, delay, drawdown, neighbours, paired, paired_without_best, support, wallet.
Paired -2,684 (without best -3,157, without best two -3,157); 7 changed campaigns on 7 sessions ['2023', '2024', '2025']; activated states 1. By year {'2023': -277.56, '2024': -2597.01, '2025': 190.62, '2026': 0.0}. Wallet Δ -3,993, DD Δ 875.
Tickets: 7 changed (Δ -2,684: core -333, adds -2,351; on comparator losers 473, on comparator winners -3,157); 0 added (0); 0 removed (0).
Best: 2025-11-11 473 (STOP→STOP); 2025-06-12 -26 (TIME→TIME); 2025-09-02 -257 (TARGET→TARGET). Worst: 2024-07-18 -1,611 (TARGET→TARGET); 2024-08-08 -532 (TARGET→TARGET); 2024-06-27 -454 (LEASE_END15→LEASE_END15).

## EN201:0010|SENSEX — {"allowance": 8000, "use": 0.5, "profile": "STAGED"} vs LEGACY
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -188 (without best -188, without best two -188); 1 changed campaigns on 1 sessions ['2026']; activated states 0. By year {'2025': 0.0, '2026': -187.6}. Wallet Δ -188, DD Δ 0.
Tickets: 1 changed (Δ -188: core 0, adds -188; on comparator losers 0, on comparator winners -188); 0 added (0); 0 removed (0).
Best: 2026-05-27 -188 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -188 (LEASE_END15→LEASE_END15).

## EN201:0011|NIFTY — {"allowance": 8000, "use": 1.0, "profile": "INITIAL_ONLY"} vs LEGACY
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: beats_wide, delay, drawdown, neighbours, paired, paired_without_best, support.
Paired -1,946 (without best -2,419, without best two -2,419); 2 changed campaigns on 2 sessions ['2024', '2025']; activated states 0. By year {'2023': 0.0, '2024': -2419.23, '2025': 473.1, '2026': 0.0}. Wallet Δ 67,367, DD Δ 2,842.
Tickets: 2 changed (Δ -1,946: core -1,946, adds 0; on comparator losers 473, on comparator winners -2,419); 0 added (0); 0 removed (0).
Best: 2025-11-11 473 (STOP→STOP); 2024-07-18 -2,419 (TARGET→TARGET). Worst: 2024-07-18 -2,419 (TARGET→TARGET).

## EN201:0011|SENSEX — {"allowance": 8000, "use": 1.0, "profile": "INITIAL_ONLY"} vs LEGACY
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: beats_wide, delay, drawdown, neighbours, paired, paired_without_best, support.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 4,573, DD Δ 264.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN201:0012|NIFTY — {"allowance": 8000, "use": 1.0, "profile": "STAGED"} vs LEGACY
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: beats_wide, delay, drawdown, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ -1,146, DD Δ 1,711.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN201:0012|SENSEX — {"allowance": 8000, "use": 1.0, "profile": "STAGED"} vs LEGACY
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: beats_wide, delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN202:0001|NIFTY — {"first_arm_R": 0.25, "proof": "GAIN"} vs NO_ADD
Status **FAIL**, phase zero ACTIVE. Failed checks: delay, no_halt, recent, static_sizing.
Paired 9,048 (without best 4,802, without best two 1,836); 14 changed campaigns on 13 sessions ['2023', '2024', '2025', '2026']; activated states 14. By year {'2023': 2069.57, '2024': 4590.85, '2025': 3883.96, '2026': -1496.26}. Wallet Δ 9,248, DD Δ -399.
Tickets: 14 changed (Δ 9,048: core 0, adds 9,048; on comparator losers -3,389, on comparator winners 12,437); 0 added (0); 0 removed (0).
Best: 2024-06-27 4,246 (LEASE_END15→LEASE_END15); 2025-08-07 2,965 (TARGET→TARGET); 2023-06-22 2,070 (TARGET→TARGET). Worst: 2026-03-02 -1,496 (TRAIL→TRAIL); 2024-01-11 -1,193 (STOP→STOP); 2025-04-17 -859 (TIME→TIME).

## EN202:0001|SENSEX — {"first_arm_R": 0.25, "proof": "GAIN"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: delay, drawdown, static_sizing, support.
Paired 3,987 (without best 1,387, without best two -0); 2 changed campaigns on 2 sessions ['2025', '2026']; activated states 2. By year {'2025': 2600.03, '2026': 1386.63}. Wallet Δ 3,987, DD Δ 556.
Tickets: 2 changed (Δ 3,987: core 0, adds 3,987; on comparator losers 0, on comparator winners 3,987); 0 added (0); 0 removed (0).
Best: 2025-10-09 2,600 (FLAT_TIME→FLAT_TIME); 2026-05-27 1,387 (LEASE_END15→LEASE_END15). Worst: .

## EN202:0002|NIFTY — {"first_arm_R": 0.25, "proof": "PROGRESS"} vs NO_ADD
Status **FAIL**, phase zero ACTIVE. Failed checks: beats_gain_only, no_halt, recent, static_sizing.
Paired 8,050 (without best 4,164, without best two 2,094); 13 changed campaigns on 13 sessions ['2023', '2024', '2025', '2026']; activated states 13. By year {'2023': 2069.57, '2024': 5909.22, '2025': 1524.71, '2026': -1453.99}. Wallet Δ 8,500, DD Δ -442.
Tickets: 13 changed (Δ 8,050: core 0, adds 8,050; on comparator losers -2,647, on comparator winners 10,697); 0 added (0); 0 removed (0).
Best: 2024-06-27 3,886 (LEASE_END15→LEASE_END15); 2023-06-22 2,070 (TARGET→TARGET); 2024-02-22 1,400 (TARGET→TARGET). Worst: 2026-03-02 -1,454 (TRAIL→TRAIL); 2024-01-11 -1,193 (STOP→STOP); 2025-04-17 -538 (TIME→TIME).

## EN202:0002|SENSEX — {"first_arm_R": 0.25, "proof": "PROGRESS"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: beats_gain_only, delay, static_sizing, support.
Paired 3,860 (without best 1,387, without best two 0); 2 changed campaigns on 2 sessions ['2025', '2026']; activated states 2. By year {'2025': 2472.98, '2026': 1386.63}. Wallet Δ 3,860, DD Δ 0.
Tickets: 2 changed (Δ 3,860: core 0, adds 3,860; on comparator losers 0, on comparator winners 3,860); 0 added (0); 0 removed (0).
Best: 2025-10-09 2,473 (FLAT_TIME→FLAT_TIME); 2026-05-27 1,387 (LEASE_END15→LEASE_END15). Worst: .

## EN202:0003|NIFTY — {"first_arm_R": 0.25, "proof": "BREAK"} vs NO_ADD
Status **FAIL**, phase zero ACTIVE. Failed checks: beats_gain_only, no_halt, recent, static_sizing.
Paired 7,641 (without best 3,755, without best two 1,685); 11 changed campaigns on 11 sessions ['2023', '2024', '2025', '2026']; activated states 11. By year {'2023': 2069.57, '2024': 5909.22, '2025': 1115.78, '2026': -1453.99}. Wallet Δ 8,116, DD Δ -442.
Tickets: 11 changed (Δ 7,641: core 0, adds 7,641; on comparator losers -2,647, on comparator winners 10,288); 0 added (0); 0 removed (0).
Best: 2024-06-27 3,886 (LEASE_END15→LEASE_END15); 2023-06-22 2,070 (TARGET→TARGET); 2024-02-22 1,400 (TARGET→TARGET). Worst: 2026-03-02 -1,454 (TRAIL→TRAIL); 2024-01-11 -1,193 (STOP→STOP); 2025-02-13 -353 (TIME→TIME).

## EN202:0003|SENSEX — {"first_arm_R": 0.25, "proof": "BREAK"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: beats_gain_only, delay, paired_without_best, static_sizing, support.
Paired 920 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': 920.43}. Wallet Δ 920, DD Δ 0.
Tickets: 1 changed (Δ 920: core 0, adds 920; on comparator losers 0, on comparator winners 920); 0 added (0); 0 removed (0).
Best: 2026-05-27 920 (LEASE_END15→LEASE_END15). Worst: .

## EN202:0004|NIFTY — {"first_arm_R": 0.5, "proof": "GAIN"} vs NO_ADD
Status **FAIL**, phase zero ACTIVE. Failed checks: no_halt, recent, static_sizing.
Paired 3,592 (without best 2,324, without best two 1,519); 10 changed campaigns on 10 sessions ['2023', '2024', '2025', '2026']; activated states 10. By year {'2023': 785.46, '2024': 3137.75, '2025': 478.42, '2026': -809.91}. Wallet Δ 4,520, DD Δ -158.
Tickets: 10 changed (Δ 3,592: core 0, adds 3,592; on comparator losers -810, on comparator winners 4,402); 0 added (0); 0 removed (0).
Best: 2024-06-27 1,268 (LEASE_END15→LEASE_END15); 2024-07-18 805 (TARGET→TARGET); 2023-06-22 785 (TARGET→TARGET). Worst: 2026-03-02 -810 (TRAIL→TRAIL); 2025-04-17 -538 (TIME→TIME).

## EN202:0004|SENSEX — {"first_arm_R": 0.5, "proof": "GAIN"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: delay, static_sizing, support.
Paired 1,820 (without best 603, without best two 0); 2 changed campaigns on 2 sessions ['2025', '2026']; activated states 2. By year {'2025': 1217.48, '2026': 602.78}. Wallet Δ 1,820, DD Δ 0.
Tickets: 2 changed (Δ 1,820: core 0, adds 1,820; on comparator losers 0, on comparator winners 1,820); 0 added (0); 0 removed (0).
Best: 2025-10-09 1,217 (FLAT_TIME→FLAT_TIME); 2026-05-27 603 (LEASE_END15→LEASE_END15). Worst: .

## EN202:0005|NIFTY — {"first_arm_R": 0.5, "proof": "PROGRESS"} vs NO_ADD
Status **FAIL**, phase zero ACTIVE. Failed checks: beats_gain_only, no_halt, recent, static_sizing.
Paired 2,777 (without best 1,972, without best two 1,187); 10 changed campaigns on 10 sessions ['2023', '2024', '2025', '2026']; activated states 10. By year {'2023': 785.46, '2024': 2323.27, '2025': 478.42, '2026': -809.91}. Wallet Δ 3,706, DD Δ -158.
Tickets: 10 changed (Δ 2,777: core 0, adds 2,777; on comparator losers -810, on comparator winners 3,587); 0 added (0); 0 removed (0).
Best: 2024-07-18 805 (TARGET→TARGET); 2023-06-22 785 (TARGET→TARGET); 2025-08-07 734 (TARGET→TARGET). Worst: 2026-03-02 -810 (TRAIL→TRAIL); 2025-04-17 -538 (TIME→TIME).

## EN202:0005|SENSEX — {"first_arm_R": 0.5, "proof": "PROGRESS"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: beats_gain_only, delay, static_sizing, support.
Paired 1,820 (without best 603, without best two 0); 2 changed campaigns on 2 sessions ['2025', '2026']; activated states 2. By year {'2025': 1217.48, '2026': 602.78}. Wallet Δ 1,820, DD Δ 0.
Tickets: 2 changed (Δ 1,820: core 0, adds 1,820; on comparator losers 0, on comparator winners 1,820); 0 added (0); 0 removed (0).
Best: 2025-10-09 1,217 (FLAT_TIME→FLAT_TIME); 2026-05-27 603 (LEASE_END15→LEASE_END15). Worst: .

## EN202:0006|NIFTY — {"first_arm_R": 0.5, "proof": "BREAK"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_gain_only, no_halt, recent, static_sizing, support.
Paired 3,316 (without best 2,511, without best two 1,725); 9 changed campaigns on 9 sessions ['2023', '2024', '2025', '2026']; activated states 9. By year {'2023': 785.46, '2024': 2323.27, '2025': 1016.7, '2026': -809.91}. Wallet Δ 4,244, DD Δ -158.
Tickets: 9 changed (Δ 3,316: core 0, adds 3,316; on comparator losers -810, on comparator winners 4,125); 0 added (0); 0 removed (0).
Best: 2024-07-18 805 (TARGET→TARGET); 2023-06-22 785 (TARGET→TARGET); 2025-08-07 734 (TARGET→TARGET). Worst: 2026-03-02 -810 (TRAIL→TRAIL).

## EN202:0006|SENSEX — {"first_arm_R": 0.5, "proof": "BREAK"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_gain_only, delay, paired_without_best, static_sizing, support.
Paired 188 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': 187.6}. Wallet Δ 188, DD Δ 0.
Tickets: 1 changed (Δ 188: core 0, adds 188; on comparator losers 0, on comparator winners 188); 0 added (0); 0 removed (0).
Best: 2026-05-27 188 (LEASE_END15→LEASE_END15). Worst: .

## EN202:0007|NIFTY — {"first_arm_R": 1.0, "proof": "GAIN"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, no_halt, paired_without_best, static_sizing, support.
Paired 814 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2024']; activated states 1. By year {'2023': 0.0, '2024': 814.48, '2025': 0.0, '2026': 0.0}. Wallet Δ 814, DD Δ 0.
Tickets: 1 changed (Δ 814: core 0, adds 814; on comparator losers 0, on comparator winners 814); 0 added (0); 0 removed (0).
Best: 2024-06-27 814 (LEASE_END15→LEASE_END15). Worst: .

## EN202:0007|SENSEX — {"first_arm_R": 1.0, "proof": "GAIN"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, paired, paired_without_best, static_sizing, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN202:0008|NIFTY — {"first_arm_R": 1.0, "proof": "PROGRESS"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: beats_gain_only, delay, no_halt, paired_without_best, static_sizing, support.
Paired 454 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2024']; activated states 1. By year {'2023': 0.0, '2024': 453.57, '2025': 0.0, '2026': 0.0}. Wallet Δ 454, DD Δ 0.
Tickets: 1 changed (Δ 454: core 0, adds 454; on comparator losers 0, on comparator winners 454); 0 added (0); 0 removed (0).
Best: 2024-06-27 454 (LEASE_END15→LEASE_END15). Worst: .

## EN202:0008|SENSEX — {"first_arm_R": 1.0, "proof": "PROGRESS"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: beats_gain_only, delay, neighbours, paired, paired_without_best, static_sizing, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN202:0009|NIFTY — {"first_arm_R": 1.0, "proof": "BREAK"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: beats_gain_only, delay, no_halt, paired_without_best, static_sizing, support.
Paired 454 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2024']; activated states 1. By year {'2023': 0.0, '2024': 453.57, '2025': 0.0, '2026': 0.0}. Wallet Δ 454, DD Δ 0.
Tickets: 1 changed (Δ 454: core 0, adds 454; on comparator losers 0, on comparator winners 454); 0 added (0); 0 removed (0).
Best: 2024-06-27 454 (LEASE_END15→LEASE_END15). Worst: .

## EN202:0009|SENSEX — {"first_arm_R": 1.0, "proof": "BREAK"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: beats_gain_only, delay, neighbours, paired, paired_without_best, static_sizing, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN203:0001|NIFTY — {"cushion_R": 0.0, "basis": "ORDINARY"} vs NO_CHECK
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN203:0001|SENSEX — {"cushion_R": 0.0, "basis": "ORDINARY"} vs NO_CHECK
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN203:0002|NIFTY — {"cushion_R": 0.0, "basis": "ADVERSE"} vs NO_CHECK
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN203:0002|SENSEX — {"cushion_R": 0.0, "basis": "ADVERSE"} vs NO_CHECK
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN203:0003|NIFTY — {"cushion_R": 0.1, "basis": "ORDINARY"} vs NO_CHECK
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN203:0003|SENSEX — {"cushion_R": 0.1, "basis": "ORDINARY"} vs NO_CHECK
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN203:0004|NIFTY — {"cushion_R": 0.1, "basis": "ADVERSE"} vs NO_CHECK
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN203:0004|SENSEX — {"cushion_R": 0.1, "basis": "ADVERSE"} vs NO_CHECK
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN203:0005|NIFTY — {"cushion_R": 0.25, "basis": "ORDINARY"} vs NO_CHECK
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN203:0005|SENSEX — {"cushion_R": 0.25, "basis": "ORDINARY"} vs NO_CHECK
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN203:0006|NIFTY — {"cushion_R": 0.25, "basis": "ADVERSE"} vs NO_CHECK
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN203:0006|SENSEX — {"cushion_R": 0.25, "basis": "ADVERSE"} vs NO_CHECK
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN204:0001|NIFTY — {"loss_fraction": 0.1, "reads": 1} vs NO_STOP
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired -3,516 (without best -3,516, without best two -3,516); 4 changed campaigns on 4 sessions ['2023', '2024', '2025']; activated states 4. By year {'2023': -1459.69, '2024': -1715.94, '2025': -340.6, '2026': 0.0}. Wallet Δ -3,516, DD Δ 0.
Tickets: 4 changed (Δ -3,516: core 0, adds -3,516; on comparator losers 0, on comparator winners -3,516); 0 added (0); 0 removed (0).
Best: 2025-06-12 -341 (TIME→TIME); 2024-02-22 -769 (TARGET→TARGET); 2024-08-08 -947 (TARGET→TARGET). Worst: 2023-06-22 -1,460 (TARGET→TARGET); 2024-08-08 -947 (TARGET→TARGET); 2024-02-22 -769 (TARGET→TARGET).

## EN204:0001|SENSEX — {"loss_fraction": 0.1, "reads": 1} vs NO_STOP
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN204:0002|NIFTY — {"loss_fraction": 0.1, "reads": 2} vs NO_STOP
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired -1,985 (without best -1,985, without best two -1,985); 2 changed campaigns on 2 sessions ['2023', '2024']; activated states 2. By year {'2023': -992.59, '2024': -992.59, '2025': 0.0, '2026': 0.0}. Wallet Δ -1,985, DD Δ 0.
Tickets: 2 changed (Δ -1,985: core 0, adds -1,985; on comparator losers 0, on comparator winners -1,985); 0 added (0); 0 removed (0).
Best: 2023-06-22 -993 (TARGET→TARGET); 2024-08-08 -993 (TARGET→TARGET). Worst: 2024-08-08 -993 (TARGET→TARGET); 2023-06-22 -993 (TARGET→TARGET).

## EN204:0002|SENSEX — {"loss_fraction": 0.1, "reads": 2} vs NO_STOP
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN204:0003|NIFTY — {"loss_fraction": 0.25, "reads": 1} vs NO_STOP
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired -1,460 (without best -1,460, without best two -1,460); 1 changed campaigns on 1 sessions ['2023']; activated states 1. By year {'2023': -1459.69, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ -1,460, DD Δ 0.
Tickets: 1 changed (Δ -1,460: core 0, adds -1,460; on comparator losers 0, on comparator winners -1,460); 0 added (0); 0 removed (0).
Best: 2023-06-22 -1,460 (TARGET→TARGET). Worst: 2023-06-22 -1,460 (TARGET→TARGET).

## EN204:0003|SENSEX — {"loss_fraction": 0.25, "reads": 1} vs NO_STOP
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN204:0004|NIFTY — {"loss_fraction": 0.25, "reads": 2} vs NO_STOP
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN204:0004|SENSEX — {"loss_fraction": 0.25, "reads": 2} vs NO_STOP
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN204:0005|NIFTY — {"loss_fraction": 0.4, "reads": 1} vs NO_STOP
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN204:0005|SENSEX — {"loss_fraction": 0.4, "reads": 1} vs NO_STOP
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN204:0006|NIFTY — {"loss_fraction": 0.4, "reads": 2} vs NO_STOP
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN204:0006|SENSEX — {"loss_fraction": 0.4, "reads": 2} vs NO_STOP
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN205:0001|NIFTY — {"initial_size": "ONE", "add_size": "ONE"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_base, support.
Paired 2,382 (without best 1,648, without best two 1,115); 6 changed campaigns on 6 sessions ['2024', '2025']; activated states 6. By year {'2023': 0.0, '2024': 1365.02, '2025': 1016.7, '2026': 0.0}. Wallet Δ 2,382, DD Δ 0.
Tickets: 6 changed (Δ 2,382: core 0, adds 2,382; on comparator losers 0, on comparator winners 2,382); 0 added (0); 0 removed (0).
Best: 2025-08-07 734 (TARGET→TARGET); 2024-02-22 533 (TARGET→TARGET); 2024-06-27 454 (LEASE_END15→LEASE_END15). Worst: .

## EN205:0001|SENSEX — {"initial_size": "ONE", "add_size": "ONE"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_base, delay, paired_without_best, support.
Paired 188 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': 187.6}. Wallet Δ 188, DD Δ 0.
Tickets: 1 changed (Δ 188: core 0, adds 188; on comparator losers 0, on comparator winners 188); 0 added (0); 0 removed (0).
Best: 2026-05-27 188 (LEASE_END15→LEASE_END15). Worst: .

## EN205:0002|NIFTY — {"initial_size": "ONE", "add_size": "HALF_UP"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_base, support.
Paired 2,382 (without best 1,648, without best two 1,115); 6 changed campaigns on 6 sessions ['2024', '2025']; activated states 6. By year {'2023': 0.0, '2024': 1365.02, '2025': 1016.7, '2026': 0.0}. Wallet Δ 2,382, DD Δ 0.
Tickets: 6 changed (Δ 2,382: core 0, adds 2,382; on comparator losers 0, on comparator winners 2,382); 0 added (0); 0 removed (0).
Best: 2025-08-07 734 (TARGET→TARGET); 2024-02-22 533 (TARGET→TARGET); 2024-06-27 454 (LEASE_END15→LEASE_END15). Worst: .

## EN205:0002|SENSEX — {"initial_size": "ONE", "add_size": "HALF_UP"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_base, delay, paired_without_best, support.
Paired 188 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': 187.6}. Wallet Δ 188, DD Δ 0.
Tickets: 1 changed (Δ 188: core 0, adds 188; on comparator losers 0, on comparator winners 188); 0 added (0); 0 removed (0).
Best: 2026-05-27 188 (LEASE_END15→LEASE_END15). Worst: .

## EN205:0003|NIFTY — {"initial_size": "ONE", "add_size": "FIT2500"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_base, support.
Paired 2,808 (without best 2,003, without best two 1,269); 6 changed campaigns on 6 sessions ['2024', '2025']; activated states 6. By year {'2023': 0.0, '2024': 1791.02, '2025': 1016.7, '2026': 0.0}. Wallet Δ 2,808, DD Δ 0.
Tickets: 6 changed (Δ 2,808: core 0, adds 2,808; on comparator losers 0, on comparator winners 2,808); 0 added (0); 0 removed (0).
Best: 2024-07-18 805 (TARGET→TARGET); 2025-08-07 734 (TARGET→TARGET); 2024-02-22 533 (TARGET→TARGET). Worst: .

## EN205:0003|SENSEX — {"initial_size": "ONE", "add_size": "FIT2500"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_base, delay, paired_without_best, support.
Paired 188 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': 187.6}. Wallet Δ 188, DD Δ 0.
Tickets: 1 changed (Δ 188: core 0, adds 188; on comparator losers 0, on comparator winners 188); 0 added (0); 0 removed (0).
Best: 2026-05-27 188 (LEASE_END15→LEASE_END15). Worst: .

## EN205:0004|NIFTY — {"initial_size": "FIT2500", "add_size": "ONE"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_base, no_halt, recent, support.
Paired 2,334 (without best 1,600, without best two 1,068); 9 changed campaigns on 9 sessions ['2023', '2024', '2025', '2026']; activated states 9. By year {'2023': 230.35, '2024': 1897.27, '2025': 1016.7, '2026': -809.91}. Wallet Δ 3,263, DD Δ -158.
Tickets: 9 changed (Δ 2,334: core 0, adds 2,334; on comparator losers -810, on comparator winners 3,144); 0 added (0); 0 removed (0).
Best: 2025-08-07 734 (TARGET→TARGET); 2024-02-22 533 (TARGET→TARGET); 2024-08-08 532 (TARGET→TARGET). Worst: 2026-03-02 -810 (TRAIL→TRAIL).

## EN205:0004|SENSEX — {"initial_size": "FIT2500", "add_size": "ONE"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_base, delay, paired_without_best, support.
Paired 188 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': 187.6}. Wallet Δ 188, DD Δ 0.
Tickets: 1 changed (Δ 188: core 0, adds 188; on comparator losers 0, on comparator winners 188); 0 added (0); 0 removed (0).
Best: 2026-05-27 188 (LEASE_END15→LEASE_END15). Worst: .

## EN205:0005|NIFTY — {"initial_size": "FIT2500", "add_size": "HALF_UP"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_base, no_halt, recent, support.
Paired 3,316 (without best 2,511, without best two 1,725); 9 changed campaigns on 9 sessions ['2023', '2024', '2025', '2026']; activated states 9. By year {'2023': 785.46, '2024': 2323.27, '2025': 1016.7, '2026': -809.91}. Wallet Δ 4,244, DD Δ -158.
Tickets: 9 changed (Δ 3,316: core 0, adds 3,316; on comparator losers -810, on comparator winners 4,125); 0 added (0); 0 removed (0).
Best: 2024-07-18 805 (TARGET→TARGET); 2023-06-22 785 (TARGET→TARGET); 2025-08-07 734 (TARGET→TARGET). Worst: 2026-03-02 -810 (TRAIL→TRAIL).

## EN205:0005|SENSEX — {"initial_size": "FIT2500", "add_size": "HALF_UP"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_base, delay, paired_without_best, support.
Paired 188 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': 187.6}. Wallet Δ 188, DD Δ 0.
Tickets: 1 changed (Δ 188: core 0, adds 188; on comparator losers 0, on comparator winners 188); 0 added (0); 0 removed (0).
Best: 2026-05-27 188 (LEASE_END15→LEASE_END15). Worst: .

## EN205:0006|NIFTY — {"initial_size": "FIT2500", "add_size": "FIT2500"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_base, no_halt, recent, support.
Paired 3,316 (without best 2,511, without best two 1,725); 9 changed campaigns on 9 sessions ['2023', '2024', '2025', '2026']; activated states 9. By year {'2023': 785.46, '2024': 2323.27, '2025': 1016.7, '2026': -809.91}. Wallet Δ 4,244, DD Δ -158.
Tickets: 9 changed (Δ 3,316: core 0, adds 3,316; on comparator losers -810, on comparator winners 4,125); 0 added (0); 0 removed (0).
Best: 2024-07-18 805 (TARGET→TARGET); 2023-06-22 785 (TARGET→TARGET); 2025-08-07 734 (TARGET→TARGET). Worst: 2026-03-02 -810 (TRAIL→TRAIL).

## EN205:0006|SENSEX — {"initial_size": "FIT2500", "add_size": "FIT2500"} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_base, delay, paired_without_best, support.
Paired 188 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': 187.6}. Wallet Δ 188, DD Δ 0.
Tickets: 1 changed (Δ 188: core 0, adds 188; on comparator losers 0, on comparator winners 188); 0 added (0); 0 removed (0).
Best: 2026-05-27 188 (LEASE_END15→LEASE_END15). Worst: .

## EN206:0001|NIFTY — {"add_contract": "ORIGINAL", "add_cap": 2500} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: no_halt, recent, support.
Paired 3,316 (without best 2,511, without best two 1,725); 9 changed campaigns on 9 sessions ['2023', '2024', '2025', '2026']; activated states 9. By year {'2023': 785.46, '2024': 2323.27, '2025': 1016.7, '2026': -809.91}. Wallet Δ 4,244, DD Δ -158.
Tickets: 9 changed (Δ 3,316: core 0, adds 3,316; on comparator losers -810, on comparator winners 4,125); 0 added (0); 0 removed (0).
Best: 2024-07-18 805 (TARGET→TARGET); 2023-06-22 785 (TARGET→TARGET); 2025-08-07 734 (TARGET→TARGET). Worst: 2026-03-02 -810 (TRAIL→TRAIL).

## EN206:0001|SENSEX — {"add_contract": "ORIGINAL", "add_cap": 2500} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: delay, neighbours, paired_without_best, support.
Paired 188 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': 187.6}. Wallet Δ 188, DD Δ 0.
Tickets: 1 changed (Δ 188: core 0, adds 188; on comparator losers 0, on comparator winners 188); 0 added (0); 0 removed (0).
Best: 2026-05-27 188 (LEASE_END15→LEASE_END15). Worst: .

## EN206:0002|NIFTY — {"add_contract": "ORIGINAL", "add_cap": 5000} vs NO_ADD
Status **CAPITAL_RISK_TRADEOFF**, phase zero ACTIVE. Failed checks: drawdown, no_halt, recent.
Paired 7,299 (without best 5,002, without best two 3,106); 10 changed campaigns on 10 sessions ['2023', '2024', '2025', '2026']; activated states 10. By year {'2023': 1895.67, '2024': 4782.19, '2025': 2956.43, '2026': -2335.32}. Wallet Δ 8,648, DD Δ 440.
Tickets: 10 changed (Δ 7,299: core 688, adds 6,611; on comparator losers -2,335, on comparator winners 9,634); 0 added (0); 0 removed (0).
Best: 2025-08-07 2,297 (TARGET→TARGET); 2023-06-22 1,896 (TARGET→TARGET); 2024-07-18 1,657 (TARGET→TARGET). Worst: 2026-03-02 -2,335 (TRAIL→TRAIL); 2024-05-09 -53 (TRAIL→CAMPAIGN_FLOOR17).

## EN206:0002|SENSEX — {"add_contract": "ORIGINAL", "add_cap": 5000} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: delay, neighbours, paired_without_best, support.
Paired 140 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': 139.82}. Wallet Δ 140, DD Δ 0.
Tickets: 1 changed (Δ 140: core 0, adds 140; on comparator losers 0, on comparator winners 140); 0 added (0); 0 removed (0).
Best: 2026-05-27 140 (LEASE_END15→LEASE_END15). Worst: .

## EN206:0003|NIFTY — {"add_contract": "ATM", "add_cap": 2500} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_original, no_halt, support.
Paired 3,271 (without best 2,537, without best two 1,872); 7 changed campaigns on 7 sessions ['2023', '2024', '2025']; activated states 7. By year {'2023': 664.61, '2024': 1615.64, '2025': 990.84, '2026': 0.0}. Wallet Δ 3,271, DD Δ 0.
Tickets: 7 changed (Δ 3,271: core 688, adds 2,583; on comparator losers 0, on comparator winners 3,271); 0 added (0); 0 removed (0).
Best: 2025-08-07 734 (TARGET→TARGET); 2023-06-22 665 (TARGET→TARGET); 2024-07-18 635 (TARGET→TARGET). Worst: 2024-05-09 -6 (TRAIL→CAMPAIGN_FLOOR17).

## EN206:0003|SENSEX — {"add_contract": "ATM", "add_cap": 2500} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_original, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -241 (without best -241, without best two -241); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': -241.18}. Wallet Δ -241, DD Δ 0.
Tickets: 1 changed (Δ -241: core 0, adds -241; on comparator losers 0, on comparator winners -241); 0 added (0); 0 removed (0).
Best: 2026-05-27 -241 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -241 (LEASE_END15→LEASE_END15).

## EN206:0004|NIFTY — {"add_contract": "ATM", "add_cap": 5000} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_original, drawdown, no_halt, recent, support.
Paired 5,456 (without best 3,159, without best two 1,783); 9 changed campaigns on 9 sessions ['2023', '2024', '2025', '2026']; activated states 9. By year {'2023': 1376.42, '2024': 2409.29, '2025': 2846.57, '2026': -1175.84}. Wallet Δ 6,774, DD Δ 208.
Tickets: 9 changed (Δ 5,456: core 688, adds 4,769; on comparator losers -1,176, on comparator winners 6,632); 0 added (0); 0 removed (0).
Best: 2025-08-07 2,297 (TARGET→TARGET); 2023-06-22 1,376 (TARGET→TARGET); 2024-07-18 1,317 (TARGET→TARGET). Worst: 2026-03-02 -1,176 (TRAIL→TRAIL); 2024-05-09 -975 (TRAIL→CAMPAIGN_FLOOR17); 2025-06-12 -11 (TIME→TIME).

## EN206:0004|SENSEX — {"add_contract": "ATM", "add_cap": 5000} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_original, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -388 (without best -388, without best two -388); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': -387.95}. Wallet Δ -388, DD Δ 0.
Tickets: 1 changed (Δ -388: core 0, adds -388; on comparator losers 0, on comparator winners -388); 0 added (0); 0 removed (0).
Best: 2026-05-27 -388 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -388 (LEASE_END15→LEASE_END15).

## EN206:0005|NIFTY — {"add_contract": "ATM_BEYOND", "add_cap": 2500} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_original, no_halt, recent, support.
Paired 2,671 (without best 1,217, without best two 413); 9 changed campaigns on 9 sessions ['2023', '2024', '2025', '2026']; activated states 9. By year {'2023': 785.46, '2024': 657.36, '2025': 2037.65, '2026': -809.91}. Wallet Δ 4,108, DD Δ -158.
Tickets: 9 changed (Δ 2,671: core 688, adds 1,983; on comparator losers -810, on comparator winners 3,480); 0 added (0); 0 removed (0).
Best: 2025-08-07 1,453 (TARGET→TARGET); 2024-07-18 805 (TARGET→TARGET); 2023-06-22 785 (TARGET→TARGET). Worst: 2026-03-02 -810 (TRAIL→TRAIL); 2024-05-09 -542 (TRAIL→CAMPAIGN_FLOOR17); 2024-06-27 -216 (LEASE_END15→LEASE_END15).

## EN206:0005|SENSEX — {"add_contract": "ATM_BEYOND", "add_cap": 2500} vs NO_ADD
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: beats_original, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -1,050 (without best -1,050, without best two -1,050); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': -1050.15}. Wallet Δ -1,050, DD Δ 0.
Tickets: 1 changed (Δ -1,050: core 0, adds -1,050; on comparator losers 0, on comparator winners -1,050); 0 added (0); 0 removed (0).
Best: 2026-05-27 -1,050 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -1,050 (LEASE_END15→LEASE_END15).

## EN206:0006|NIFTY — {"add_contract": "ATM_BEYOND", "add_cap": 5000} vs NO_ADD
Status **CAPITAL_RISK_TRADEOFF**, phase zero ACTIVE. Failed checks: beats_original, drawdown, no_halt, recent.
Paired 6,324 (without best 3,371, without best two 1,475); 10 changed campaigns on 10 sessions ['2023', '2024', '2025', '2026']; activated states 10. By year {'2023': 1895.67, '2024': 2244.19, '2025': 4519.82, '2026': -2335.32}. Wallet Δ 9,355, DD Δ 440.
Tickets: 10 changed (Δ 6,324: core 688, adds 5,637; on comparator losers -2,335, on comparator winners 8,660); 0 added (0); 0 removed (0).
Best: 2025-08-07 2,954 (TARGET→TARGET); 2023-06-22 1,896 (TARGET→TARGET); 2024-07-18 1,657 (TARGET→TARGET). Worst: 2026-03-02 -2,335 (TRAIL→TRAIL); 2024-05-09 -1,724 (TRAIL→CAMPAIGN_FLOOR17); 2024-06-27 -338 (LEASE_END15→LEASE_END15).

## EN206:0006|SENSEX — {"add_contract": "ATM_BEYOND", "add_cap": 5000} vs NO_ADD
Status **INCONCLUSIVE**, phase zero ACTIVE. Failed checks: beats_original, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -1,425 (without best -1,425, without best two -1,425); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': -1425.19}. Wallet Δ -1,425, DD Δ 0.
Tickets: 1 changed (Δ -1,425: core 0, adds -1,425; on comparator losers 0, on comparator winners -1,425); 0 added (0); 0 removed (0).
Best: 2026-05-27 -1,425 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -1,425 (LEASE_END15→LEASE_END15).

## EN207:0001|NIFTY — {"latest": 895, "remaining": 4} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN207:0001|SENSEX — {"latest": 895, "remaining": 4} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN207:0002|NIFTY — {"latest": 895, "remaining": 8} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN207:0002|SENSEX — {"latest": 895, "remaining": 8} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN207:0003|NIFTY — {"latest": 900, "remaining": 4} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN207:0003|SENSEX — {"latest": 900, "remaining": 4} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: paired_without_best, support.
Paired 399 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2025']; activated states 1. By year {'2025': 398.85, '2026': 0.0}. Wallet Δ 399, DD Δ 0.
Tickets: 1 changed (Δ 399: core 0, adds 399; on comparator losers 0, on comparator winners 399); 0 added (0); 0 removed (0).
Best: 2025-12-04 399 (LEASE_END15→LEASE_END15). Worst: .

## EN207:0004|NIFTY — {"latest": 900, "remaining": 8} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN207:0004|SENSEX — {"latest": 900, "remaining": 8} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: paired_without_best, support.
Paired 399 (without best 0, without best two 0); 1 changed campaigns on 1 sessions ['2025']; activated states 1. By year {'2025': 398.85, '2026': 0.0}. Wallet Δ 399, DD Δ 0.
Tickets: 1 changed (Δ 399: core 0, adds 399; on comparator losers 0, on comparator winners 399); 0 added (0); 0 removed (0).
Best: 2025-12-04 399 (LEASE_END15→LEASE_END15). Worst: .

## EN207:0005|NIFTY — {"latest": 905, "remaining": 4} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN207:0005|SENSEX — {"latest": 905, "remaining": 4} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: support.
Paired 1,303 (without best 399, without best two 0); 2 changed campaigns on 2 sessions ['2025']; activated states 2. By year {'2025': 1302.75, '2026': 0.0}. Wallet Δ 1,303, DD Δ 0.
Tickets: 2 changed (Δ 1,303: core 0, adds 1,303; on comparator losers 0, on comparator winners 1,303); 0 added (0); 0 removed (0).
Best: 2025-09-25 904 (LEASE_END15→LEASE_END15); 2025-12-04 399 (LEASE_END15→LEASE_END15). Worst: .

## EN207:0006|NIFTY — {"latest": 905, "remaining": 8} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN207:0006|SENSEX — {"latest": 905, "remaining": 8} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: support.
Paired 1,303 (without best 399, without best two 0); 2 changed campaigns on 2 sessions ['2025']; activated states 2. By year {'2025': 1302.75, '2026': 0.0}. Wallet Δ 1,303, DD Δ 0.
Tickets: 2 changed (Δ 1,303: core 0, adds 1,303; on comparator losers 0, on comparator winners 1,303); 0 added (0); 0 removed (0).
Best: 2025-09-25 904 (LEASE_END15→LEASE_END15); 2025-12-04 399 (LEASE_END15→LEASE_END15). Worst: .

## EN207:r1:0001|NIFTY — {"latest": 910, "remaining": 4} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN207:r1:0001|SENSEX — {"latest": 910, "remaining": 4} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: support.
Paired 1,303 (without best 399, without best two 0); 2 changed campaigns on 2 sessions ['2025']; activated states 2. By year {'2025': 1302.75, '2026': 0.0}. Wallet Δ 1,303, DD Δ 0.
Tickets: 2 changed (Δ 1,303: core 0, adds 1,303; on comparator losers 0, on comparator winners 1,303); 0 added (0); 0 removed (0).
Best: 2025-09-25 904 (LEASE_END15→LEASE_END15); 2025-12-04 399 (LEASE_END15→LEASE_END15). Worst: .

## EN207:r1:0002|NIFTY — {"latest": 910, "remaining": 8} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN207:r1:0002|SENSEX — {"latest": 910, "remaining": 8} vs BASE_CUTOFF
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: support.
Paired 1,303 (without best 399, without best two 0); 2 changed campaigns on 2 sessions ['2025']; activated states 2. By year {'2025': 1302.75, '2026': 0.0}. Wallet Δ 1,303, DD Δ 0.
Tickets: 2 changed (Δ 1,303: core 0, adds 1,303; on comparator losers 0, on comparator winners 1,303); 0 added (0); 0 removed (0).
Best: 2025-09-25 904 (LEASE_END15→LEASE_END15); 2025-12-04 399 (LEASE_END15→LEASE_END15). Worst: .

## EN208:0001|NIFTY — {"chase": 0.04, "retry": "NONE"} vs BASE
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired -454 (without best -454, without best two -454); 1 changed campaigns on 1 sessions ['2024']; activated states 0. By year {'2023': 0.0, '2024': -453.57, '2025': 0.0, '2026': 0.0}. Wallet Δ -454, DD Δ 0.
Tickets: 1 changed (Δ -454: core 0, adds -454; on comparator losers 0, on comparator winners -454); 0 added (0); 0 removed (0).
Best: 2024-06-27 -454 (LEASE_END15→LEASE_END15). Worst: 2024-06-27 -454 (LEASE_END15→LEASE_END15).

## EN208:0001|SENSEX — {"chase": 0.04, "retry": "NONE"} vs BASE
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN208:0002|NIFTY — {"chase": 0.04, "retry": "HOLD1"} vs BASE
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired -454 (without best -454, without best two -454); 1 changed campaigns on 1 sessions ['2024']; activated states 1. By year {'2023': 0.0, '2024': -453.57, '2025': 0.0, '2026': 0.0}. Wallet Δ -454, DD Δ 0.
Tickets: 1 changed (Δ -454: core 0, adds -454; on comparator losers 0, on comparator winners -454); 0 added (0); 0 removed (0).
Best: 2024-06-27 -454 (LEASE_END15→LEASE_END15). Worst: 2024-06-27 -454 (LEASE_END15→LEASE_END15).

## EN208:0002|SENSEX — {"chase": 0.04, "retry": "HOLD1"} vs BASE
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN208:0003|NIFTY — {"chase": 0.04, "retry": "REPRICE1"} vs BASE
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired -454 (without best -454, without best two -454); 1 changed campaigns on 1 sessions ['2024']; activated states 1. By year {'2023': 0.0, '2024': -453.57, '2025': 0.0, '2026': 0.0}. Wallet Δ -454, DD Δ 0.
Tickets: 1 changed (Δ -454: core 0, adds -454; on comparator losers 0, on comparator winners -454); 0 added (0); 0 removed (0).
Best: 2024-06-27 -454 (LEASE_END15→LEASE_END15). Worst: 2024-06-27 -454 (LEASE_END15→LEASE_END15).

## EN208:0003|SENSEX — {"chase": 0.04, "retry": "REPRICE1"} vs BASE
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN208:0004|NIFTY — {"chase": 0.08, "retry": "NONE"} vs BASE
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN208:0004|SENSEX — {"chase": 0.08, "retry": "NONE"} vs BASE
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN208:0005|NIFTY — {"chase": 0.08, "retry": "HOLD1"} vs BASE
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN208:0005|SENSEX — {"chase": 0.08, "retry": "HOLD1"} vs BASE
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN208:0006|NIFTY — {"chase": 0.08, "retry": "REPRICE1"} vs BASE
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN208:0006|SENSEX — {"chase": 0.08, "retry": "REPRICE1"} vs BASE
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN209:0001|NIFTY — {"arm_R": 1.0, "keep": 0.25} vs NO_FLOOR
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN209:0001|SENSEX — {"arm_R": 1.0, "keep": 0.25} vs NO_FLOOR
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN209:0002|NIFTY — {"arm_R": 1.0, "keep": 0.5} vs NO_FLOOR
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN209:0002|SENSEX — {"arm_R": 1.0, "keep": 0.5} vs NO_FLOOR
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN209:0003|NIFTY — {"arm_R": 1.0, "keep": 0.75} vs NO_FLOOR
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired -2,206 (without best -2,206, without best two -2,206); 1 changed campaigns on 1 sessions ['2024']; activated states 1. By year {'2023': 0.0, '2024': -2205.76, '2025': 0.0, '2026': 0.0}. Wallet Δ -2,206, DD Δ 0.
Tickets: 1 changed (Δ -2,206: core -1,654, adds -551; on comparator losers 0, on comparator winners -2,206); 0 added (0); 0 removed (0).
Best: 2024-06-27 -2,206 (LEASE_END15→AGG_FLOOR20). Worst: 2024-06-27 -2,206 (LEASE_END15→AGG_FLOOR20).

## EN209:0003|SENSEX — {"arm_R": 1.0, "keep": 0.75} vs NO_FLOOR
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, paired_without_best, support.
Paired 616 (without best -759, without best two -759); 2 changed campaigns on 2 sessions ['2025', '2026']; activated states 2. By year {'2025': -758.57, '2026': 1374.4}. Wallet Δ 616, DD Δ 0.
Tickets: 2 changed (Δ 616: core 158, adds 458; on comparator losers 0, on comparator winners 616); 0 added (0); 0 removed (0).
Best: 2026-05-27 1,374 (LEASE_END15→AGG_FLOOR20); 2025-10-09 -759 (FLAT_TIME→AGG_FLOOR20). Worst: 2025-10-09 -759 (FLAT_TIME→AGG_FLOOR20).

## EN209:0004|NIFTY — {"arm_R": 1.5, "keep": 0.25} vs NO_FLOOR
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN209:0004|SENSEX — {"arm_R": 1.5, "keep": 0.25} vs NO_FLOOR
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN209:0005|NIFTY — {"arm_R": 1.5, "keep": 0.5} vs NO_FLOOR
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN209:0005|SENSEX — {"arm_R": 1.5, "keep": 0.5} vs NO_FLOOR
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).

## EN209:0006|NIFTY — {"arm_R": 1.5, "keep": 0.75} vs NO_FLOOR
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired -2,206 (without best -2,206, without best two -2,206); 1 changed campaigns on 1 sessions ['2024']; activated states 1. By year {'2023': 0.0, '2024': -2205.76, '2025': 0.0, '2026': 0.0}. Wallet Δ -2,206, DD Δ 0.
Tickets: 1 changed (Δ -2,206: core -1,654, adds -551; on comparator losers 0, on comparator winners -2,206); 0 added (0); 0 removed (0).
Best: 2024-06-27 -2,206 (LEASE_END15→AGG_FLOOR20). Worst: 2024-06-27 -2,206 (LEASE_END15→AGG_FLOOR20).

## EN209:0006|SENSEX — {"arm_R": 1.5, "keep": 0.75} vs NO_FLOOR
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: delay, neighbours, paired_without_best, support.
Paired 616 (without best -759, without best two -759); 2 changed campaigns on 2 sessions ['2025', '2026']; activated states 2. By year {'2025': -758.57, '2026': 1374.4}. Wallet Δ 616, DD Δ 0.
Tickets: 2 changed (Δ 616: core 158, adds 458; on comparator losers 0, on comparator winners 616); 0 added (0); 0 removed (0).
Best: 2026-05-27 1,374 (LEASE_END15→AGG_FLOOR20); 2025-10-09 -759 (FLAT_TIME→AGG_FLOOR20). Worst: 2025-10-09 -759 (FLAT_TIME→AGG_FLOOR20).

## EN210:0001|NIFTY — {"controller": "LEGACY", "cost": false, "tranche": false, "agg": false} vs 0001
Status **BASE_ALIAS**, phase zero BASE_ALIAS. Failed checks: components, delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {}

## EN210:0001|SENSEX — {"controller": "LEGACY", "cost": false, "tranche": false, "agg": false} vs 0001
Status **BASE_ALIAS**, phase zero BASE_ALIAS. Failed checks: components, delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {}

## EN210:0002|NIFTY — {"controller": "LEGACY", "cost": false, "tranche": false, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"agg": {"changed": 0, "off": "EN210:0001", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0002|SENSEX — {"controller": "LEGACY", "cost": false, "tranche": false, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"agg": {"changed": 0, "off": "EN210:0001", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0003|NIFTY — {"controller": "LEGACY", "cost": false, "tranche": true, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"tranche": {"changed": 0, "off": "EN210:0001", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0003|SENSEX — {"controller": "LEGACY", "cost": false, "tranche": true, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"tranche": {"changed": 0, "off": "EN210:0001", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0004|NIFTY — {"controller": "LEGACY", "cost": false, "tranche": true, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"agg": {"changed": 0, "off": "EN210:0003", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "tranche": {"changed": 0, "off": "EN210:0002", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0004|SENSEX — {"controller": "LEGACY", "cost": false, "tranche": true, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"agg": {"changed": 0, "off": "EN210:0003", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "tranche": {"changed": 0, "off": "EN210:0002", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0005|NIFTY — {"controller": "LEGACY", "cost": true, "tranche": false, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"cost": {"changed": 0, "off": "EN210:0001", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0005|SENSEX — {"controller": "LEGACY", "cost": true, "tranche": false, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"cost": {"changed": 0, "off": "EN210:0001", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0006|NIFTY — {"controller": "LEGACY", "cost": true, "tranche": false, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"agg": {"changed": 0, "off": "EN210:0005", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "cost": {"changed": 0, "off": "EN210:0002", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0006|SENSEX — {"controller": "LEGACY", "cost": true, "tranche": false, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"agg": {"changed": 0, "off": "EN210:0005", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "cost": {"changed": 0, "off": "EN210:0002", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0007|NIFTY — {"controller": "LEGACY", "cost": true, "tranche": true, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"cost": {"changed": 0, "off": "EN210:0003", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "tranche": {"changed": 0, "off": "EN210:0005", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0007|SENSEX — {"controller": "LEGACY", "cost": true, "tranche": true, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"cost": {"changed": 0, "off": "EN210:0003", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "tranche": {"changed": 0, "off": "EN210:0005", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0008|NIFTY — {"controller": "LEGACY", "cost": true, "tranche": true, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, no_halt, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2023': 0.0, '2024': 0.0, '2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"agg": {"changed": 0, "off": "EN210:0007", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "cost": {"changed": 0, "off": "EN210:0004", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "tranche": {"changed": 0, "off": "EN210:0006", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0008|SENSEX — {"controller": "LEGACY", "cost": true, "tranche": true, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero NOT_IDENTIFIED. Failed checks: components, delay, neighbours, paired, paired_without_best, support, wallet.
Paired 0 (without best 0, without best two 0); 0 changed campaigns on 0 sessions []; activated states 0. By year {'2025': 0.0, '2026': 0.0}. Wallet Δ 0, DD Δ 0.
Tickets: 0 changed (Δ 0: core 0, adds 0; on comparator losers 0, on comparator winners 0); 0 added (0); 0 removed (0).
Components: {"agg": {"changed": 0, "off": "EN210:0007", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "cost": {"changed": 0, "off": "EN210:0004", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "tranche": {"changed": 0, "off": "EN210:0006", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0009|NIFTY — {"controller": "HEADROOM", "cost": false, "tranche": false, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: components, delay, drawdown, neighbours, paired, paired_without_best, support, wallet.
Paired -2,684 (without best -3,157, without best two -3,157); 7 changed campaigns on 7 sessions ['2023', '2024', '2025']; activated states 1. By year {'2023': -277.56, '2024': -2597.01, '2025': 190.62, '2026': 0.0}. Wallet Δ -3,993, DD Δ 875.
Tickets: 7 changed (Δ -2,684: core -333, adds -2,351; on comparator losers 473, on comparator winners -3,157); 0 added (0); 0 removed (0).
Best: 2025-11-11 473 (STOP→STOP); 2025-06-12 -26 (TIME→TIME); 2025-09-02 -257 (TARGET→TARGET). Worst: 2024-07-18 -1,611 (TARGET→TARGET); 2024-08-08 -532 (TARGET→TARGET); 2024-06-27 -454 (LEASE_END15→LEASE_END15).
Components: {"controller": {"changed": 7, "off": "EN210:0001", "sum": -2683.95, "wallet_gain": -3992.94, "without_best": -3157.05}}

## EN210:0009|SENSEX — {"controller": "HEADROOM", "cost": false, "tranche": false, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero BELOW_SUPPORT_FLOOR. Failed checks: components, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -188 (without best -188, without best two -188); 1 changed campaigns on 1 sessions ['2026']; activated states 0. By year {'2025': 0.0, '2026': -187.6}. Wallet Δ -188, DD Δ 0.
Tickets: 1 changed (Δ -188: core 0, adds -188; on comparator losers 0, on comparator winners -188); 0 added (0); 0 removed (0).
Best: 2026-05-27 -188 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -188 (LEASE_END15→LEASE_END15).
Components: {"controller": {"changed": 1, "off": "EN210:0001", "sum": -187.6, "wallet_gain": -187.6, "without_best": -187.6}}

## EN210:0010|NIFTY — {"controller": "HEADROOM", "cost": false, "tranche": false, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, drawdown, neighbours, paired, paired_without_best, support, wallet.
Paired -2,684 (without best -3,157, without best two -3,157); 7 changed campaigns on 7 sessions ['2023', '2024', '2025']; activated states 2. By year {'2023': -277.56, '2024': -2597.01, '2025': 190.62, '2026': 0.0}. Wallet Δ -3,993, DD Δ 875.
Tickets: 7 changed (Δ -2,684: core -333, adds -2,351; on comparator losers 473, on comparator winners -3,157); 0 added (0); 0 removed (0).
Best: 2025-11-11 473 (STOP→STOP); 2025-06-12 -26 (TIME→TIME); 2025-09-02 -257 (TARGET→TARGET). Worst: 2024-07-18 -1,611 (TARGET→TARGET); 2024-08-08 -532 (TARGET→TARGET); 2024-06-27 -454 (LEASE_END15→LEASE_END15).
Components: {"agg": {"changed": 0, "off": "EN210:0009", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "controller": {"changed": 7, "off": "EN210:0002", "sum": -2683.95, "wallet_gain": -3992.94, "without_best": -3157.05}}

## EN210:0010|SENSEX — {"controller": "HEADROOM", "cost": false, "tranche": false, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -188 (without best -188, without best two -188); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': -187.6}. Wallet Δ -188, DD Δ 0.
Tickets: 1 changed (Δ -188: core 0, adds -188; on comparator losers 0, on comparator winners -188); 0 added (0); 0 removed (0).
Best: 2026-05-27 -188 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -188 (LEASE_END15→LEASE_END15).
Components: {"agg": {"changed": 0, "off": "EN210:0009", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "controller": {"changed": 1, "off": "EN210:0002", "sum": -187.6, "wallet_gain": -187.6, "without_best": -187.6}}

## EN210:0011|NIFTY — {"controller": "HEADROOM", "cost": false, "tranche": true, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, drawdown, neighbours, paired, paired_without_best, support, wallet.
Paired -2,684 (without best -3,157, without best two -3,157); 7 changed campaigns on 7 sessions ['2023', '2024', '2025']; activated states 1. By year {'2023': -277.56, '2024': -2597.01, '2025': 190.62, '2026': 0.0}. Wallet Δ -3,993, DD Δ 875.
Tickets: 7 changed (Δ -2,684: core -333, adds -2,351; on comparator losers 473, on comparator winners -3,157); 0 added (0); 0 removed (0).
Best: 2025-11-11 473 (STOP→STOP); 2025-06-12 -26 (TIME→TIME); 2025-09-02 -257 (TARGET→TARGET). Worst: 2024-07-18 -1,611 (TARGET→TARGET); 2024-08-08 -532 (TARGET→TARGET); 2024-06-27 -454 (LEASE_END15→LEASE_END15).
Components: {"controller": {"changed": 7, "off": "EN210:0003", "sum": -2683.95, "wallet_gain": -3992.94, "without_best": -3157.05}, "tranche": {"changed": 0, "off": "EN210:0009", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0011|SENSEX — {"controller": "HEADROOM", "cost": false, "tranche": true, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -188 (without best -188, without best two -188); 1 changed campaigns on 1 sessions ['2026']; activated states 0. By year {'2025': 0.0, '2026': -187.6}. Wallet Δ -188, DD Δ 0.
Tickets: 1 changed (Δ -188: core 0, adds -188; on comparator losers 0, on comparator winners -188); 0 added (0); 0 removed (0).
Best: 2026-05-27 -188 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -188 (LEASE_END15→LEASE_END15).
Components: {"controller": {"changed": 1, "off": "EN210:0003", "sum": -187.6, "wallet_gain": -187.6, "without_best": -187.6}, "tranche": {"changed": 0, "off": "EN210:0009", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0012|NIFTY — {"controller": "HEADROOM", "cost": false, "tranche": true, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, drawdown, neighbours, paired, paired_without_best, support, wallet.
Paired -2,684 (without best -3,157, without best two -3,157); 7 changed campaigns on 7 sessions ['2023', '2024', '2025']; activated states 2. By year {'2023': -277.56, '2024': -2597.01, '2025': 190.62, '2026': 0.0}. Wallet Δ -3,993, DD Δ 875.
Tickets: 7 changed (Δ -2,684: core -333, adds -2,351; on comparator losers 473, on comparator winners -3,157); 0 added (0); 0 removed (0).
Best: 2025-11-11 473 (STOP→STOP); 2025-06-12 -26 (TIME→TIME); 2025-09-02 -257 (TARGET→TARGET). Worst: 2024-07-18 -1,611 (TARGET→TARGET); 2024-08-08 -532 (TARGET→TARGET); 2024-06-27 -454 (LEASE_END15→LEASE_END15).
Components: {"agg": {"changed": 0, "off": "EN210:0011", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "controller": {"changed": 7, "off": "EN210:0004", "sum": -2683.95, "wallet_gain": -3992.94, "without_best": -3157.05}, "tranche": {"changed": 0, "off": "EN210:0010", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0012|SENSEX — {"controller": "HEADROOM", "cost": false, "tranche": true, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -188 (without best -188, without best two -188); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': -187.6}. Wallet Δ -188, DD Δ 0.
Tickets: 1 changed (Δ -188: core 0, adds -188; on comparator losers 0, on comparator winners -188); 0 added (0); 0 removed (0).
Best: 2026-05-27 -188 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -188 (LEASE_END15→LEASE_END15).
Components: {"agg": {"changed": 0, "off": "EN210:0011", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "controller": {"changed": 1, "off": "EN210:0004", "sum": -187.6, "wallet_gain": -187.6, "without_best": -187.6}, "tranche": {"changed": 0, "off": "EN210:0010", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0013|NIFTY — {"controller": "HEADROOM", "cost": true, "tranche": false, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, drawdown, neighbours, paired, paired_without_best, support, wallet.
Paired -2,684 (without best -3,157, without best two -3,157); 7 changed campaigns on 7 sessions ['2023', '2024', '2025']; activated states 1. By year {'2023': -277.56, '2024': -2597.01, '2025': 190.62, '2026': 0.0}. Wallet Δ -3,993, DD Δ 875.
Tickets: 7 changed (Δ -2,684: core -333, adds -2,351; on comparator losers 473, on comparator winners -3,157); 0 added (0); 0 removed (0).
Best: 2025-11-11 473 (STOP→STOP); 2025-06-12 -26 (TIME→TIME); 2025-09-02 -257 (TARGET→TARGET). Worst: 2024-07-18 -1,611 (TARGET→TARGET); 2024-08-08 -532 (TARGET→TARGET); 2024-06-27 -454 (LEASE_END15→LEASE_END15).
Components: {"controller": {"changed": 7, "off": "EN210:0005", "sum": -2683.95, "wallet_gain": -3992.94, "without_best": -3157.05}, "cost": {"changed": 0, "off": "EN210:0009", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0013|SENSEX — {"controller": "HEADROOM", "cost": true, "tranche": false, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -188 (without best -188, without best two -188); 1 changed campaigns on 1 sessions ['2026']; activated states 0. By year {'2025': 0.0, '2026': -187.6}. Wallet Δ -188, DD Δ 0.
Tickets: 1 changed (Δ -188: core 0, adds -188; on comparator losers 0, on comparator winners -188); 0 added (0); 0 removed (0).
Best: 2026-05-27 -188 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -188 (LEASE_END15→LEASE_END15).
Components: {"controller": {"changed": 1, "off": "EN210:0005", "sum": -187.6, "wallet_gain": -187.6, "without_best": -187.6}, "cost": {"changed": 0, "off": "EN210:0009", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0014|NIFTY — {"controller": "HEADROOM", "cost": true, "tranche": false, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, drawdown, neighbours, paired, paired_without_best, support, wallet.
Paired -2,684 (without best -3,157, without best two -3,157); 7 changed campaigns on 7 sessions ['2023', '2024', '2025']; activated states 2. By year {'2023': -277.56, '2024': -2597.01, '2025': 190.62, '2026': 0.0}. Wallet Δ -3,993, DD Δ 875.
Tickets: 7 changed (Δ -2,684: core -333, adds -2,351; on comparator losers 473, on comparator winners -3,157); 0 added (0); 0 removed (0).
Best: 2025-11-11 473 (STOP→STOP); 2025-06-12 -26 (TIME→TIME); 2025-09-02 -257 (TARGET→TARGET). Worst: 2024-07-18 -1,611 (TARGET→TARGET); 2024-08-08 -532 (TARGET→TARGET); 2024-06-27 -454 (LEASE_END15→LEASE_END15).
Components: {"agg": {"changed": 0, "off": "EN210:0013", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "controller": {"changed": 7, "off": "EN210:0006", "sum": -2683.95, "wallet_gain": -3992.94, "without_best": -3157.05}, "cost": {"changed": 0, "off": "EN210:0010", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0014|SENSEX — {"controller": "HEADROOM", "cost": true, "tranche": false, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -188 (without best -188, without best two -188); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': -187.6}. Wallet Δ -188, DD Δ 0.
Tickets: 1 changed (Δ -188: core 0, adds -188; on comparator losers 0, on comparator winners -188); 0 added (0); 0 removed (0).
Best: 2026-05-27 -188 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -188 (LEASE_END15→LEASE_END15).
Components: {"agg": {"changed": 0, "off": "EN210:0013", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "controller": {"changed": 1, "off": "EN210:0006", "sum": -187.6, "wallet_gain": -187.6, "without_best": -187.6}, "cost": {"changed": 0, "off": "EN210:0010", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0015|NIFTY — {"controller": "HEADROOM", "cost": true, "tranche": true, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, drawdown, neighbours, paired, paired_without_best, support, wallet.
Paired -2,684 (without best -3,157, without best two -3,157); 7 changed campaigns on 7 sessions ['2023', '2024', '2025']; activated states 1. By year {'2023': -277.56, '2024': -2597.01, '2025': 190.62, '2026': 0.0}. Wallet Δ -3,993, DD Δ 875.
Tickets: 7 changed (Δ -2,684: core -333, adds -2,351; on comparator losers 473, on comparator winners -3,157); 0 added (0); 0 removed (0).
Best: 2025-11-11 473 (STOP→STOP); 2025-06-12 -26 (TIME→TIME); 2025-09-02 -257 (TARGET→TARGET). Worst: 2024-07-18 -1,611 (TARGET→TARGET); 2024-08-08 -532 (TARGET→TARGET); 2024-06-27 -454 (LEASE_END15→LEASE_END15).
Components: {"controller": {"changed": 7, "off": "EN210:0007", "sum": -2683.95, "wallet_gain": -3992.94, "without_best": -3157.05}, "cost": {"changed": 0, "off": "EN210:0011", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "tranche": {"changed": 0, "off": "EN210:0013", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0015|SENSEX — {"controller": "HEADROOM", "cost": true, "tranche": true, "agg": false} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -188 (without best -188, without best two -188); 1 changed campaigns on 1 sessions ['2026']; activated states 0. By year {'2025': 0.0, '2026': -187.6}. Wallet Δ -188, DD Δ 0.
Tickets: 1 changed (Δ -188: core 0, adds -188; on comparator losers 0, on comparator winners -188); 0 added (0); 0 removed (0).
Best: 2026-05-27 -188 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -188 (LEASE_END15→LEASE_END15).
Components: {"controller": {"changed": 1, "off": "EN210:0007", "sum": -187.6, "wallet_gain": -187.6, "without_best": -187.6}, "cost": {"changed": 0, "off": "EN210:0011", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "tranche": {"changed": 0, "off": "EN210:0013", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0016|NIFTY — {"controller": "HEADROOM", "cost": true, "tranche": true, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, drawdown, neighbours, paired, paired_without_best, support, wallet.
Paired -2,684 (without best -3,157, without best two -3,157); 7 changed campaigns on 7 sessions ['2023', '2024', '2025']; activated states 2. By year {'2023': -277.56, '2024': -2597.01, '2025': 190.62, '2026': 0.0}. Wallet Δ -3,993, DD Δ 875.
Tickets: 7 changed (Δ -2,684: core -333, adds -2,351; on comparator losers 473, on comparator winners -3,157); 0 added (0); 0 removed (0).
Best: 2025-11-11 473 (STOP→STOP); 2025-06-12 -26 (TIME→TIME); 2025-09-02 -257 (TARGET→TARGET). Worst: 2024-07-18 -1,611 (TARGET→TARGET); 2024-08-08 -532 (TARGET→TARGET); 2024-06-27 -454 (LEASE_END15→LEASE_END15).
Components: {"agg": {"changed": 0, "off": "EN210:0015", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "controller": {"changed": 7, "off": "EN210:0008", "sum": -2683.95, "wallet_gain": -3992.94, "without_best": -3157.05}, "cost": {"changed": 0, "off": "EN210:0012", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "tranche": {"changed": 0, "off": "EN210:0014", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

## EN210:0016|SENSEX — {"controller": "HEADROOM", "cost": true, "tranche": true, "agg": true} vs 0001
Status **INCONCLUSIVE**, phase zero ACTIVATION_LIMITED. Failed checks: components, delay, neighbours, paired, paired_without_best, recent, support, wallet.
Paired -188 (without best -188, without best two -188); 1 changed campaigns on 1 sessions ['2026']; activated states 1. By year {'2025': 0.0, '2026': -187.6}. Wallet Δ -188, DD Δ 0.
Tickets: 1 changed (Δ -188: core 0, adds -188; on comparator losers 0, on comparator winners -188); 0 added (0); 0 removed (0).
Best: 2026-05-27 -188 (LEASE_END15→LEASE_END15). Worst: 2026-05-27 -188 (LEASE_END15→LEASE_END15).
Components: {"agg": {"changed": 0, "off": "EN210:0015", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "controller": {"changed": 1, "off": "EN210:0008", "sum": -187.6, "wallet_gain": -187.6, "without_best": -187.6}, "cost": {"changed": 0, "off": "EN210:0012", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}, "tranche": {"changed": 0, "off": "EN210:0014", "sum": 0.0, "wallet_gain": 0.0, "without_best": 0.0}}

