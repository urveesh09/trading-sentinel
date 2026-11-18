# Round 11 anatomy — EN126–EN135

**Development evidence only. Every historical date was previously studied.**
Frozen source:c002d8dfba2e820d4580004f4011c3e4c8f12d82. Scored configurations:670; unique semantic calculations:572.
Nomination under frozen criteria:NONE. Nothing deployed.

Every cell/control/source gate is in ANATOMY11-tables.md. Matched contrasts and interactions are in COMPONENTS11.md; parent-level gains/losses/displacement are in components11.json.

| Family | strongest NIFTY cell, selected descriptively after score | adverse net | continuous adverse P | adverse ex-best2 | verdict |
|---|---|---:|---:|---:|---|
| EN126 | EN126:0018 | 13,409.97 | 12,416.60 | 6,434.50 | years |
| EN127 | EN127:0024 | 16,797.00 | 12,901.78 | 6,191.03 | support,years |
| EN128 | EN128:0001 | 8,543.65 | 6,461.82 | 3,624.02 | years |
| EN129 | EN129:0011 | 15,059.27 | 12,042.95 | 8,083.80 | years |
| EN130 | EN130:0011 | 9,288.12 | -3,807.70 | 2,607.46 | support,positive_wallet,no_halt,paired,years |
| EN131 | SOURCE_GATED | | | | Needs20 synchronized packet expiries |
| EN132 | EN132:0006 | -44,443.44 | -3,444.08 | -48,808.00 | positive_wallet,paired,years,entry_delay,transport |
| EN133 | EN133:0006 | 11,822.00 | 10,951.71 | 6,742.97 | support,years |
| EN134 | EN134:0005 | 5,453.44 | 3,987.37 | 805.79 | paired,years |
| EN135 | EN135:0010 | 3,769.49 | 3,769.49 | 566.42 | support,paired,years,entry_delay,fixed_components |

The strongest-cell table is a post-score description, not an out-of-sample ranking. A positive total can fail because of changed-decision support, concentration, recent losses, transport, delayed entries, wallet halt or a stronger fixed comparator.

## Reference books

| Book/index | adverse independent | adverse continuous P | halt |
| REF:B0|NIFTY | 5,840.68 | 4,948.38 | None |
| REF:B1|NIFTY | 2,245.82 | -4,034.97 | 2025-02-13 |
| REF:B1|SENSEX | 4,746.07 | 4,113.68 | None |
| REF:B2|NIFTY | 9,203.05 | 9,630.29 | None |
| REF:E032_native|NIFTY | 11,586.18 | -4,035.53 | 2023-09-14 |
| REF:E032_native|SENSEX | 1,920.62 | 1,516.40 | None |
| REF:EN55_native|NIFTY | 11,056.47 | 11,572.87 | None |
| REF:EN55_native|SENSEX | 2,236.74 | 2,236.74 | None |

## Evidence and limits

All execution prices are modelled from observed bars using the inherited fill/fee/capacity assumptions. Completed-minute fills are not broker cash. Native lot sizes are present-policy normalization, not historical lot sizes.
Corrected sell+1 waits for the actual fill bar, preserving inventory/cash/cooldown; its result is distinct from the archived flawed price-shift stress.
EN131 has a functioning packet admission model and synthetic tests, but lacks the twenty-session evidence floor. No minute-bar substitute or new download was used.
Source dependencies are explicit. SENSEX OI policies are unavailable. EN135 begins at100, uses only completed earlier labels, and acts through real flat/pending/open engine state.
A nomination is a proposal for prospective observation, not permission to deploy or use real capital. No statistical significance claim is made. E03.2/EN55 and their registrations remain unchanged.

Verification:verification11.json; frozen inputs:freeze11.json; implementation contract:IMPL11.md. Financial results are not proof of future return.
