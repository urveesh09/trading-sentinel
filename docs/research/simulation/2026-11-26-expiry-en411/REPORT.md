# Round 38: ten B-successor challenges

Implemented EN411–EN420: 40 registered cells, original B and two fixed-size controls. Dev research only; no push, deployment, provider call or Production changes.

All 197 NIFTY / 63 SENSEX sessions were already studied. Normalized lots, tariffs, synthetic spreads and volume execution remain modeling limitations. No prospective successor is established.

| NIFTY PRIMARY continuous account | Ordinary net | Adverse net | Ordinary marked DD | All purchases +1 minute, independent |
|---|---:|---:|---:|---:|
| B | 36,885.32 | 41,108.13 | 4,889.75 | 8,200.33 |
| EN413:0004 | 37,709.95 | 41,991.22 | 4,889.75 | 3,324.91 |
| EN413:0002 | 37,709.95 | 41,991.22 | 4,889.75 | 0.00 |
| EN418:0003 | 36,952.03 | 42,977.45 | 8,291.78 | 9,721.92 |
| EN419:0004 | 36,885.32 | 41,108.13 | 4,889.75 | 8,200.33 |
| EN419:0003 | 36,885.32 | 41,108.13 | 4,889.75 | 8,200.33 |
| EN419:0002 | 36,885.32 | 41,108.13 | 4,889.75 | 8,200.33 |
| EN419:0001 | 36,885.32 | 41,108.13 | 4,889.75 | 8,200.33 |
| EN417:0004 | 36,885.32 | 41,108.13 | 4,889.75 | 8,200.33 |
| EN417:0003 | 36,885.32 | 41,108.13 | 4,889.75 | 8,200.33 |
| EN417:0002 | 36,885.32 | 41,108.13 | 4,889.75 | 8,200.33 |

## Every family

| Family | Best minimum PRIMARY incremental net | Screen passes |
|---|---:|---:|
| EN411 | -7,406.86 (EN411:0002) | 0 |
| EN412 | 0.00 (EN412:0004) | 0 |
| EN413 | 824.63 (EN413:0004) | 0 |
| EN414 | 0.00 (EN414:0004) | 0 |
| EN415 | 0.00 (EN415:0004) | 0 |
| EN416 | -947.17 (EN416:0004) | 0 |
| EN417 | 0.00 (EN417:0004) | 0 |
| EN418 | 66.71 (EN418:0003) | 0 |
| EN419 | 0.00 (EN419:0004) | 0 |
| EN420 | -245.19 (EN420:0004) | 0 |

Development screen passes: **none**.

Read results.json for every cell, controller, year, stress arm, paired date changes, saved losses, harmed winners and descriptive intervals. The ranking above is retrospective reporting, never the strategy selection rule.

## Verification and limits

{'days': 78260, 'ledgers': 86, 'orders': 28218, 'rule_AGE_CHECK38': 3223, 'rule_DAMAGE_CHECK38': 4611, 'rule_EXIT_INTENT': 12488, 'rule_EXTEND_CHECK38': 336, 'rule_FEE_CAP38': 3205, 'rule_LOCK38': 760, 'rule_LOCK_CHECK38': 64, 'rule_TAIL_BANK38': 152, 'wallet_days': 67080, 'wallets': 516}

The verifier separately reconstructs cash, charges, inventory, synthetic fills, shared bar capacity and recorded new conditions, then reruns whole paths in fresh processes. It does not independently reimplement all ancestral B features or safety decisions. Paper/bar results do not verify an exchange queue.

EN420 selection uses earlier independent case paths only and replays the chosen policy on actual continuous wallet cash. Selection support is exploratory and cannot qualify a strategy. No new auxiliary source, OI/depth model or news alpha was invented.

No runtime configuration or migration changed. Frozen source commit is recorded by Git history; freeze.json records its predecessor as required. All output ledgers are local compressed artifacts, hash-indexed and restored. See COMMANDS.md and INHERITANCE.md.

## Accepted-version and account clarification

Accepted code freeze: **c6b756d2**; final index: **ledger-index-v3.json**. Older ledger-index.json and verification-v2.json are deliberately preserved V2 evidence. Read RECOVERY_V2.md and RECOVERY_V3.md for both corrected implementation mappings. Parameters and pass criteria were not tuned after money.

The delayed-purchase arm moves both initial buys and additions one minute later. It is not an isolated initial-order latency experiment. PRIMARY and AUTHORIZED10 continuous wallet results are separate from independent-session results. A larger adverse net can reflect refused trades; ANATOMY.json separates common exact entry/quantity tranches and exclusive fills.

| PRIMARY continuous account | Ordinary | Adverse | Ordinary marked DD | Studied 2026 ordinary |
|---|---:|---:|---:|---:|
| NIFTY B | 36,885.32 | 41,108.13 | 4,889.75 | 9,421.27 |
| NIFTY EN413:0004 | 37,709.95 | 41,991.22 | 4,889.75 | 10,245.90 |
| NIFTY CTL:FIXED:5000 | 78,563.03 | 85,951.05 | 10,210.47 | 15,931.18 |
| SENSEX B | -1,569.77 | -3,478.73 | 2,661.70 | -2,586.85 |

The larger-size control is not a lower-risk successor. EN413:0004 changes one exposed date and weakens delayed-purchase performance relative to B. No variant is prospectively qualified. See REVIEW38.md for the diagnosis, LESSONS38.md for all family changes, and TRADE_CASE38.md for saved losses and failed tail comparisons.
