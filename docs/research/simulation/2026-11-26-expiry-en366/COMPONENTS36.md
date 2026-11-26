# COMPONENTS36: source, side and role components

> Scope: development evidence on fully exposed history only (minute nifty 2023-01-25..2026-10-27 (197 dates); minute sensex 2025-07-29..2026-10-08 (63 dates); second nifty 2026-11-03..2026-11-09 (2 dates); second nifty_partial 2026-10-27..2026-10-27 (1 dates); second sensex 2026-11-05..2026-11-12 (2 dates)); no row qualifies anything for live trading and no formal significance is claimed.
> Fees and charges are included in every rupee figure (whole rupees). Independent = each date a fresh 30,000 wallet; continuous = one chronological wallet under the named controller (PRIMARY unless stated).
> Component key = position origin (source) | CALL/PUT | campaign role. Component net = realized net minus unresolved premium debit and must sum back to each book's independent net (reconciliation column).

## 1. Every book: component totals

| Book | Scenario | Component | Campaigns | Realized | Unresolved debit | Net | Fees | Reconciliation |
|---|---|---|---|---|---|---|---|---|
| CAL36:EN344:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 133 | -7769 | 0 | -7769 | 6878 | sum -30884 vs net -30884: OK |
| CAL36:EN344:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 156 | -23116 | 0 | -23116 | 8039 | sum -30884 vs net -30884: OK |
| CAL36:EN344:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 122 | 1942 | 0 | 1942 | 6329 | sum -33985 vs net -33985: OK |
| CAL36:EN344:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 117 | -35928 | 0 | -35928 | 5995 | sum -33985 vs net -33985: OK |
| CAL36:EN344:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 133 | -7769 | 0 | -7769 | 6878 | sum -30884 vs net -30884: OK |
| CAL36:EN344:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 156 | -23116 | 0 | -23116 | 8039 | sum -30884 vs net -30884: OK |
| CAL36:EN344:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 122 | 1942 | 0 | 1942 | 6329 | sum -33985 vs net -33985: OK |
| CAL36:EN344:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 117 | -35928 | 0 | -35928 | 5995 | sum -33985 vs net -33985: OK |
| CAL36:EN344:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 19 | -9663 | 0 | -9663 | 964 | sum -7827 vs net -7827: OK |
| CAL36:EN344:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 17 | 1836 | 0 | 1836 | 881 | sum -7827 vs net -7827: OK |
| CAL36:EN344:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 18 | -8289 | 0 | -8289 | 910 | sum -10264 vs net -10264: OK |
| CAL36:EN344:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 15 | -1974 | 0 | -1974 | 771 | sum -10264 vs net -10264: OK |
| CAL36:EN344:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 19 | -9663 | 0 | -9663 | 964 | sum -7827 vs net -7827: OK |
| CAL36:EN344:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 17 | 1836 | 0 | 1836 | 881 | sum -7827 vs net -7827: OK |
| CAL36:EN344:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 18 | -8289 | 0 | -8289 | 910 | sum -10264 vs net -10264: OK |
| CAL36:EN344:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 15 | -1974 | 0 | -1974 | 771 | sum -10264 vs net -10264: OK |
| CAL36:EN352:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 2066 | 0 | 2066 | 726 | sum 32230 vs net 32230: OK |
| CAL36:EN352:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 30164 | 0 | 30164 | 786 | sum 32230 vs net 32230: OK |
| CAL36:EN352:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 4530 | 0 | 4530 | 371 | sum 35717 vs net 35717: OK |
| CAL36:EN352:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 31187 | 0 | 31187 | 582 | sum 35717 vs net 35717: OK |
| CAL36:EN352:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 2066 | 0 | 2066 | 726 | sum 32230 vs net 32230: OK |
| CAL36:EN352:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 30164 | 0 | 30164 | 786 | sum 32230 vs net 32230: OK |
| CAL36:EN352:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 4530 | 0 | 4530 | 371 | sum 35717 vs net 35717: OK |
| CAL36:EN352:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 31187 | 0 | 31187 | 582 | sum 35717 vs net 35717: OK |
| CAL36:EN352:0003~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CAL36:EN352:0003~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CAL36:EN352:0003~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CAL36:EN352:0003~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CAL36:EN360:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 138 | -5004 | 0 | -5004 | 7136 | sum -20476 vs net -20476: OK |
| CAL36:EN360:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 153 | -15472 | 0 | -15472 | 7887 | sum -20476 vs net -20476: OK |
| CAL36:EN360:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 123 | -5416 | 0 | -5416 | 6369 | sum -28424 vs net -28424: OK |
| CAL36:EN360:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 118 | -23007 | 0 | -23007 | 6065 | sum -28424 vs net -28424: OK |
| CAL36:EN360:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 138 | -5004 | 0 | -5004 | 7136 | sum -20476 vs net -20476: OK |
| CAL36:EN360:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 153 | -15472 | 0 | -15472 | 7887 | sum -20476 vs net -20476: OK |
| CAL36:EN360:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 123 | -5416 | 0 | -5416 | 6369 | sum -28424 vs net -28424: OK |
| CAL36:EN360:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 118 | -23007 | 0 | -23007 | 6065 | sum -28424 vs net -28424: OK |
| CAL36:EN360:0003/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 22 | -902 | 0 | -902 | 1130 | sum -530 vs net -530: OK |
| CAL36:EN360:0003/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 15 | 371 | 0 | 371 | 775 | sum -530 vs net -530: OK |
| CAL36:EN360:0003/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 19 | -3171 | 0 | -3171 | 971 | sum -3481 vs net -3481: OK |
| CAL36:EN360:0003/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 14 | -311 | 0 | -311 | 721 | sum -3481 vs net -3481: OK |
| CAL36:EN360:0003/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 22 | -902 | 0 | -902 | 1130 | sum -530 vs net -530: OK |
| CAL36:EN360:0003/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 15 | 371 | 0 | 371 | 775 | sum -530 vs net -530: OK |
| CAL36:EN360:0003/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 19 | -3171 | 0 | -3171 | 971 | sum -3481 vs net -3481: OK |
| CAL36:EN360:0003/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 14 | -311 | 0 | -311 | 721 | sum -3481 vs net -3481: OK |
| CAL36:REF34:B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| CAL36:REF34:B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| CAL36:REF34:B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| CAL36:REF34:B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| CAL36:REF34:B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| CAL36:REF34:B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| CAL36:REF34:B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| CAL36:REF34:B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| CAL36:REF34:B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CAL36:REF34:B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CAL36:REF34:B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CAL36:REF34:B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CAL36:REF34:L/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 15 | -661 | 0 | -661 | 778 | sum 31224 vs net 31224: OK |
| CAL36:REF34:L/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 16 | 31884 | 0 | 31884 | 892 | sum 31224 vs net 31224: OK |
| CAL36:REF34:L/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 7 | 2798 | 0 | 2798 | 368 | sum 35046 vs net 35046: OK |
| CAL36:REF34:L/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 10 | 32249 | 0 | 32249 | 583 | sum 35046 vs net 35046: OK |
| CAL36:REF34:L/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 15 | -661 | 0 | -661 | 778 | sum 31224 vs net 31224: OK |
| CAL36:REF34:L/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 16 | 31884 | 0 | 31884 | 892 | sum 31224 vs net 31224: OK |
| CAL36:REF34:L/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 7 | 2798 | 0 | 2798 | 368 | sum 35046 vs net 35046: OK |
| CAL36:REF34:L/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 10 | 32249 | 0 | 32249 | 583 | sum 35046 vs net 35046: OK |
| CAL36:REF34:L/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CAL36:REF34:L/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CAL36:REF34:L/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CAL36:REF34:L/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:367:DIRECT:2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -116 | 0 | -116 | 103 | sum -116 vs net -116: OK |
| CTL36:367:DIRECT:2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -207 | 0 | -207 | 103 | sum -207 vs net -207: OK |
| CTL36:367:DIRECT:2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -116 | 0 | -116 | 103 | sum -116 vs net -116: OK |
| CTL36:367:DIRECT:2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -207 | 0 | -207 | 103 | sum -207 vs net -207: OK |
| CTL36:367:DIRECT:2/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:DIRECT:2/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:DIRECT:2/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:DIRECT:2/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | -909 | 0 | -909 | 51 | sum -1849 vs net -1849: OK |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -940 | 0 | -940 | 102 | sum -1849 vs net -1849: OK |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1038 | 0 | -1038 | 102 | sum -1038 vs net -1038: OK |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | -909 | 0 | -909 | 51 | sum -1849 vs net -1849: OK |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -940 | 0 | -940 | 102 | sum -1849 vs net -1849: OK |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1038 | 0 | -1038 | 102 | sum -1038 vs net -1038: OK |
| CTL36:367:DIRECT:4/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:DIRECT:4/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:DIRECT:4/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:DIRECT:4/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 3 | -888 | 0 | -888 | 154 | sum 2409 vs net 2409: OK |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 5 | 3298 | 0 | 3298 | 264 | sum 2409 vs net 2409: OK |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -90 | 0 | -90 | 103 | sum 2979 vs net 2979: OK |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 | 3069 | 0 | 3069 | 161 | sum 2979 vs net 2979: OK |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 3 | -888 | 0 | -888 | 154 | sum 2409 vs net 2409: OK |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 5 | 3298 | 0 | 3298 | 264 | sum 2409 vs net 2409: OK |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -90 | 0 | -90 | 103 | sum 2979 vs net 2979: OK |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 | 3069 | 0 | 3069 | 161 | sum 2979 vs net 2979: OK |
| CTL36:367:DIRECT:8/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:DIRECT:8/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:DIRECT:8/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:DIRECT:8/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:2/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:2/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:2/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:2/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:2/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:2/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:2/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:2/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:4/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:4/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:4/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:4/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:4/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:4/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:4/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:4/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:8/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:8/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:8/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:8/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:8/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:8/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:8/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:UNCONDITIONAL:8/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:VELOCITY:2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 55 | -2100 | 0 | -2100 | 2835 | sum -11554 vs net -11554: OK |
| CTL36:367:VELOCITY:2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 52 | -9454 | 0 | -9454 | 2672 | sum -11554 vs net -11554: OK |
| CTL36:367:VELOCITY:2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 25 | 557 | 0 | 557 | 1289 | sum -8776 vs net -8776: OK |
| CTL36:367:VELOCITY:2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 36 | -9334 | 0 | -9334 | 1842 | sum -8776 vs net -8776: OK |
| CTL36:367:VELOCITY:2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 55 | -2100 | 0 | -2100 | 2835 | sum -11554 vs net -11554: OK |
| CTL36:367:VELOCITY:2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 52 | -9454 | 0 | -9454 | 2672 | sum -11554 vs net -11554: OK |
| CTL36:367:VELOCITY:2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 25 | 557 | 0 | 557 | 1289 | sum -8776 vs net -8776: OK |
| CTL36:367:VELOCITY:2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 36 | -9334 | 0 | -9334 | 1842 | sum -8776 vs net -8776: OK |
| CTL36:367:VELOCITY:2/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 8 | -819 | 0 | -819 | 410 | sum -469 vs net -469: OK |
| CTL36:367:VELOCITY:2/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 7 | 351 | 0 | 351 | 362 | sum -469 vs net -469: OK |
| CTL36:367:VELOCITY:2/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 5 | -304 | 0 | -304 | 255 | sum -291 vs net -291: OK |
| CTL36:367:VELOCITY:2/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 6 | 13 | 0 | 13 | 309 | sum -291 vs net -291: OK |
| CTL36:367:VELOCITY:2/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 8 | -819 | 0 | -819 | 410 | sum -469 vs net -469: OK |
| CTL36:367:VELOCITY:2/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 7 | 351 | 0 | 351 | 362 | sum -469 vs net -469: OK |
| CTL36:367:VELOCITY:2/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 5 | -304 | 0 | -304 | 255 | sum -291 vs net -291: OK |
| CTL36:367:VELOCITY:2/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 6 | 13 | 0 | 13 | 309 | sum -291 vs net -291: OK |
| CTL36:367:VELOCITY:4/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 63 | -11030 | 0 | -11030 | 3224 | sum -22571 vs net -22571: OK |
| CTL36:367:VELOCITY:4/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 70 | -11540 | 0 | -11540 | 3604 | sum -22571 vs net -22571: OK |
| CTL36:367:VELOCITY:4/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 30 | -7221 | 0 | -7221 | 1533 | sum -14824 vs net -14824: OK |
| CTL36:367:VELOCITY:4/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 47 | -7603 | 0 | -7603 | 2413 | sum -14824 vs net -14824: OK |
| CTL36:367:VELOCITY:4/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 63 | -11030 | 0 | -11030 | 3224 | sum -22571 vs net -22571: OK |
| CTL36:367:VELOCITY:4/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 70 | -11540 | 0 | -11540 | 3604 | sum -22571 vs net -22571: OK |
| CTL36:367:VELOCITY:4/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 30 | -7221 | 0 | -7221 | 1533 | sum -14824 vs net -14824: OK |
| CTL36:367:VELOCITY:4/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 47 | -7603 | 0 | -7603 | 2413 | sum -14824 vs net -14824: OK |
| CTL36:367:VELOCITY:4/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 10 | -708 | 0 | -708 | 514 | sum -1050 vs net -1050: OK |
| CTL36:367:VELOCITY:4/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 11 | -341 | 0 | -341 | 567 | sum -1050 vs net -1050: OK |
| CTL36:367:VELOCITY:4/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 3 | -15 | 0 | -15 | 153 | sum -962 vs net -962: OK |
| CTL36:367:VELOCITY:4/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 7 | -947 | 0 | -947 | 359 | sum -962 vs net -962: OK |
| CTL36:367:VELOCITY:4/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 10 | -708 | 0 | -708 | 514 | sum -1050 vs net -1050: OK |
| CTL36:367:VELOCITY:4/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 11 | -341 | 0 | -341 | 567 | sum -1050 vs net -1050: OK |
| CTL36:367:VELOCITY:4/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 3 | -15 | 0 | -15 | 153 | sum -962 vs net -962: OK |
| CTL36:367:VELOCITY:4/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 7 | -947 | 0 | -947 | 359 | sum -962 vs net -962: OK |
| CTL36:367:VELOCITY:8/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 70 | -10543 | 0 | -10543 | 3588 | sum -22396 vs net -22396: OK |
| CTL36:367:VELOCITY:8/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 72 | -11854 | 0 | -11854 | 3709 | sum -22396 vs net -22396: OK |
| CTL36:367:VELOCITY:8/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 36 | -7162 | 0 | -7162 | 1845 | sum -15300 vs net -15300: OK |
| CTL36:367:VELOCITY:8/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 45 | -8138 | 0 | -8138 | 2311 | sum -15300 vs net -15300: OK |
| CTL36:367:VELOCITY:8/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 70 | -10543 | 0 | -10543 | 3588 | sum -22396 vs net -22396: OK |
| CTL36:367:VELOCITY:8/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 72 | -11854 | 0 | -11854 | 3709 | sum -22396 vs net -22396: OK |
| CTL36:367:VELOCITY:8/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 36 | -7162 | 0 | -7162 | 1845 | sum -15300 vs net -15300: OK |
| CTL36:367:VELOCITY:8/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 45 | -8138 | 0 | -8138 | 2311 | sum -15300 vs net -15300: OK |
| CTL36:367:VELOCITY:8/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 13 | -4424 | 0 | -4424 | 664 | sum -6408 vs net -6408: OK |
| CTL36:367:VELOCITY:8/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 7 | -1985 | 0 | -1985 | 357 | sum -6408 vs net -6408: OK |
| CTL36:367:VELOCITY:8/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 3 | -1655 | 0 | -1655 | 152 | sum -4221 vs net -4221: OK |
| CTL36:367:VELOCITY:8/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 5 | -2566 | 0 | -2566 | 253 | sum -4221 vs net -4221: OK |
| CTL36:367:VELOCITY:8/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 13 | -4424 | 0 | -4424 | 664 | sum -6408 vs net -6408: OK |
| CTL36:367:VELOCITY:8/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 7 | -1985 | 0 | -1985 | 357 | sum -6408 vs net -6408: OK |
| CTL36:367:VELOCITY:8/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 3 | -1655 | 0 | -1655 | 152 | sum -4221 vs net -4221: OK |
| CTL36:367:VELOCITY:8/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 5 | -2566 | 0 | -2566 | 253 | sum -4221 vs net -4221: OK |
| CTL36:367:ZERO:2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | 519 | 0 | 519 | 53 | sum 519 vs net 519: OK |
| CTL36:367:ZERO:2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | 461 | 0 | 461 | 53 | sum 461 vs net 461: OK |
| CTL36:367:ZERO:2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | 519 | 0 | 519 | 53 | sum 519 vs net 519: OK |
| CTL36:367:ZERO:2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | 461 | 0 | 461 | 53 | sum 461 vs net 461: OK |
| CTL36:367:ZERO:2/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:2/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:2/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:2/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:4/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:4/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:4/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:4/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:4/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:4/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:4/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:4/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:8/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 3 | -1162 | 0 | -1162 | 154 | sum -1358 vs net -1358: OK |
| CTL36:367:ZERO:8/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | -196 | 0 | -196 | 50 | sum -1358 vs net -1358: OK |
| CTL36:367:ZERO:8/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -370 | 0 | -370 | 104 | sum -599 vs net -599: OK |
| CTL36:367:ZERO:8/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | -229 | 0 | -229 | 50 | sum -599 vs net -599: OK |
| CTL36:367:ZERO:8/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 3 | -1162 | 0 | -1162 | 154 | sum -1358 vs net -1358: OK |
| CTL36:367:ZERO:8/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | -196 | 0 | -196 | 50 | sum -1358 vs net -1358: OK |
| CTL36:367:ZERO:8/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -370 | 0 | -370 | 104 | sum -599 vs net -599: OK |
| CTL36:367:ZERO:8/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | -229 | 0 | -229 | 50 | sum -599 vs net -599: OK |
| CTL36:367:ZERO:8/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:8/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:8/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:367:ZERO:8/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:BASERATE/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:BASERATE/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:BASERATE/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:BASERATE/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:BASERATE/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:BASERATE/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:BASERATE/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:BASERATE/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:CASH/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:CASH/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:CASH/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:CASH/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:CASH/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:CASH/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:CASH/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:CASH/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:FIXED_CALL/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 3 | 31 | 0 | 31 | 154 | sum 31 vs net 31: OK |
| CTL36:368:FIXED_CALL/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 3 | 105 | 0 | 105 | 155 | sum 105 vs net 105: OK |
| CTL36:368:FIXED_CALL/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 3 | 31 | 0 | 31 | 154 | sum 31 vs net 31: OK |
| CTL36:368:FIXED_CALL/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 3 | 105 | 0 | 105 | 155 | sum 105 vs net 105: OK |
| CTL36:368:FIXED_CALL/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:FIXED_CALL/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:FIXED_CALL/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:FIXED_CALL/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | -611 | 0 | -611 | 52 | sum -790 vs net -790: OK |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 | -180 | 0 | -180 | 157 | sum -790 vs net -790: OK |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | -663 | 0 | -663 | 52 | sum -180 vs net -180: OK |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 482 | 0 | 482 | 106 | sum -180 vs net -180: OK |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | -611 | 0 | -611 | 52 | sum -790 vs net -790: OK |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 | -180 | 0 | -180 | 157 | sum -790 vs net -790: OK |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | -663 | 0 | -663 | 52 | sum -180 vs net -180: OK |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 482 | 0 | 482 | 106 | sum -180 vs net -180: OK |
| CTL36:368:RANDOM_SIDE/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:RANDOM_SIDE/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:RANDOM_SIDE/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:RANDOM_SIDE/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | -2746 | 0 | -2746 | 614 | sum -2289 vs net -2289: OK |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 15 | 456 | 0 | 456 | 779 | sum -2289 vs net -2289: OK |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 8 | -2307 | 0 | -2307 | 409 | sum -801 vs net -801: OK |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 12 | 1506 | 0 | 1506 | 626 | sum -801 vs net -801: OK |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | -2746 | 0 | -2746 | 614 | sum -2289 vs net -2289: OK |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 15 | 456 | 0 | 456 | 779 | sum -2289 vs net -2289: OK |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 8 | -2307 | 0 | -2307 | 409 | sum -801 vs net -801: OK |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 12 | 1506 | 0 | 1506 | 626 | sum -801 vs net -801: OK |
| CTL36:368:UNCUSHIONED:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 23 | -4169 | 0 | -4169 | 1188 | sum -7521 vs net -7521: OK |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 18 | -3352 | 0 | -3352 | 928 | sum -7521 vs net -7521: OK |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 14 | -3151 | 0 | -3151 | 720 | sum -5456 vs net -5456: OK |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 14 | -2305 | 0 | -2305 | 725 | sum -5456 vs net -5456: OK |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 23 | -4169 | 0 | -4169 | 1188 | sum -7521 vs net -7521: OK |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 18 | -3352 | 0 | -3352 | 928 | sum -7521 vs net -7521: OK |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 14 | -3151 | 0 | -3151 | 720 | sum -5456 vs net -5456: OK |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 14 | -2305 | 0 | -2305 | 725 | sum -5456 vs net -5456: OK |
| CTL36:368:UNCUSHIONED:0002/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0002/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0002/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 24 | -4717 | 0 | -4717 | 1236 | sum -5277 vs net -5277: OK |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 21 | -560 | 0 | -560 | 1090 | sum -5277 vs net -5277: OK |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 15 | -3848 | 0 | -3848 | 770 | sum -3467 vs net -3467: OK |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 12 | 381 | 0 | 381 | 624 | sum -3467 vs net -3467: OK |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 24 | -4717 | 0 | -4717 | 1236 | sum -5277 vs net -5277: OK |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 21 | -560 | 0 | -560 | 1090 | sum -5277 vs net -5277: OK |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 15 | -3848 | 0 | -3848 | 770 | sum -3467 vs net -3467: OK |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 12 | 381 | 0 | 381 | 624 | sum -3467 vs net -3467: OK |
| CTL36:368:UNCUSHIONED:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 22 | -2607 | 0 | -2607 | 1141 | sum -7686 vs net -7686: OK |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 23 | -5079 | 0 | -5079 | 1189 | sum -7686 vs net -7686: OK |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 9 | -1924 | 0 | -1924 | 465 | sum -8174 vs net -8174: OK |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 15 | -6250 | 0 | -6250 | 771 | sum -8174 vs net -8174: OK |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 22 | -2607 | 0 | -2607 | 1141 | sum -7686 vs net -7686: OK |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 23 | -5079 | 0 | -5079 | 1189 | sum -7686 vs net -7686: OK |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 9 | -1924 | 0 | -1924 | 465 | sum -8174 vs net -8174: OK |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 15 | -6250 | 0 | -6250 | 771 | sum -8174 vs net -8174: OK |
| CTL36:368:UNCUSHIONED:0004/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0004/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0004/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 18 | -4258 | 0 | -4258 | 927 | sum -4989 vs net -4989: OK |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 20 | -731 | 0 | -731 | 1036 | sum -4989 vs net -4989: OK |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 10 | -3648 | 0 | -3648 | 512 | sum -4967 vs net -4967: OK |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 11 | -1319 | 0 | -1319 | 568 | sum -4967 vs net -4967: OK |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 18 | -4258 | 0 | -4258 | 927 | sum -4989 vs net -4989: OK |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 20 | -731 | 0 | -731 | 1036 | sum -4989 vs net -4989: OK |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 10 | -3648 | 0 | -3648 | 512 | sum -4967 vs net -4967: OK |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 11 | -1319 | 0 | -1319 | 568 | sum -4967 vs net -4967: OK |
| CTL36:368:UNCUSHIONED:0005/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0005/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0005/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0005/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 39 | -7265 | 0 | -7265 | 2016 | sum -13411 vs net -13411: OK |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 35 | -6147 | 0 | -6147 | 1798 | sum -13411 vs net -13411: OK |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 17 | -792 | 0 | -792 | 880 | sum -10847 vs net -10847: OK |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 20 | -10055 | 0 | -10055 | 1017 | sum -10847 vs net -10847: OK |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 39 | -7265 | 0 | -7265 | 2016 | sum -13411 vs net -13411: OK |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 35 | -6147 | 0 | -6147 | 1798 | sum -13411 vs net -13411: OK |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 17 | -792 | 0 | -792 | 880 | sum -10847 vs net -10847: OK |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 20 | -10055 | 0 | -10055 | 1017 | sum -10847 vs net -10847: OK |
| CTL36:368:UNCUSHIONED:0006/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0006/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0006/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:368:UNCUSHIONED:0006/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 78 | -14146 | 0 | -14146 | 4026 | sum -26708 vs net -26708: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 107 | -12562 | 0 | -12562 | 5542 | sum -26708 vs net -26708: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 41 | -3158 | 0 | -3158 | 2124 | sum -5202 vs net -5202: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 39 | -2045 | 0 | -2045 | 2022 | sum -5202 vs net -5202: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 78 | -14146 | 0 | -14146 | 4026 | sum -26708 vs net -26708: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 107 | -12562 | 0 | -12562 | 5542 | sum -26708 vs net -26708: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 41 | -3158 | 0 | -3158 | 2124 | sum -5202 vs net -5202: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 39 | -2045 | 0 | -2045 | 2022 | sum -5202 vs net -5202: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 12 | -2647 | 0 | -2647 | 615 | sum -3886 vs net -3886: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 10 | -1239 | 0 | -1239 | 516 | sum -3886 vs net -3886: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 6 | -1764 | 0 | -1764 | 309 | sum -2599 vs net -2599: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 9 | -835 | 0 | -835 | 467 | sum -2599 vs net -2599: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 12 | -2647 | 0 | -2647 | 615 | sum -3886 vs net -3886: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 10 | -1239 | 0 | -1239 | 516 | sum -3886 vs net -3886: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 6 | -1764 | 0 | -1764 | 309 | sum -2599 vs net -2599: OK |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 9 | -835 | 0 | -835 | 467 | sum -2599 vs net -2599: OK |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 90 | -16780 | 0 | -16780 | 4647 | sum -29341 vs net -29341: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 104 | -12561 | 0 | -12561 | 5379 | sum -29341 vs net -29341: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 45 | 160 | 0 | 160 | 2339 | sum -2480 vs net -2480: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 35 | -2640 | 0 | -2640 | 1808 | sum -2480 vs net -2480: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 90 | -16780 | 0 | -16780 | 4647 | sum -29341 vs net -29341: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 104 | -12561 | 0 | -12561 | 5379 | sum -29341 vs net -29341: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 45 | 160 | 0 | 160 | 2339 | sum -2480 vs net -2480: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 35 | -2640 | 0 | -2640 | 1808 | sum -2480 vs net -2480: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 18 | -5810 | 0 | -5810 | 920 | sum -3081 vs net -3081: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 14 | 2729 | 0 | 2729 | 735 | sum -3081 vs net -3081: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 10 | -3686 | 0 | -3686 | 513 | sum -3703 vs net -3703: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 10 | -17 | 0 | -17 | 522 | sum -3703 vs net -3703: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 18 | -5810 | 0 | -5810 | 920 | sum -3081 vs net -3081: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 14 | 2729 | 0 | 2729 | 735 | sum -3081 vs net -3081: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 10 | -3686 | 0 | -3686 | 513 | sum -3703 vs net -3703: OK |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 10 | -17 | 0 | -17 | 522 | sum -3703 vs net -3703: OK |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 107 | -22153 | 0 | -22153 | 5522 | sum -44931 vs net -44931: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 125 | -22779 | 0 | -22779 | 6454 | sum -44931 vs net -44931: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 54 | -4633 | 0 | -4633 | 2800 | sum -12831 vs net -12831: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 44 | -8198 | 0 | -8198 | 2267 | sum -12831 vs net -12831: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 107 | -22153 | 0 | -22153 | 5522 | sum -44931 vs net -44931: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 125 | -22779 | 0 | -22779 | 6454 | sum -44931 vs net -44931: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 54 | -4633 | 0 | -4633 | 2800 | sum -12831 vs net -12831: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 44 | -8198 | 0 | -8198 | 2267 | sum -12831 vs net -12831: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 18 | -7417 | 0 | -7417 | 915 | sum -2344 vs net -2344: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 16 | 5073 | 0 | 5073 | 844 | sum -2344 vs net -2344: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 9 | -4901 | 0 | -4901 | 457 | sum -591 vs net -591: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 11 | 4310 | 0 | 4310 | 582 | sum -591 vs net -591: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 18 | -7417 | 0 | -7417 | 915 | sum -2344 vs net -2344: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 16 | 5073 | 0 | 5073 | 844 | sum -2344 vs net -2344: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 9 | -4901 | 0 | -4901 | 457 | sum -591 vs net -591: OK |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 11 | 4310 | 0 | 4310 | 582 | sum -591 vs net -591: OK |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | -519 | 0 | -519 | 51 | sum -1863 vs net -1863: OK |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 5 | -1343 | 0 | -1343 | 258 | sum -1863 vs net -1863: OK |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | -422 | 0 | -422 | 52 | sum -1272 vs net -1272: OK |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 | -850 | 0 | -850 | 206 | sum -1272 vs net -1272: OK |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | -519 | 0 | -519 | 51 | sum -1863 vs net -1863: OK |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 5 | -1343 | 0 | -1343 | 258 | sum -1863 vs net -1863: OK |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | -422 | 0 | -422 | 52 | sum -1272 vs net -1272: OK |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 | -850 | 0 | -850 | 206 | sum -1272 vs net -1272: OK |
| CTL36:369:V0EXIT:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0002/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0002/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0002/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0002/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0002/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0002/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0002/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 | -1265 | 0 | -1265 | 361 | sum -4798 vs net -4798: OK |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 9 | -3534 | 0 | -3534 | 463 | sum -4798 vs net -4798: OK |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 1394 | 0 | 1394 | 107 | sum -780 vs net -780: OK |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 | -2175 | 0 | -2175 | 202 | sum -780 vs net -780: OK |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 | -1265 | 0 | -1265 | 361 | sum -4798 vs net -4798: OK |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 9 | -3534 | 0 | -3534 | 463 | sum -4798 vs net -4798: OK |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 1394 | 0 | 1394 | 107 | sum -780 vs net -780: OK |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 | -2175 | 0 | -2175 | 202 | sum -780 vs net -780: OK |
| CTL36:369:V0EXIT:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 8 | -2332 | 0 | -2332 | 411 | sum -3385 vs net -3385: OK |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 | -1054 | 0 | -1054 | 566 | sum -3385 vs net -3385: OK |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 3 | -792 | 0 | -792 | 155 | sum -2140 vs net -2140: OK |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 7 | -1347 | 0 | -1347 | 359 | sum -2140 vs net -2140: OK |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 8 | -2332 | 0 | -2332 | 411 | sum -3385 vs net -3385: OK |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 11 | -1054 | 0 | -1054 | 566 | sum -3385 vs net -3385: OK |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 3 | -792 | 0 | -792 | 155 | sum -2140 vs net -2140: OK |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 7 | -1347 | 0 | -1347 | 359 | sum -2140 vs net -2140: OK |
| CTL36:369:V0EXIT:0004/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0004/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0004/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 8 | -1883 | 0 | -1883 | 411 | sum -5022 vs net -5022: OK |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 10 | -3138 | 0 | -3138 | 516 | sum -5022 vs net -5022: OK |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 1394 | 0 | 1394 | 107 | sum -463 vs net -463: OK |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 | -1857 | 0 | -1857 | 255 | sum -463 vs net -463: OK |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 8 | -1883 | 0 | -1883 | 411 | sum -5022 vs net -5022: OK |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 10 | -3138 | 0 | -3138 | 516 | sum -5022 vs net -5022: OK |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 1394 | 0 | 1394 | 107 | sum -463 vs net -463: OK |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 | -1857 | 0 | -1857 | 255 | sum -463 vs net -463: OK |
| CTL36:369:V0EXIT:0005/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0005/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0005/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0005/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 4 | -1758 | 0 | -1758 | 204 | sum -1484 vs net -1484: OK |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 13 | 274 | 0 | 274 | 675 | sum -1484 vs net -1484: OK |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 343 | 0 | 343 | 53 | sum 250 vs net 250: OK |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | -93 | 0 | -93 | 415 | sum 250 vs net 250: OK |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 4 | -1758 | 0 | -1758 | 204 | sum -1484 vs net -1484: OK |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 13 | 274 | 0 | 274 | 675 | sum -1484 vs net -1484: OK |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 343 | 0 | 343 | 53 | sum 250 vs net 250: OK |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | -93 | 0 | -93 | 415 | sum 250 vs net 250: OK |
| CTL36:369:V0EXIT:0006/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0006/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0006/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:369:V0EXIT:0006/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1395 vs net 1395: OK |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 | 279 | 0 | 279 | 157 | sum 1395 vs net 1395: OK |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1148 vs net 1148: OK |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 | 97 | 0 | 97 | 156 | sum 1148 vs net 1148: OK |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1395 vs net 1395: OK |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 | 279 | 0 | 279 | 157 | sum 1395 vs net 1395: OK |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1148 vs net 1148: OK |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 | 97 | 0 | 97 | 156 | sum 1148 vs net 1148: OK |
| CTL36:370:COMMON:10_2/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:10_2/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:10_2/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:10_2/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1395 vs net 1395: OK |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 | 279 | 0 | 279 | 157 | sum 1395 vs net 1395: OK |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1148 vs net 1148: OK |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 | 97 | 0 | 97 | 156 | sum 1148 vs net 1148: OK |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1395 vs net 1395: OK |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 | 279 | 0 | 279 | 157 | sum 1395 vs net 1395: OK |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1148 vs net 1148: OK |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 | 97 | 0 | 97 | 156 | sum 1148 vs net 1148: OK |
| CTL36:370:COMMON:10_3/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:10_3/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:10_3/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:10_3/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 1459 | 0 | 1459 | 105 | sum 2133 vs net 2133: OK |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 2133 vs net 2133: OK |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 1355 | 0 | 1355 | 104 | sum 1899 vs net 1899: OK |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1899 vs net 1899: OK |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 1459 | 0 | 1459 | 105 | sum 2133 vs net 2133: OK |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 2133 vs net 2133: OK |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 1355 | 0 | 1355 | 104 | sum 1899 vs net 1899: OK |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1899 vs net 1899: OK |
| CTL36:370:COMMON:5_2/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:5_2/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:5_2/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:5_2/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 1459 | 0 | 1459 | 105 | sum 2133 vs net 2133: OK |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 2133 vs net 2133: OK |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 1355 | 0 | 1355 | 104 | sum 1899 vs net 1899: OK |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1899 vs net 1899: OK |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 1459 | 0 | 1459 | 105 | sum 2133 vs net 2133: OK |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 2133 vs net 2133: OK |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 1355 | 0 | 1355 | 104 | sum 1899 vs net 1899: OK |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1899 vs net 1899: OK |
| CTL36:370:COMMON:5_3/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:5_3/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:5_3/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:COMMON:5_3/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 1110 | 0 | 1110 | 106 | sum 26 vs net 26: OK |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 | -1083 | 0 | -1083 | 154 | sum 26 vs net 26: OK |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 980 | 0 | 980 | 106 | sum -273 vs net -273: OK |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 | -1252 | 0 | -1252 | 154 | sum -273 vs net -273: OK |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 1110 | 0 | 1110 | 106 | sum 26 vs net 26: OK |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 | -1083 | 0 | -1083 | 154 | sum 26 vs net 26: OK |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 980 | 0 | 980 | 106 | sum -273 vs net -273: OK |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 | -1252 | 0 | -1252 | 154 | sum -273 vs net -273: OK |
| CTL36:370:OWN:10_2/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:10_2/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:10_2/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:10_2/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 1110 | 0 | 1110 | 106 | sum 26 vs net 26: OK |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 | -1083 | 0 | -1083 | 154 | sum 26 vs net 26: OK |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 980 | 0 | 980 | 106 | sum -273 vs net -273: OK |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 | -1252 | 0 | -1252 | 154 | sum -273 vs net -273: OK |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 1110 | 0 | 1110 | 106 | sum 26 vs net 26: OK |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 | -1083 | 0 | -1083 | 154 | sum 26 vs net 26: OK |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 980 | 0 | 980 | 106 | sum -273 vs net -273: OK |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 | -1252 | 0 | -1252 | 154 | sum -273 vs net -273: OK |
| CTL36:370:OWN:10_3/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:10_3/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:10_3/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:10_3/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 811 | 0 | 811 | 106 | sum 2847 vs net 2847: OK |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 2036 | 0 | 2036 | 109 | sum 2847 vs net 2847: OK |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 2925 vs net 2925: OK |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 1873 | 0 | 1873 | 109 | sum 2925 vs net 2925: OK |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 811 | 0 | 811 | 106 | sum 2847 vs net 2847: OK |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 2036 | 0 | 2036 | 109 | sum 2847 vs net 2847: OK |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 2925 vs net 2925: OK |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 1873 | 0 | 1873 | 109 | sum 2925 vs net 2925: OK |
| CTL36:370:OWN:5_2/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:5_2/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:5_2/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:5_2/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 811 | 0 | 811 | 106 | sum 2847 vs net 2847: OK |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 2036 | 0 | 2036 | 109 | sum 2847 vs net 2847: OK |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 2925 vs net 2925: OK |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 1873 | 0 | 1873 | 109 | sum 2925 vs net 2925: OK |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 811 | 0 | 811 | 106 | sum 2847 vs net 2847: OK |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 2036 | 0 | 2036 | 109 | sum 2847 vs net 2847: OK |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 2925 vs net 2925: OK |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 1873 | 0 | 1873 | 109 | sum 2925 vs net 2925: OK |
| CTL36:370:OWN:5_3/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:5_3/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:5_3/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:OWN:5_3/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 3963 vs net 3963: OK |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 3321 | 0 | 3321 | 111 | sum 3963 vs net 3963: OK |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 3927 vs net 3927: OK |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 3159 | 0 | 3159 | 110 | sum 3927 vs net 3927: OK |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 3963 vs net 3963: OK |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 3321 | 0 | 3321 | 111 | sum 3963 vs net 3963: OK |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 3927 vs net 3927: OK |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 3159 | 0 | 3159 | 110 | sum 3927 vs net 3927: OK |
| CTL36:370:SHUFFLED:10_2/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:10_2/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:10_2/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:10_2/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 797 | 0 | 797 | 103 | sum 3085 vs net 3085: OK |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 4 | 2288 | 0 | 2288 | 214 | sum 3085 vs net 3085: OK |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 703 | 0 | 703 | 103 | sum 3491 vs net 3491: OK |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 | 2789 | 0 | 2789 | 162 | sum 3491 vs net 3491: OK |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 797 | 0 | 797 | 103 | sum 3085 vs net 3085: OK |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 4 | 2288 | 0 | 2288 | 214 | sum 3085 vs net 3085: OK |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 703 | 0 | 703 | 103 | sum 3491 vs net 3491: OK |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 | 2789 | 0 | 2789 | 162 | sum 3491 vs net 3491: OK |
| CTL36:370:SHUFFLED:10_3/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:10_3/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:10_3/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:10_3/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 588 vs net 588: OK |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 | -53 | 0 | -53 | 157 | sum 588 vs net 588: OK |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 588 vs net 588: OK |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 | -53 | 0 | -53 | 157 | sum 588 vs net 588: OK |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:370:SHUFFLED:5_2/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:5_2/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:5_2/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:5_2/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 588 vs net 588: OK |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 | -53 | 0 | -53 | 157 | sum 588 vs net 588: OK |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 588 vs net 588: OK |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 | -53 | 0 | -53 | 157 | sum 588 vs net 588: OK |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:370:SHUFFLED:5_3/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:5_3/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:5_3/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:SHUFFLED:5_3/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:10_2/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:10_2/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:10_2/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:10_2/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:10_3/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:10_3/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:10_3/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:10_3/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:5_2/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:5_2/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:5_2/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:5_2/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| CTL36:370:V0SAME:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:370:V0SAME:5_3/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:5_3/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:5_3/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:370:V0SAME:5_3/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 18 | -8854 | 0 | -8854 | 914 | sum -9780 vs net -9780: OK |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 19 | -926 | 0 | -926 | 981 | sum -9780 vs net -9780: OK |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 7 | -3937 | 0 | -3937 | 353 | sum -4314 vs net -4314: OK |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 16 | -377 | 0 | -377 | 829 | sum -4314 vs net -4314: OK |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 18 | -8854 | 0 | -8854 | 914 | sum -9780 vs net -9780: OK |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 19 | -926 | 0 | -926 | 981 | sum -9780 vs net -9780: OK |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 7 | -3937 | 0 | -3937 | 353 | sum -4314 vs net -4314: OK |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 16 | -377 | 0 | -377 | 829 | sum -4314 vs net -4314: OK |
| CTL36:371:CONT_EXPERT:20/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:CONT_EXPERT:20/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:CONT_EXPERT:20/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:CONT_EXPERT:20/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 18 | -8854 | 0 | -8854 | 914 | sum -9780 vs net -9780: OK |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 19 | -926 | 0 | -926 | 981 | sum -9780 vs net -9780: OK |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 7 | -3937 | 0 | -3937 | 353 | sum -4314 vs net -4314: OK |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 16 | -377 | 0 | -377 | 829 | sum -4314 vs net -4314: OK |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 18 | -8854 | 0 | -8854 | 914 | sum -9780 vs net -9780: OK |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 19 | -926 | 0 | -926 | 981 | sum -9780 vs net -9780: OK |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 7 | -3937 | 0 | -3937 | 353 | sum -4314 vs net -4314: OK |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 16 | -377 | 0 | -377 | 829 | sum -4314 vs net -4314: OK |
| CTL36:371:CONT_EXPERT:40/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:CONT_EXPERT:40/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:CONT_EXPERT:40/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:CONT_EXPERT:40/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | -1070 | 0 | -1070 | 621 | sum -2798 vs net -2798: OK |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 25 | -1728 | 0 | -1728 | 1293 | sum -2798 vs net -2798: OK |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 9 | 339 | 0 | 339 | 467 | sum -4408 vs net -4408: OK |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 19 | -4747 | 0 | -4747 | 977 | sum -4408 vs net -4408: OK |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | -1070 | 0 | -1070 | 621 | sum -2798 vs net -2798: OK |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 25 | -1728 | 0 | -1728 | 1293 | sum -2798 vs net -2798: OK |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 9 | 339 | 0 | 339 | 467 | sum -4408 vs net -4408: OK |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 19 | -4747 | 0 | -4747 | 977 | sum -4408 vs net -4408: OK |
| CTL36:371:REV_EXPERT:20/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:REV_EXPERT:20/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:REV_EXPERT:20/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:REV_EXPERT:20/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | -1070 | 0 | -1070 | 621 | sum -2798 vs net -2798: OK |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 25 | -1728 | 0 | -1728 | 1293 | sum -2798 vs net -2798: OK |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 9 | 339 | 0 | 339 | 467 | sum -4408 vs net -4408: OK |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 19 | -4747 | 0 | -4747 | 977 | sum -4408 vs net -4408: OK |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | -1070 | 0 | -1070 | 621 | sum -2798 vs net -2798: OK |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 25 | -1728 | 0 | -1728 | 1293 | sum -2798 vs net -2798: OK |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 9 | 339 | 0 | 339 | 467 | sum -4408 vs net -4408: OK |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 19 | -4747 | 0 | -4747 | 977 | sum -4408 vs net -4408: OK |
| CTL36:371:REV_EXPERT:40/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:REV_EXPERT:40/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:REV_EXPERT:40/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:REV_EXPERT:40/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -240 | 0 | -240 | 103 | sum 2665 vs net 2665: OK |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 2905 | 0 | 2905 | 111 | sum 2665 vs net 2665: OK |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -337 | 0 | -337 | 103 | sum 2405 vs net 2405: OK |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 2743 | 0 | 2743 | 111 | sum 2405 vs net 2405: OK |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -240 | 0 | -240 | 103 | sum 2665 vs net 2665: OK |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 2905 | 0 | 2905 | 111 | sum 2665 vs net 2665: OK |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -337 | 0 | -337 | 103 | sum 2405 vs net 2405: OK |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 2743 | 0 | 2743 | 111 | sum 2405 vs net 2405: OK |
| CTL36:371:SHUFFLED:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0002/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0002/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0002/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0002/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0002/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0002/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0002/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 460 | 0 | 460 | 105 | sum 148 vs net 148: OK |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 | -313 | 0 | -313 | 157 | sum 148 vs net 148: OK |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | -519 | 0 | -519 | 51 | sum -987 vs net -987: OK |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 | -468 | 0 | -468 | 156 | sum -987 vs net -987: OK |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 460 | 0 | 460 | 105 | sum 148 vs net 148: OK |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 | -313 | 0 | -313 | 157 | sum 148 vs net 148: OK |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | -519 | 0 | -519 | 51 | sum -987 vs net -987: OK |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 | -468 | 0 | -468 | 156 | sum -987 vs net -987: OK |
| CTL36:371:SHUFFLED:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0004/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0004/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0004/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0004/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0004/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0004/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:371:SHUFFLED:0004/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -797 | 0 | -797 | 102 | sum -1238 vs net -1238: OK |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 | -441 | 0 | -441 | 155 | sum -1238 vs net -1238: OK |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -885 | 0 | -885 | 102 | sum -1653 vs net -1653: OK |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -768 | 0 | -768 | 102 | sum -1653 vs net -1653: OK |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -797 | 0 | -797 | 102 | sum -1238 vs net -1238: OK |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 | -441 | 0 | -441 | 155 | sum -1238 vs net -1238: OK |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -885 | 0 | -885 | 102 | sum -1653 vs net -1653: OK |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -768 | 0 | -768 | 102 | sum -1653 vs net -1653: OK |
| CTL36:373:NEAR_ONLY:2500/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:NEAR_ONLY:2500/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:NEAR_ONLY:2500/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:NEAR_ONLY:2500/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | -712 | 0 | -712 | 53 | sum -1437 vs net -1437: OK |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 4 | -724 | 0 | -724 | 217 | sum -1437 vs net -1437: OK |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1415 | 0 | -1415 | 105 | sum -1415 vs net -1415: OK |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | -712 | 0 | -712 | 53 | sum -1437 vs net -1437: OK |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 4 | -724 | 0 | -724 | 217 | sum -1437 vs net -1437: OK |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1415 | 0 | -1415 | 105 | sum -1415 vs net -1415: OK |
| CTL36:373:NEAR_ONLY:5000/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:NEAR_ONLY:5000/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:NEAR_ONLY:5000/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:NEAR_ONLY:5000/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 | -336 | 0 | -336 | 346 | sum -12 vs net -12: OK |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 10 | 324 | 0 | 324 | 498 | sum -12 vs net -12: OK |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | -506 | 0 | -506 | 298 | sum -217 vs net -217: OK |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 | 289 | 0 | 289 | 251 | sum -217 vs net -217: OK |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 | -336 | 0 | -336 | 346 | sum -12 vs net -12: OK |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 10 | 324 | 0 | 324 | 498 | sum -12 vs net -12: OK |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | -506 | 0 | -506 | 298 | sum -217 vs net -217: OK |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 | 289 | 0 | 289 | 251 | sum -217 vs net -217: OK |
| CTL36:373:ONE_LOT:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 10 | -1500 | 0 | -1500 | 492 | sum -3516 vs net -3516: OK |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 16 | -2017 | 0 | -2017 | 788 | sum -3516 vs net -3516: OK |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 8 | -983 | 0 | -983 | 392 | sum -2865 vs net -2865: OK |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | -1882 | 0 | -1882 | 393 | sum -2865 vs net -2865: OK |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 10 | -1500 | 0 | -1500 | 492 | sum -3516 vs net -3516: OK |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 16 | -2017 | 0 | -2017 | 788 | sum -3516 vs net -3516: OK |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 8 | -983 | 0 | -983 | 392 | sum -2865 vs net -2865: OK |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | -1882 | 0 | -1882 | 393 | sum -2865 vs net -2865: OK |
| CTL36:373:ONE_LOT:0002/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0002/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0002/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 | -336 | 0 | -336 | 346 | sum -12 vs net -12: OK |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 10 | 324 | 0 | 324 | 498 | sum -12 vs net -12: OK |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | -506 | 0 | -506 | 298 | sum -217 vs net -217: OK |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 | 289 | 0 | 289 | 251 | sum -217 vs net -217: OK |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 | -336 | 0 | -336 | 346 | sum -12 vs net -12: OK |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 10 | 324 | 0 | 324 | 498 | sum -12 vs net -12: OK |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | -506 | 0 | -506 | 298 | sum -217 vs net -217: OK |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 | 289 | 0 | 289 | 251 | sum -217 vs net -217: OK |
| CTL36:373:ONE_LOT:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 10 | -1500 | 0 | -1500 | 492 | sum -2154 vs net -2154: OK |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 16 | -654 | 0 | -654 | 787 | sum -2154 vs net -2154: OK |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 8 | -983 | 0 | -983 | 392 | sum -1483 vs net -1483: OK |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | -499 | 0 | -499 | 392 | sum -1483 vs net -1483: OK |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 10 | -1500 | 0 | -1500 | 492 | sum -2154 vs net -2154: OK |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 16 | -654 | 0 | -654 | 787 | sum -2154 vs net -2154: OK |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 8 | -983 | 0 | -983 | 392 | sum -1483 vs net -1483: OK |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | -499 | 0 | -499 | 392 | sum -1483 vs net -1483: OK |
| CTL36:373:ONE_LOT:0004/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0004/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ONE_LOT:0004/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ORIG_ONLY:2500/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 5 | 1058 | 0 | 1058 | 261 | sum 3892 vs net 3892: OK |
| CTL36:373:ORIG_ONLY:2500/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 8 | 2833 | 0 | 2833 | 423 | sum 3892 vs net 3892: OK |
| CTL36:373:ORIG_ONLY:2500/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 4 | 578 | 0 | 578 | 208 | sum 3627 vs net 3627: OK |
| CTL36:373:ORIG_ONLY:2500/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 | 3049 | 0 | 3049 | 162 | sum 3627 vs net 3627: OK |
| CTL36:373:ORIG_ONLY:2500/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 5 | 1058 | 0 | 1058 | 261 | sum 3892 vs net 3892: OK |
| CTL36:373:ORIG_ONLY:2500/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 8 | 2833 | 0 | 2833 | 423 | sum 3892 vs net 3892: OK |
| CTL36:373:ORIG_ONLY:2500/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 4 | 578 | 0 | 578 | 208 | sum 3627 vs net 3627: OK |
| CTL36:373:ORIG_ONLY:2500/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 | 3049 | 0 | 3049 | 162 | sum 3627 vs net 3627: OK |
| CTL36:373:ORIG_ONLY:2500/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ORIG_ONLY:2500/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ORIG_ONLY:2500/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ORIG_ONLY:2500/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ORIG_ONLY:5000/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 8 | -127 | 0 | -127 | 462 | sum 666 vs net 666: OK |
| CTL36:373:ORIG_ONLY:5000/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 14 | 794 | 0 | 794 | 809 | sum 666 vs net 666: OK |
| CTL36:373:ORIG_ONLY:5000/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 7 | -2091 | 0 | -2091 | 401 | sum -3727 vs net -3727: OK |
| CTL36:373:ORIG_ONLY:5000/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 7 | -1635 | 0 | -1635 | 400 | sum -3727 vs net -3727: OK |
| CTL36:373:ORIG_ONLY:5000/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 8 | -513 | 0 | -513 | 457 | sum 739 vs net 739: OK |
| CTL36:373:ORIG_ONLY:5000/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 14 | 1251 | 0 | 1251 | 796 | sum 739 vs net 739: OK |
| CTL36:373:ORIG_ONLY:5000/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 7 | -2091 | 0 | -2091 | 401 | sum -3035 vs net -3035: OK |
| CTL36:373:ORIG_ONLY:5000/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 7 | -944 | 0 | -944 | 395 | sum -3035 vs net -3035: OK |
| CTL36:373:ORIG_ONLY:5000/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ORIG_ONLY:5000/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ORIG_ONLY:5000/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:373:ORIG_ONLY:5000/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:15/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:15/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:15/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:15/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:15/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:15/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:15/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:15/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:15/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:15/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:15/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:15/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:30/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:30/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:30/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:30/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:30/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:30/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:30/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:30/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:30/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:30/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:30/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:30/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:5/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:5/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:5/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:5/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:5/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:5/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:5/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:5/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:5/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:5/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:5/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_1PCT_REF:5/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:15/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:15/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:15/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:15/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:30/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:30/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:30/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:30/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:5/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:5/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:5/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:FIXED_2PCT:5/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0001/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0001/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0001/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0001/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0002/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0002/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0002/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0002/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0003/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0003/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0003/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0003/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0004/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0004/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0004/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0004/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0005/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0005/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0005/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0005/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0006/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0006/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0006/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:ONE_LOT:0006/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:15/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:15/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:15/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:15/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:30/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:30/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:30/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:30/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:5/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:5/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:5/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:374:UNCAPPED:5/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 1959 | 0 | 1959 | 726 | sum 13718 vs net 13718: OK |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 11759 | 0 | 11759 | 750 | sum 13718 vs net 13718: OK |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 4423 | 0 | 4423 | 370 | sum 17532 vs net 17532: OK |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 13109 | 0 | 13109 | 547 | sum 17532 vs net 17532: OK |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 1959 | 0 | 1959 | 726 | sum 13718 vs net 13718: OK |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 11759 | 0 | 11759 | 750 | sum 13718 vs net 13718: OK |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 4423 | 0 | 4423 | 370 | sum 17532 vs net 17532: OK |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 13109 | 0 | 13109 | 547 | sum 17532 vs net 17532: OK |
| CTL36:375:FIXED_HOLD~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:375:FIXED_HOLD~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:375:FIXED_HOLD~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:375:FIXED_HOLD~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 2952 | 0 | 2952 | 110 | sum 2952 vs net 2952: OK |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 2809 | 0 | 2809 | 109 | sum 2809 vs net 2809: OK |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 2952 | 0 | 2952 | 110 | sum 2952 vs net 2952: OK |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 2809 | 0 | 2809 | 109 | sum 2809 vs net 2809: OK |
| CTL36:375:FIXED_HOLD~B/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~B/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 1003 | 0 | 1003 | 105 | sum 654 vs net 654: OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | -349 | 0 | -349 | 50 | sum 654 vs net 654: OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 880 | 0 | 880 | 105 | sum 478 vs net 478: OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | -401 | 0 | -401 | 50 | sum 478 vs net 478: OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 1003 | 0 | 1003 | 105 | sum 654 vs net 654: OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | -349 | 0 | -349 | 50 | sum 654 vs net 654: OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 880 | 0 | 880 | 105 | sum 478 vs net 478: OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | -401 | 0 | -401 | 50 | sum 478 vs net 478: OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:FIXED_HOLD~MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 6260 | 0 | 6260 | 734 | sum 34825 vs net 34825: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 28565 | 0 | 28565 | 731 | sum 34825 vs net 34825: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37848 vs net 37848: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 29649 | 0 | 29649 | 527 | sum 37848 vs net 37848: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 6260 | 0 | 6260 | 734 | sum 34825 vs net 34825: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 28565 | 0 | 28565 | 731 | sum 34825 vs net 34825: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37848 vs net 37848: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 29649 | 0 | 29649 | 527 | sum 37848 vs net 37848: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -651 | 0 | -651 | 102 | sum -871 vs net -871: OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | -220 | 0 | -220 | 51 | sum -871 vs net -871: OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -742 | 0 | -742 | 102 | sum -1014 vs net -1014: OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | -272 | 0 | -272 | 51 | sum -1014 vs net -1014: OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -651 | 0 | -651 | 102 | sum -871 vs net -871: OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | -220 | 0 | -220 | 51 | sum -871 vs net -871: OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -742 | 0 | -742 | 102 | sum -1014 vs net -1014: OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | -272 | 0 | -272 | 51 | sum -1014 vs net -1014: OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 6260 | 0 | 6260 | 734 | sum 34825 vs net 34825: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 28565 | 0 | 28565 | 731 | sum 34825 vs net 34825: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37848 vs net 37848: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 29649 | 0 | 29649 | 527 | sum 37848 vs net 37848: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 6260 | 0 | 6260 | 734 | sum 34825 vs net 34825: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 28565 | 0 | 28565 | 731 | sum 34825 vs net 34825: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37848 vs net 37848: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 29649 | 0 | 29649 | 527 | sum 37848 vs net 37848: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -651 | 0 | -651 | 102 | sum -871 vs net -871: OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | -220 | 0 | -220 | 51 | sum -871 vs net -871: OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -742 | 0 | -742 | 102 | sum -1014 vs net -1014: OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | -272 | 0 | -272 | 51 | sum -1014 vs net -1014: OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -651 | 0 | -651 | 102 | sum -871 vs net -871: OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | -220 | 0 | -220 | 51 | sum -871 vs net -871: OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -742 | 0 | -742 | 102 | sum -1014 vs net -1014: OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | -272 | 0 | -272 | 51 | sum -1014 vs net -1014: OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | -1007 | 0 | -1007 | 620 | sum -1568 vs net -1568: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | -561 | 0 | -561 | 623 | sum -1568 vs net -1568: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | -430 | 0 | -430 | 310 | sum -565 vs net -565: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | -135 | 0 | -135 | 418 | sum -565 vs net -565: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | -1007 | 0 | -1007 | 620 | sum -1568 vs net -1568: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | -561 | 0 | -561 | 623 | sum -1568 vs net -1568: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | -430 | 0 | -430 | 310 | sum -565 vs net -565: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | -135 | 0 | -135 | 418 | sum -565 vs net -565: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | 8 | 0 | 8 | 52 | sum 8 vs net 8: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -46 | 0 | -46 | 52 | sum -46 vs net -46: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | 8 | 0 | 8 | 52 | sum 8 vs net 8: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -46 | 0 | -46 | 52 | sum -46 vs net -46: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 77 | 0 | 77 | 53 | sum 77 vs net 77: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 12 | 0 | 12 | 53 | sum 12 vs net 12: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 77 | 0 | 77 | 53 | sum 77 vs net 77: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 12 | 0 | 12 | 53 | sum 12 vs net 12: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -567 | 0 | -567 | 102 | sum -488 vs net -488: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | 79 | 0 | 79 | 51 | sum -488 vs net -488: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -658 | 0 | -658 | 102 | sum -631 vs net -631: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | 27 | 0 | 27 | 51 | sum -631 vs net -631: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -567 | 0 | -567 | 102 | sum -488 vs net -488: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | 79 | 0 | 79 | 51 | sum -488 vs net -488: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -658 | 0 | -658 | 102 | sum -631 vs net -631: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | 27 | 0 | 27 | 51 | sum -631 vs net -631: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | -1007 | 0 | -1007 | 620 | sum -1568 vs net -1568: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | -561 | 0 | -561 | 623 | sum -1568 vs net -1568: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | -430 | 0 | -430 | 310 | sum -565 vs net -565: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | -135 | 0 | -135 | 418 | sum -565 vs net -565: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | -1007 | 0 | -1007 | 620 | sum -1568 vs net -1568: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | -561 | 0 | -561 | 623 | sum -1568 vs net -1568: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | -430 | 0 | -430 | 310 | sum -565 vs net -565: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | -135 | 0 | -135 | 418 | sum -565 vs net -565: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | 8 | 0 | 8 | 52 | sum 8 vs net 8: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -46 | 0 | -46 | 52 | sum -46 vs net -46: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | 8 | 0 | 8 | 52 | sum 8 vs net 8: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -46 | 0 | -46 | 52 | sum -46 vs net -46: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 77 | 0 | 77 | 53 | sum 77 vs net 77: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 12 | 0 | 12 | 53 | sum 12 vs net 12: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 77 | 0 | 77 | 53 | sum 77 vs net 77: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 12 | 0 | 12 | 53 | sum 12 vs net 12: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -567 | 0 | -567 | 102 | sum -488 vs net -488: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | 79 | 0 | 79 | 51 | sum -488 vs net -488: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -658 | 0 | -658 | 102 | sum -631 vs net -631: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | 27 | 0 | 27 | 51 | sum -631 vs net -631: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -567 | 0 | -567 | 102 | sum -488 vs net -488: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | 79 | 0 | 79 | 51 | sum -488 vs net -488: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -658 | 0 | -658 | 102 | sum -631 vs net -631: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | 27 | 0 | 27 | 51 | sum -631 vs net -631: OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | -826 | 0 | -826 | 693 | sum 4318 vs net 4318: OK |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 5144 | 0 | 5144 | 657 | sum 4318 vs net 4318: OK |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 666 | 0 | 666 | 312 | sum 7326 vs net 7326: OK |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 6660 | 0 | 6660 | 455 | sum 7326 vs net 7326: OK |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | -826 | 0 | -826 | 693 | sum 4318 vs net 4318: OK |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 5144 | 0 | 5144 | 657 | sum 4318 vs net 4318: OK |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 666 | 0 | 666 | 312 | sum 7326 vs net 7326: OK |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 6660 | 0 | 6660 | 455 | sum 7326 vs net 7326: OK |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 764 vs net 764: OK |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 123 | 0 | 123 | 104 | sum 764 vs net 764: OK |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 547 | 0 | 547 | 103 | sum 547 vs net 547: OK |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 0 | 0 | 0 | 104 | sum 547 vs net 547: OK |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 764 vs net 764: OK |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 123 | 0 | 123 | 104 | sum 764 vs net 764: OK |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 547 | 0 | 547 | 103 | sum 547 vs net 547: OK |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 0 | 0 | 0 | 104 | sum 547 vs net 547: OK |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 727 | 0 | 727 | 670 | sum 7121 vs net 7121: OK |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 6394 | 0 | 6394 | 782 | sum 7121 vs net 7121: OK |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 2274 | 0 | 2274 | 339 | sum 10125 vs net 10125: OK |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 7851 | 0 | 7851 | 579 | sum 10125 vs net 10125: OK |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 727 | 0 | 727 | 670 | sum 7121 vs net 7121: OK |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 6394 | 0 | 6394 | 782 | sum 7121 vs net 7121: OK |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 2274 | 0 | 2274 | 339 | sum 10125 vs net 10125: OK |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 7851 | 0 | 7851 | 579 | sum 10125 vs net 10125: OK |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -109 | 0 | -109 | 125 | sum -791 vs net -791: OK |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -682 | 0 | -682 | 126 | sum -791 vs net -791: OK |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -197 | 0 | -197 | 125 | sum -989 vs net -989: OK |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -793 | 0 | -793 | 126 | sum -989 vs net -989: OK |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -109 | 0 | -109 | 125 | sum -791 vs net -791: OK |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -682 | 0 | -682 | 126 | sum -791 vs net -791: OK |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -197 | 0 | -197 | 125 | sum -989 vs net -989: OK |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -793 | 0 | -793 | 126 | sum -989 vs net -989: OK |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 1754 | 0 | 1754 | 725 | sum 10402 vs net 10402: OK |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 8647 | 0 | 8647 | 768 | sum 10402 vs net 10402: OK |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 4219 | 0 | 4219 | 370 | sum 14249 vs net 14249: OK |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 10030 | 0 | 10030 | 565 | sum 14249 vs net 14249: OK |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 1754 | 0 | 1754 | 725 | sum 10402 vs net 10402: OK |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 8647 | 0 | 8647 | 768 | sum 10402 vs net 10402: OK |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 4219 | 0 | 4219 | 370 | sum 14249 vs net 14249: OK |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 10030 | 0 | 10030 | 565 | sum 14249 vs net 14249: OK |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 3279 | 0 | 3279 | 728 | sum 12133 vs net 12133: OK |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 8854 | 0 | 8854 | 792 | sum 12133 vs net 12133: OK |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 5724 | 0 | 5724 | 373 | sum 15957 vs net 15957: OK |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 10233 | 0 | 10233 | 589 | sum 15957 vs net 15957: OK |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 3279 | 0 | 3279 | 728 | sum 12133 vs net 12133: OK |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 8854 | 0 | 8854 | 792 | sum 12133 vs net 12133: OK |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 5724 | 0 | 5724 | 373 | sum 15957 vs net 15957: OK |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 10233 | 0 | 10233 | 589 | sum 15957 vs net 15957: OK |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | -400 | 0 | -400 | 621 | sum 3324 vs net 3324: OK |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 3724 | 0 | 3724 | 631 | sum 3324 vs net 3324: OK |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 666 | 0 | 666 | 312 | sum 5919 vs net 5919: OK |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 5253 | 0 | 5253 | 428 | sum 5919 vs net 5919: OK |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | -400 | 0 | -400 | 621 | sum 3324 vs net 3324: OK |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 3724 | 0 | 3724 | 631 | sum 3324 vs net 3324: OK |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 666 | 0 | 666 | 312 | sum 5919 vs net 5919: OK |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 5253 | 0 | 5253 | 428 | sum 5919 vs net 5919: OK |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 764 vs net 764: OK |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 123 | 0 | 123 | 104 | sum 764 vs net 764: OK |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 547 | 0 | 547 | 103 | sum 547 vs net 547: OK |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 0 | 0 | 0 | 104 | sum 547 vs net 547: OK |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 764 vs net 764: OK |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 123 | 0 | 123 | 104 | sum 764 vs net 764: OK |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 547 | 0 | 547 | 103 | sum 547 vs net 547: OK |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 0 | 0 | 0 | 104 | sum 547 vs net 547: OK |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 1754 | 0 | 1754 | 725 | sum 8982 vs net 8982: OK |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 7227 | 0 | 7227 | 742 | sum 8982 vs net 8982: OK |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 4219 | 0 | 4219 | 370 | sum 12842 vs net 12842: OK |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 8623 | 0 | 8623 | 539 | sum 12842 vs net 12842: OK |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 1754 | 0 | 1754 | 725 | sum 8982 vs net 8982: OK |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 7227 | 0 | 7227 | 742 | sum 8982 vs net 8982: OK |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 4219 | 0 | 4219 | 370 | sum 12842 vs net 12842: OK |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 8623 | 0 | 8623 | 539 | sum 12842 vs net 12842: OK |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5757 | 0 | 5757 | 733 | sum 34328 vs net 34328: OK |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 28571 | 0 | 28571 | 731 | sum 34328 vs net 34328: OK |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 7271 | 0 | 7271 | 376 | sum 36927 vs net 36927: OK |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 29655 | 0 | 29655 | 527 | sum 36927 vs net 36927: OK |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5757 | 0 | 5757 | 733 | sum 34328 vs net 34328: OK |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 28571 | 0 | 28571 | 731 | sum 34328 vs net 34328: OK |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 7271 | 0 | 7271 | 376 | sum 36927 vs net 36927: OK |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 29655 | 0 | 29655 | 527 | sum 36927 vs net 36927: OK |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -654 | 0 | -654 | 51 | sum -654 vs net -654: OK |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -702 | 0 | -702 | 51 | sum -702 vs net -702: OK |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -654 | 0 | -654 | 51 | sum -654 vs net -654: OK |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -702 | 0 | -702 | 51 | sum -702 vs net -702: OK |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -510 | 0 | -510 | 101 | sum -1951 vs net -1951: OK |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -1951 vs net -1951: OK |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -595 | 0 | -595 | 101 | sum -2132 vs net -2132: OK |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2132 vs net -2132: OK |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -510 | 0 | -510 | 101 | sum -1951 vs net -1951: OK |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -1951 vs net -1951: OK |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -595 | 0 | -595 | 101 | sum -2132 vs net -2132: OK |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2132 vs net -2132: OK |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 6341 | 0 | 6341 | 734 | sum 34945 vs net 34945: OK |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 28604 | 0 | 28604 | 731 | sum 34945 vs net 34945: OK |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 7518 | 0 | 7518 | 376 | sum 37206 vs net 37206: OK |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 29688 | 0 | 29688 | 527 | sum 37206 vs net 37206: OK |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 6341 | 0 | 6341 | 734 | sum 34945 vs net 34945: OK |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 28604 | 0 | 28604 | 731 | sum 34945 vs net 34945: OK |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 7518 | 0 | 7518 | 376 | sum 37206 vs net 37206: OK |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 29688 | 0 | 29688 | 527 | sum 37206 vs net 37206: OK |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 6276 | 0 | 6276 | 734 | sum 35010 vs net 35010: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 28733 | 0 | 28733 | 731 | sum 35010 vs net 35010: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37855 vs net 37855: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 29655 | 0 | 29655 | 527 | sum 37855 vs net 37855: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 6276 | 0 | 6276 | 734 | sum 35010 vs net 35010: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 28733 | 0 | 28733 | 731 | sum 35010 vs net 35010: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37855 vs net 37855: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 29655 | 0 | 29655 | 527 | sum 37855 vs net 37855: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -510 | 0 | -510 | 101 | sum -1951 vs net -1951: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -1951 vs net -1951: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -595 | 0 | -595 | 101 | sum -2132 vs net -2132: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2132 vs net -2132: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -510 | 0 | -510 | 101 | sum -1951 vs net -1951: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -1951 vs net -1951: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -595 | 0 | -595 | 101 | sum -2132 vs net -2132: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2132 vs net -2132: OK |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 6309 | 0 | 6309 | 734 | sum 35003 vs net 35003: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 28694 | 0 | 28694 | 731 | sum 35003 vs net 35003: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37855 vs net 37855: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 29655 | 0 | 29655 | 527 | sum 37855 vs net 37855: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 6309 | 0 | 6309 | 734 | sum 35003 vs net 35003: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 28694 | 0 | 28694 | 731 | sum 35003 vs net 35003: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37855 vs net 37855: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 29655 | 0 | 29655 | 527 | sum 37855 vs net 37855: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -510 | 0 | -510 | 101 | sum -1951 vs net -1951: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -1951 vs net -1951: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -595 | 0 | -595 | 101 | sum -2132 vs net -2132: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2132 vs net -2132: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -510 | 0 | -510 | 101 | sum -1951 vs net -1951: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -1951 vs net -1951: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -595 | 0 | -595 | 101 | sum -2132 vs net -2132: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2132 vs net -2132: OK |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 6458 | 0 | 6458 | 783 | sum 37415 vs net 37415: OK |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 30957 | 0 | 30957 | 834 | sum 37415 vs net 37415: OK |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8695 | 0 | 8695 | 427 | sum 41445 vs net 41445: OK |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32750 | 0 | 32750 | 582 | sum 41445 vs net 41445: OK |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 6458 | 0 | 6458 | 783 | sum 37415 vs net 37415: OK |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 30957 | 0 | 30957 | 834 | sum 37415 vs net 37415: OK |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8695 | 0 | 8695 | 427 | sum 41445 vs net 41445: OK |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32750 | 0 | 32750 | 582 | sum 41445 vs net 41445: OK |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -1414 | 0 | -1414 | 149 | sum -4317 vs net -4317: OK |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -2904 | 0 | -2904 | 200 | sum -4317 vs net -4317: OK |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -1527 | 0 | -1527 | 149 | sum -4584 vs net -4584: OK |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -3056 | 0 | -3056 | 200 | sum -4584 vs net -4584: OK |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -1414 | 0 | -1414 | 149 | sum -4317 vs net -4317: OK |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -2904 | 0 | -2904 | 200 | sum -4317 vs net -4317: OK |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -1527 | 0 | -1527 | 149 | sum -4584 vs net -4584: OK |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -3056 | 0 | -3056 | 200 | sum -4584 vs net -4584: OK |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5626 | 0 | 5626 | 783 | sum 36283 vs net 36283: OK |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 30657 | 0 | 30657 | 783 | sum 36283 vs net 36283: OK |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 5410 | 0 | 5410 | 372 | sum 37902 vs net 37902: OK |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32492 | 0 | 32492 | 531 | sum 37902 vs net 37902: OK |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5626 | 0 | 5626 | 783 | sum 36283 vs net 36283: OK |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 30657 | 0 | 30657 | 783 | sum 36283 vs net 36283: OK |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 5410 | 0 | 5410 | 372 | sum 37902 vs net 37902: OK |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32492 | 0 | 32492 | 531 | sum 37902 vs net 37902: OK |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -1414 | 0 | -1414 | 149 | sum -3693 vs net -3693: OK |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -2279 | 0 | -2279 | 150 | sum -3693 vs net -3693: OK |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -1527 | 0 | -1527 | 149 | sum -3930 vs net -3930: OK |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -2403 | 0 | -2403 | 150 | sum -3930 vs net -3930: OK |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -1414 | 0 | -1414 | 149 | sum -3693 vs net -3693: OK |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -2279 | 0 | -2279 | 150 | sum -3693 vs net -3693: OK |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -1527 | 0 | -1527 | 149 | sum -3930 vs net -3930: OK |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -2403 | 0 | -2403 | 150 | sum -3930 vs net -3930: OK |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 9700 | 0 | 9700 | 707 | sum 78888 vs net 78888: OK |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 69188 | 0 | 69188 | 827 | sum 78888 vs net 78888: OK |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 14162 | 0 | 14162 | 372 | sum 85951 vs net 85951: OK |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 71789 | 0 | 71789 | 601 | sum 85951 vs net 85951: OK |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 9472 | 0 | 9472 | 704 | sum 78644 vs net 78644: OK |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 69172 | 0 | 69172 | 823 | sum 78644 vs net 78644: OK |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 13967 | 0 | 13967 | 369 | sum 85756 vs net 85756: OK |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 71789 | 0 | 71789 | 601 | sum 85756 vs net 85756: OK |
| CTL36:378:LARGER_INITIAL~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -1800 | 0 | -1800 | 54 | sum -1800 vs net -1800: OK |
| CTL36:378:LARGER_INITIAL~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -1890 | 0 | -1890 | 54 | sum -1890 vs net -1890: OK |
| CTL36:378:LARGER_INITIAL~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -1800 | 0 | -1800 | 54 | sum -1800 vs net -1800: OK |
| CTL36:378:LARGER_INITIAL~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -1890 | 0 | -1890 | 54 | sum -1890 vs net -1890: OK |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -2530 | 0 | -2530 | 112 | sum -5316 vs net -5316: OK |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -2786 | 0 | -2786 | 108 | sum -5316 vs net -5316: OK |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -2777 | 0 | -2777 | 112 | sum -5758 vs net -5758: OK |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -2981 | 0 | -2981 | 108 | sum -5758 vs net -5758: OK |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -2240 | 0 | -2240 | 108 | sum -5026 vs net -5026: OK |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -2786 | 0 | -2786 | 108 | sum -5026 vs net -5026: OK |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -2435 | 0 | -2435 | 108 | sum -5416 vs net -5416: OK |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -2981 | 0 | -2981 | 108 | sum -5416 vs net -5416: OK |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 3561 | 0 | 3561 | 629 | sum 35369 vs net 35369: OK |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31808 | 0 | 31808 | 685 | sum 35369 vs net 35369: OK |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 5752 | 0 | 5752 | 322 | sum 38668 vs net 38668: OK |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32916 | 0 | 32916 | 481 | sum 38668 vs net 38668: OK |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 3561 | 0 | 3561 | 629 | sum 35369 vs net 35369: OK |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31808 | 0 | 31808 | 685 | sum 35369 vs net 35369: OK |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 5752 | 0 | 5752 | 322 | sum 38668 vs net 38668: OK |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32916 | 0 | 32916 | 481 | sum 38668 vs net 38668: OK |
| CTL36:378:NO_ADD~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:378:NO_ADD~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:378:NO_ADD~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:378:NO_ADD~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| CTL36:378:NO_ADD~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:NO_ADD~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:NO_ADD~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:378:NO_ADD~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 2 | 60 | 0 | 60 | 100 | sum 350 vs net 350: OK |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 2 | 290 | 0 | 290 | 100 | sum 350 vs net 350: OK |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 2 | 218 | 0 | 218 | 100 | sum 444 vs net 444: OK |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 2 | 225 | 0 | 225 | 100 | sum 444 vs net 444: OK |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 60 | 0 | 60 | 100 | sum 350 vs net 350: OK |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 290 | 0 | 290 | 100 | sum 350 vs net 350: OK |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 218 | 0 | 218 | 100 | sum 444 vs net 444: OK |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 225 | 0 | 225 | 100 | sum 444 vs net 444: OK |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 60 | 0 | 60 | 100 | sum 350 vs net 350: OK |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 290 | 0 | 290 | 100 | sum 350 vs net 350: OK |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 218 | 0 | 218 | 100 | sum 444 vs net 444: OK |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 225 | 0 | 225 | 100 | sum 444 vs net 444: OK |
| CTL36:379:CONSTANT_QTY/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:CONSTANT_QTY/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:CONSTANT_QTY/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:CONSTANT_QTY/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:CONSTANT_QTY/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:CONSTANT_QTY/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FIXED2500/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| CTL36:379:FIXED2500/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| CTL36:379:FIXED2500/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:379:FIXED2500/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:379:FIXED2500/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| CTL36:379:FIXED2500/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| CTL36:379:FIXED2500/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:379:FIXED2500/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:379:FIXED2500/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| CTL36:379:FIXED2500/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| CTL36:379:FIXED2500/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| CTL36:379:FIXED2500/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| CTL36:379:FIXED2500/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FIXED2500/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FIXED2500/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FIXED2500/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FIXED2500/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FIXED2500/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 2 | 60 | 0 | 60 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 2 | 290 | 0 | 290 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 2 | 218 | 0 | 218 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 2 | 225 | 0 | 225 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 60 | 0 | 60 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 290 | 0 | 290 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 218 | 0 | 218 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 225 | 0 | 225 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 60 | 0 | 60 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 290 | 0 | 290 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 218 | 0 | 218 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 225 | 0 | 225 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 2 | 60 | 0 | 60 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 2 | 290 | 0 | 290 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 2 | 218 | 0 | 218 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 2 | 225 | 0 | 225 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 60 | 0 | 60 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 290 | 0 | 290 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 218 | 0 | 218 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 225 | 0 | 225 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 60 | 0 | 60 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 290 | 0 | 290 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 218 | 0 | 218 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 225 | 0 | 225 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 2 | 60 | 0 | 60 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 2 | 290 | 0 | 290 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 2 | 218 | 0 | 218 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 2 | 225 | 0 | 225 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 60 | 0 | 60 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 290 | 0 | 290 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 218 | 0 | 218 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 225 | 0 | 225 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 60 | 0 | 60 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 290 | 0 | 290 | 100 | sum 350 vs net 350: OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 218 | 0 | 218 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 225 | 0 | 225 | 100 | sum 444 vs net 444: OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 2 | 795 | 0 | 795 | 108 | sum 1470 vs net 1470: OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1470 vs net 1470: OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 2 | 639 | 0 | 639 | 108 | sum 1184 vs net 1184: OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1184 vs net 1184: OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 795 | 0 | 795 | 108 | sum 1470 vs net 1470: OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1470 vs net 1470: OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 639 | 0 | 639 | 108 | sum 1184 vs net 1184: OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1184 vs net 1184: OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 795 | 0 | 795 | 108 | sum 1470 vs net 1470: OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1470 vs net 1470: OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 639 | 0 | 639 | 108 | sum 1184 vs net 1184: OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1184 vs net 1184: OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 1 | 1116 | 0 | 1116 | 54 | sum 38837 vs net 38837: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 38837 vs net 38837: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 38837 vs net 38837: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 1 | 1051 | 0 | 1051 | 54 | sum 42159 vs net 42159: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 42159 vs net 42159: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 42159 vs net 42159: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 1 | 1116 | 0 | 1116 | 54 | sum 38837 vs net 38837: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 38837 vs net 38837: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 38837 vs net 38837: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 1 | 1051 | 0 | 1051 | 54 | sum 42159 vs net 42159: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 42159 vs net 42159: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 42159 vs net 42159: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 1 | 1116 | 0 | 1116 | 54 | sum 38837 vs net 38837: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 38837 vs net 38837: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 38837 vs net 38837: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 1 | 1051 | 0 | 1051 | 54 | sum 42159 vs net 42159: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 42159 vs net 42159: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 42159 vs net 42159: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/SENSEX/AUTHORIZED10 | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/SENSEX/AUTHORIZED10 | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 1 | 852 | 0 | 852 | 54 | sum 2813 vs net 2813: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 2813 vs net 2813: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/A | 1 | -349 | 0 | -349 | 50 | sum 2813 vs net 2813: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 1 | 765 | 0 | 765 | 54 | sum 2540 vs net 2540: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 2540 vs net 2540: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/A | 1 | -401 | 0 | -401 | 50 | sum 2540 vs net 2540: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 1 | 852 | 0 | 852 | 54 | sum 2813 vs net 2813: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 2813 vs net 2813: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/A | 1 | -349 | 0 | -349 | 50 | sum 2813 vs net 2813: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 1 | 765 | 0 | 765 | 54 | sum 2540 vs net 2540: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 2540 vs net 2540: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/A | 1 | -401 | 0 | -401 | 50 | sum 2540 vs net 2540: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 1 | 852 | 0 | 852 | 54 | sum 2813 vs net 2813: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 2813 vs net 2813: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/A | 1 | -349 | 0 | -349 | 50 | sum 2813 vs net 2813: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 1 | 765 | 0 | 765 | 54 | sum 2540 vs net 2540: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 2540 vs net 2540: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/A | 1 | -401 | 0 | -401 | 50 | sum 2540 vs net 2540: OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37720 vs net 37720: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 37720 vs net 37720: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37720 vs net 37720: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 37720 vs net 37720: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37720 vs net 37720: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 37720 vs net 37720: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/SENSEX/AUTHORIZED10 | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/SENSEX/AUTHORIZED10 | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| CTL36:380:NO_V0:B_PLUS_V0/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:B_PLUS_V0/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| CTL36:380:NO_V0:S15_MG05_PLUS_V0/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN344:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 166 | -14045 | 0 | -14045 | 8579 | sum -45733 vs net -45733: OK |
| EN344:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 199 | -31687 | 0 | -31687 | 10254 | sum -45733 vs net -45733: OK |
| EN344:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 154 | -4937 | 0 | -4937 | 7976 | sum -44477 vs net -44477: OK |
| EN344:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 141 | -39540 | 0 | -39540 | 7232 | sum -44477 vs net -44477: OK |
| EN344:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 166 | -14045 | 0 | -14045 | 8579 | sum -45733 vs net -45733: OK |
| EN344:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 199 | -31687 | 0 | -31687 | 10254 | sum -45733 vs net -45733: OK |
| EN344:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 154 | -4937 | 0 | -4937 | 7976 | sum -44477 vs net -44477: OK |
| EN344:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 141 | -39540 | 0 | -39540 | 7232 | sum -44477 vs net -44477: OK |
| EN344:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 56 | -13415 | 0 | -13415 | 2866 | sum -19059 vs net -19059: OK |
| EN344:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 56 | -5645 | 0 | -5645 | 2879 | sum -19059 vs net -19059: OK |
| EN344:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 52 | -5310 | 0 | -5310 | 2665 | sum -6665 vs net -6665: OK |
| EN344:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 48 | -1355 | 0 | -1355 | 2471 | sum -6665 vs net -6665: OK |
| EN344:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 56 | -13415 | 0 | -13415 | 2866 | sum -19059 vs net -19059: OK |
| EN344:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 56 | -5645 | 0 | -5645 | 2879 | sum -19059 vs net -19059: OK |
| EN344:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 52 | -5310 | 0 | -5310 | 2665 | sum -6665 vs net -6665: OK |
| EN344:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 48 | -1355 | 0 | -1355 | 2471 | sum -6665 vs net -6665: OK |
| EN344:0004/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | N_LATE/PUT/P | 2 | 45 | 0 | 45 | 104 | sum 45 vs net 45: OK |
| EN344:0004/SECOND/NIFTY_PARTIAL/LEGACY | adverse | N_LATE/PUT/P | 2 | -65 | 0 | -65 | 104 | sum -65 vs net -65: OK |
| EN344:0004/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 45 | 0 | 45 | 104 | sum 45 vs net 45: OK |
| EN344:0004/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | N_LATE/PUT/P | 2 | -65 | 0 | -65 | 104 | sum -65 vs net -65: OK |
| EN344:0004/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 4 | 2822 | 0 | 2822 | 214 | sum 2822 vs net 2822: OK |
| EN344:0004/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 | 2268 | 0 | 2268 | 212 | sum 2268 vs net 2268: OK |
| EN344:0004/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 4 | 2822 | 0 | 2822 | 214 | sum 2822 vs net 2822: OK |
| EN344:0004/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 | 2268 | 0 | 2268 | 212 | sum 2268 vs net 2268: OK |
| EN344:0004/SECOND/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 1 | 64 | 0 | 64 | 50 | sum 64 vs net 64: OK |
| EN344:0004/SECOND/SENSEX/LEGACY | adverse | CROSS/PUT/P | 1 | 35 | 0 | 35 | 50 | sum 35 vs net 35: OK |
| EN344:0004/SECOND/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 1 | 64 | 0 | 64 | 50 | sum 64 vs net 64: OK |
| EN344:0004/SECOND/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 1 | 35 | 0 | 35 | 50 | sum 35 vs net 35: OK |
| EN352:0003~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN352:0003~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN352:0003~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 2310 vs net 2310: OK |
| EN352:0003~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 2177 vs net 2177: OK |
| EN352:0003~B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN352:0003~B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN352:0003~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN352:0003~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN352:0003~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 1003 | 0 | 1003 | 105 | sum 654 vs net 654: OK |
| EN352:0003~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | -349 | 0 | -349 | 50 | sum 654 vs net 654: OK |
| EN352:0003~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 880 | 0 | 880 | 105 | sum 478 vs net 478: OK |
| EN352:0003~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | -401 | 0 | -401 | 50 | sum 478 vs net 478: OK |
| EN352:0003~MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN352:0003~MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN360:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 172 | -7707 | 0 | -7707 | 8896 | sum -25397 vs net -25397: OK |
| EN360:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 197 | -17690 | 0 | -17690 | 10166 | sum -25397 vs net -25397: OK |
| EN360:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 154 | -12554 | 0 | -12554 | 7965 | sum -36882 vs net -36882: OK |
| EN360:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 142 | -24328 | 0 | -24328 | 7308 | sum -36882 vs net -36882: OK |
| EN360:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 172 | -7707 | 0 | -7707 | 8896 | sum -25397 vs net -25397: OK |
| EN360:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 197 | -17690 | 0 | -17690 | 10166 | sum -25397 vs net -25397: OK |
| EN360:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 154 | -12554 | 0 | -12554 | 7965 | sum -36882 vs net -36882: OK |
| EN360:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 142 | -24328 | 0 | -24328 | 7308 | sum -36882 vs net -36882: OK |
| EN360:0003/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 62 | -5700 | 0 | -5700 | 3183 | sum -8721 vs net -8721: OK |
| EN360:0003/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 51 | -3021 | 0 | -3021 | 2627 | sum -8721 vs net -8721: OK |
| EN360:0003/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 52 | -6775 | 0 | -6775 | 2666 | sum -9815 vs net -9815: OK |
| EN360:0003/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 48 | -3040 | 0 | -3040 | 2469 | sum -9815 vs net -9815: OK |
| EN360:0003/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 62 | -5700 | 0 | -5700 | 3183 | sum -8721 vs net -8721: OK |
| EN360:0003/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 51 | -3021 | 0 | -3021 | 2627 | sum -8721 vs net -8721: OK |
| EN360:0003/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 52 | -6775 | 0 | -6775 | 2666 | sum -9815 vs net -9815: OK |
| EN360:0003/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 48 | -3040 | 0 | -3040 | 2469 | sum -9815 vs net -9815: OK |
| EN360:0003/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | N_LATE/PUT/P | 2 | 1103 | 0 | 1103 | 106 | sum 1103 vs net 1103: OK |
| EN360:0003/SECOND/NIFTY_PARTIAL/LEGACY | adverse | N_LATE/PUT/P | 2 | 973 | 0 | 973 | 106 | sum 973 vs net 973: OK |
| EN360:0003/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 1103 | 0 | 1103 | 106 | sum 1103 vs net 1103: OK |
| EN360:0003/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | N_LATE/PUT/P | 2 | 973 | 0 | 973 | 106 | sum 973 vs net 973: OK |
| EN360:0003/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 4 | 1103 | 0 | 1103 | 210 | sum 1103 vs net 1103: OK |
| EN360:0003/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 | 659 | 0 | 659 | 209 | sum 659 vs net 659: OK |
| EN360:0003/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 4 | 1103 | 0 | 1103 | 210 | sum 1103 vs net 1103: OK |
| EN360:0003/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 | 659 | 0 | 659 | 209 | sum 659 vs net 659: OK |
| EN360:0003/SECOND/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 1 | -124 | 0 | -124 | 50 | sum -124 vs net -124: OK |
| EN360:0003/SECOND/SENSEX/LEGACY | adverse | CROSS/PUT/P | 1 | -151 | 0 | -151 | 50 | sum -151 vs net -151: OK |
| EN360:0003/SECOND/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 1 | -124 | 0 | -124 | 50 | sum -124 vs net -124: OK |
| EN360:0003/SECOND/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 1 | -151 | 0 | -151 | 50 | sum -151 vs net -151: OK |
| EN361:0001/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | N_LATE/PUT/P | 2 | -25 | 0 | -25 | 99 | sum -25 vs net -25: OK |
| EN361:0001/SECOND/NIFTY_PARTIAL/LEGACY | adverse | N_LATE/PUT/P | 2 | -80 | 0 | -80 | 99 | sum -80 vs net -80: OK |
| EN361:0001/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -25 | 0 | -25 | 99 | sum -25 vs net -25: OK |
| EN361:0001/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | N_LATE/PUT/P | 2 | -80 | 0 | -80 | 99 | sum -80 vs net -80: OK |
| EN361:0001/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | -150 | 0 | -150 | 49 | sum 765 vs net 765: OK |
| EN361:0001/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 | 915 | 0 | 915 | 151 | sum 765 vs net 765: OK |
| EN361:0001/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 | 622 | 0 | 622 | 201 | sum 622 vs net 622: OK |
| EN361:0001/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | -150 | 0 | -150 | 49 | sum 765 vs net 765: OK |
| EN361:0001/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 | 915 | 0 | 915 | 151 | sum 765 vs net 765: OK |
| EN361:0001/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 | 622 | 0 | 622 | 201 | sum 622 vs net 622: OK |
| EN361:0001/SECOND/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 1 | 64 | 0 | 64 | 50 | sum 64 vs net 64: OK |
| EN361:0001/SECOND/SENSEX/LEGACY | adverse | CROSS/PUT/P | 1 | 35 | 0 | 35 | 50 | sum 35 vs net 35: OK |
| EN361:0001/SECOND/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 1 | 64 | 0 | 64 | 50 | sum 64 vs net 64: OK |
| EN361:0001/SECOND/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 1 | 35 | 0 | 35 | 50 | sum 35 vs net 35: OK |
| EN361:0005/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | N_LATE/PUT/P | 2 | -25 | 0 | -25 | 99 | sum -25 vs net -25: OK |
| EN361:0005/SECOND/NIFTY_PARTIAL/LEGACY | adverse | N_LATE/PUT/P | 2 | -80 | 0 | -80 | 99 | sum -80 vs net -80: OK |
| EN361:0005/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -25 | 0 | -25 | 99 | sum -25 vs net -25: OK |
| EN361:0005/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | N_LATE/PUT/P | 2 | -80 | 0 | -80 | 99 | sum -80 vs net -80: OK |
| EN361:0005/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 4 | 755 | 0 | 755 | 201 | sum 755 vs net 755: OK |
| EN361:0005/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 | 480 | 0 | 480 | 200 | sum 480 vs net 480: OK |
| EN361:0005/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 4 | 755 | 0 | 755 | 201 | sum 755 vs net 755: OK |
| EN361:0005/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 | 480 | 0 | 480 | 200 | sum 480 vs net 480: OK |
| EN361:0005/SECOND/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 1 | 64 | 0 | 64 | 50 | sum 64 vs net 64: OK |
| EN361:0005/SECOND/SENSEX/LEGACY | adverse | CROSS/PUT/P | 1 | 35 | 0 | 35 | 50 | sum 35 vs net 35: OK |
| EN361:0005/SECOND/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 1 | 64 | 0 | 64 | 50 | sum 64 vs net 64: OK |
| EN361:0005/SECOND/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 1 | 35 | 0 | 35 | 50 | sum 35 vs net 35: OK |
| EN364:0003/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN364:0003/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN364:0003/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN364:0003/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN364:0003/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| EN364:0003/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| EN364:0003/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| EN364:0003/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| EN364:0003/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| EN364:0003/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| EN364:0003/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| EN364:0003/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| EN364:0003/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN364:0003/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN364:0003/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN364:0003/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | 519 | 0 | 519 | 53 | sum 519 vs net 519: OK |
| EN367:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | 461 | 0 | 461 | 53 | sum 461 vs net 461: OK |
| EN367:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | 519 | 0 | 519 | 53 | sum 519 vs net 519: OK |
| EN367:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | 461 | 0 | 461 | 53 | sum 461 vs net 461: OK |
| EN367:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | 519 | 0 | 519 | 53 | sum 519 vs net 519: OK |
| EN367:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | 461 | 0 | 461 | 53 | sum 461 vs net 461: OK |
| EN367:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | 519 | 0 | 519 | 53 | sum 519 vs net 519: OK |
| EN367:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | 461 | 0 | 461 | 53 | sum 461 vs net 461: OK |
| EN367:0002/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0002/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0002/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | -909 | 0 | -909 | 51 | sum -909 vs net -909: OK |
| EN367:0003/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | -909 | 0 | -909 | 51 | sum -909 vs net -909: OK |
| EN367:0003/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | -909 | 0 | -909 | 51 | sum -909 vs net -909: OK |
| EN367:0004/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | -909 | 0 | -909 | 51 | sum -909 vs net -909: OK |
| EN367:0004/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0004/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0004/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0004/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 4 | -2636 | 0 | -2636 | 205 | sum -1007 vs net -1007: OK |
| EN367:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | 1628 | 0 | 1628 | 55 | sum -1007 vs net -1007: OK |
| EN367:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | -429 | 0 | -429 | 52 | sum 1128 vs net 1128: OK |
| EN367:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | 1557 | 0 | 1557 | 55 | sum 1128 vs net 1128: OK |
| EN367:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 4 | -2636 | 0 | -2636 | 205 | sum -1007 vs net -1007: OK |
| EN367:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | 1628 | 0 | 1628 | 55 | sum -1007 vs net -1007: OK |
| EN367:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | -429 | 0 | -429 | 52 | sum 1128 vs net 1128: OK |
| EN367:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | 1557 | 0 | 1557 | 55 | sum 1128 vs net 1128: OK |
| EN367:0005/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0005/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0005/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0005/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 5 | -1657 | 0 | -1657 | 259 | sum -28 vs net -28: OK |
| EN367:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | 1628 | 0 | 1628 | 55 | sum -28 vs net -28: OK |
| EN367:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -630 | 0 | -630 | 104 | sum 927 vs net 927: OK |
| EN367:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | 1557 | 0 | 1557 | 55 | sum 927 vs net 927: OK |
| EN367:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 5 | -1657 | 0 | -1657 | 259 | sum -28 vs net -28: OK |
| EN367:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | 1628 | 0 | 1628 | 55 | sum -28 vs net -28: OK |
| EN367:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -630 | 0 | -630 | 104 | sum 927 vs net 927: OK |
| EN367:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | 1557 | 0 | 1557 | 55 | sum 927 vs net 927: OK |
| EN367:0006/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0006/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0006/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN367:0006/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 753 | 0 | 753 | 53 | sum 2561 vs net 2561: OK |
| EN368:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 5 | 1808 | 0 | 1808 | 265 | sum 2561 vs net 2561: OK |
| EN368:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 688 | 0 | 688 | 53 | sum 2938 vs net 2938: OK |
| EN368:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 | 2250 | 0 | 2250 | 214 | sum 2938 vs net 2938: OK |
| EN368:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 753 | 0 | 753 | 53 | sum 2561 vs net 2561: OK |
| EN368:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 5 | 1808 | 0 | 1808 | 265 | sum 2561 vs net 2561: OK |
| EN368:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 688 | 0 | 688 | 53 | sum 2938 vs net 2938: OK |
| EN368:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 | 2250 | 0 | 2250 | 214 | sum 2938 vs net 2938: OK |
| EN368:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 2425 vs net 2425: OK |
| EN368:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 6 | 1309 | 0 | 1309 | 316 | sum 2425 vs net 2425: OK |
| EN368:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 2750 vs net 2750: OK |
| EN368:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 | 1699 | 0 | 1699 | 264 | sum 2750 vs net 2750: OK |
| EN368:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 2425 vs net 2425: OK |
| EN368:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 6 | 1309 | 0 | 1309 | 316 | sum 2425 vs net 2425: OK |
| EN368:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 2750 vs net 2750: OK |
| EN368:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 | 1699 | 0 | 1699 | 264 | sum 2750 vs net 2750: OK |
| EN368:0002/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0002/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0002/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 3 | 587 | 0 | 587 | 154 | sum 2413 vs net 2413: OK |
| EN368:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 6 | 1826 | 0 | 1826 | 316 | sum 2413 vs net 2413: OK |
| EN368:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 3 | 541 | 0 | 541 | 154 | sum 2783 vs net 2783: OK |
| EN368:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 | 2242 | 0 | 2242 | 264 | sum 2783 vs net 2783: OK |
| EN368:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 3 | 587 | 0 | 587 | 154 | sum 2413 vs net 2413: OK |
| EN368:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 6 | 1826 | 0 | 1826 | 316 | sum 2413 vs net 2413: OK |
| EN368:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 3 | 541 | 0 | 541 | 154 | sum 2783 vs net 2783: OK |
| EN368:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 | 2242 | 0 | 2242 | 264 | sum 2783 vs net 2783: OK |
| EN368:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| EN368:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| EN368:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| EN368:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| EN368:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 1316 vs net 1316: OK |
| EN368:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1316 vs net 1316: OK |
| EN368:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 768 | 0 | 768 | 103 | sum 1312 vs net 1312: OK |
| EN368:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1312 vs net 1312: OK |
| EN368:0004/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0004/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 3 | 48 | 0 | 48 | 153 | sum 2816 vs net 2816: OK |
| EN368:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 4 | 2768 | 0 | 2768 | 212 | sum 2816 vs net 2816: OK |
| EN368:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 3 | 9 | 0 | 9 | 153 | sum 2517 vs net 2517: OK |
| EN368:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 | 2508 | 0 | 2508 | 212 | sum 2517 vs net 2517: OK |
| EN368:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 3 | 48 | 0 | 48 | 153 | sum 2816 vs net 2816: OK |
| EN368:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 4 | 2768 | 0 | 2768 | 212 | sum 2816 vs net 2816: OK |
| EN368:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 3 | 9 | 0 | 9 | 153 | sum 2517 vs net 2517: OK |
| EN368:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 | 2508 | 0 | 2508 | 212 | sum 2517 vs net 2517: OK |
| EN368:0005/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0005/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0005/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0005/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 | -3985 | 0 | -3985 | 354 | sum -4304 vs net -4304: OK |
| EN368:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 13 | -320 | 0 | -320 | 677 | sum -4304 vs net -4304: OK |
| EN368:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -737 | 0 | -737 | 100 | sum 194 vs net 194: OK |
| EN368:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 10 | 931 | 0 | 931 | 521 | sum 194 vs net 194: OK |
| EN368:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 | -3985 | 0 | -3985 | 354 | sum -4304 vs net -4304: OK |
| EN368:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 13 | -320 | 0 | -320 | 677 | sum -4304 vs net -4304: OK |
| EN368:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -737 | 0 | -737 | 100 | sum 194 vs net 194: OK |
| EN368:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 10 | 931 | 0 | 931 | 521 | sum 194 vs net 194: OK |
| EN368:0006/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0006/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0006/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN368:0006/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | -519 | 0 | -519 | 51 | sum -1863 vs net -1863: OK |
| EN369:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 5 | -1343 | 0 | -1343 | 258 | sum -1863 vs net -1863: OK |
| EN369:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | -422 | 0 | -422 | 52 | sum -1272 vs net -1272: OK |
| EN369:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 | -850 | 0 | -850 | 206 | sum -1272 vs net -1272: OK |
| EN369:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | -519 | 0 | -519 | 51 | sum -1863 vs net -1863: OK |
| EN369:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 5 | -1343 | 0 | -1343 | 258 | sum -1863 vs net -1863: OK |
| EN369:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | -422 | 0 | -422 | 52 | sum -1272 vs net -1272: OK |
| EN369:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 | -850 | 0 | -850 | 206 | sum -1272 vs net -1272: OK |
| EN369:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0002/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0002/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0002/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0002/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0002/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0002/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0002/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 | -1537 | 0 | -1537 | 361 | sum -4403 vs net -4403: OK |
| EN369:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 9 | -2866 | 0 | -2866 | 464 | sum -4403 vs net -4403: OK |
| EN369:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 123 | 0 | 123 | 105 | sum -2052 vs net -2052: OK |
| EN369:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 | -2175 | 0 | -2175 | 202 | sum -2052 vs net -2052: OK |
| EN369:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 | -1537 | 0 | -1537 | 361 | sum -4403 vs net -4403: OK |
| EN369:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 9 | -2866 | 0 | -2866 | 464 | sum -4403 vs net -4403: OK |
| EN369:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 123 | 0 | 123 | 105 | sum -2052 vs net -2052: OK |
| EN369:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 | -2175 | 0 | -2175 | 202 | sum -2052 vs net -2052: OK |
| EN369:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 8 | -2747 | 0 | -2747 | 410 | sum -4352 vs net -4352: OK |
| EN369:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 | -1605 | 0 | -1605 | 565 | sum -4352 vs net -4352: OK |
| EN369:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 3 | -929 | 0 | -929 | 155 | sum -3547 vs net -3547: OK |
| EN369:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 7 | -2619 | 0 | -2619 | 357 | sum -3547 vs net -3547: OK |
| EN369:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 8 | -2747 | 0 | -2747 | 410 | sum -4352 vs net -4352: OK |
| EN369:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 11 | -1605 | 0 | -1605 | 565 | sum -4352 vs net -4352: OK |
| EN369:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 3 | -929 | 0 | -929 | 155 | sum -3547 vs net -3547: OK |
| EN369:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 7 | -2619 | 0 | -2619 | 357 | sum -3547 vs net -3547: OK |
| EN369:0004/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0004/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0004/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 8 | -904 | 0 | -904 | 413 | sum -3938 vs net -3938: OK |
| EN369:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 10 | -3035 | 0 | -3035 | 516 | sum -3938 vs net -3938: OK |
| EN369:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -338 | 0 | -338 | 104 | sum -1475 vs net -1475: OK |
| EN369:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 | -1137 | 0 | -1137 | 257 | sum -1475 vs net -1475: OK |
| EN369:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 8 | -904 | 0 | -904 | 413 | sum -3938 vs net -3938: OK |
| EN369:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 10 | -3035 | 0 | -3035 | 516 | sum -3938 vs net -3938: OK |
| EN369:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -338 | 0 | -338 | 104 | sum -1475 vs net -1475: OK |
| EN369:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 | -1137 | 0 | -1137 | 257 | sum -1475 vs net -1475: OK |
| EN369:0005/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0005/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0005/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0005/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 4 | -2056 | 0 | -2056 | 204 | sum 138 vs net 138: OK |
| EN369:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 13 | 2194 | 0 | 2194 | 679 | sum 138 vs net 138: OK |
| EN369:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 51 | 0 | 51 | 53 | sum 2673 vs net 2673: OK |
| EN369:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 2622 | 0 | 2622 | 420 | sum 2673 vs net 2673: OK |
| EN369:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 4 | -2056 | 0 | -2056 | 204 | sum 138 vs net 138: OK |
| EN369:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 13 | 2194 | 0 | 2194 | 679 | sum 138 vs net 138: OK |
| EN369:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 51 | 0 | 51 | 53 | sum 2673 vs net 2673: OK |
| EN369:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 2622 | 0 | 2622 | 420 | sum 2673 vs net 2673: OK |
| EN369:0006/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0006/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0006/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN369:0006/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1801 vs net 1801: OK |
| EN370:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 685 | 0 | 685 | 105 | sum 1801 vs net 1801: OK |
| EN370:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1418 vs net 1418: OK |
| EN370:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 367 | 0 | 367 | 105 | sum 1418 vs net 1418: OK |
| EN370:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1801 vs net 1801: OK |
| EN370:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 685 | 0 | 685 | 105 | sum 1801 vs net 1801: OK |
| EN370:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1418 vs net 1418: OK |
| EN370:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 367 | 0 | 367 | 105 | sum 1418 vs net 1418: OK |
| EN370:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1791 vs net 1791: OK |
| EN370:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1791 vs net 1791: OK |
| EN370:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1596 vs net 1596: OK |
| EN370:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1596 vs net 1596: OK |
| EN370:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1791 vs net 1791: OK |
| EN370:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 675 | 0 | 675 | 105 | sum 1791 vs net 1791: OK |
| EN370:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1596 vs net 1596: OK |
| EN370:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 545 | 0 | 545 | 105 | sum 1596 vs net 1596: OK |
| EN370:0002/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0002/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0002/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 1110 | 0 | 1110 | 106 | sum -73 vs net -73: OK |
| EN370:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 4 | -1183 | 0 | -1183 | 205 | sum -73 vs net -73: OK |
| EN370:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 980 | 0 | 980 | 106 | sum -612 vs net -612: OK |
| EN370:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 | -1592 | 0 | -1592 | 204 | sum -612 vs net -612: OK |
| EN370:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 1110 | 0 | 1110 | 106 | sum -73 vs net -73: OK |
| EN370:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 4 | -1183 | 0 | -1183 | 205 | sum -73 vs net -73: OK |
| EN370:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 980 | 0 | 980 | 106 | sum -612 vs net -612: OK |
| EN370:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 | -1592 | 0 | -1592 | 204 | sum -612 vs net -612: OK |
| EN370:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 1110 | 0 | 1110 | 106 | sum -1138 vs net -1138: OK |
| EN370:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 6 | -2247 | 0 | -2247 | 307 | sum -1138 vs net -1138: OK |
| EN370:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 980 | 0 | 980 | 106 | sum -1787 vs net -1787: OK |
| EN370:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 6 | -2767 | 0 | -2767 | 307 | sum -1787 vs net -1787: OK |
| EN370:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 1110 | 0 | 1110 | 106 | sum -1138 vs net -1138: OK |
| EN370:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 6 | -2247 | 0 | -2247 | 307 | sum -1138 vs net -1138: OK |
| EN370:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 980 | 0 | 980 | 106 | sum -1787 vs net -1787: OK |
| EN370:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 6 | -2767 | 0 | -2767 | 307 | sum -1787 vs net -1787: OK |
| EN370:0004/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0004/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN370:0004/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | -909 | 0 | -909 | 51 | sum -909 vs net -909: OK |
| EN371:0001/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | -909 | 0 | -909 | 51 | sum -909 vs net -909: OK |
| EN371:0001/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | -325 | 0 | -325 | 52 | sum -325 vs net -325: OK |
| EN371:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | -481 | 0 | -481 | 52 | sum -481 vs net -481: OK |
| EN371:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | -325 | 0 | -325 | 52 | sum -325 vs net -325: OK |
| EN371:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | -481 | 0 | -481 | 52 | sum -481 vs net -481: OK |
| EN371:0002/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0002/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0002/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | -909 | 0 | -909 | 51 | sum -1818 vs net -1818: OK |
| EN371:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 5 | -909 | 0 | -909 | 259 | sum -1818 vs net -1818: OK |
| EN371:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 | -1169 | 0 | -1169 | 259 | sum -1169 vs net -1169: OK |
| EN371:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | -909 | 0 | -909 | 51 | sum -1818 vs net -1818: OK |
| EN371:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 5 | -909 | 0 | -909 | 259 | sum -1818 vs net -1818: OK |
| EN371:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 | -1169 | 0 | -1169 | 259 | sum -1169 vs net -1169: OK |
| EN371:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0004/MINUTE/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0004/MINUTE/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0004/MINUTE/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0004/MINUTE/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0004/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0004/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN371:0004/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 | 261 | 0 | 261 | 363 | sum 3179 vs net 3179: OK |
| EN373:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 10 | 2919 | 0 | 2919 | 526 | sum 3179 vs net 3179: OK |
| EN373:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | -307 | 0 | -307 | 310 | sum 1973 vs net 1973: OK |
| EN373:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 | 2280 | 0 | 2280 | 264 | sum 1973 vs net 1973: OK |
| EN373:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 | 261 | 0 | 261 | 363 | sum 3179 vs net 3179: OK |
| EN373:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 10 | 2919 | 0 | 2919 | 526 | sum 3179 vs net 3179: OK |
| EN373:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | -307 | 0 | -307 | 310 | sum 1973 vs net 1973: OK |
| EN373:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 | 2280 | 0 | 2280 | 264 | sum 1973 vs net 1973: OK |
| EN373:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 10 | -1128 | 0 | -1128 | 569 | sum -3864 vs net -3864: OK |
| EN373:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 16 | -2736 | 0 | -2736 | 906 | sum -3864 vs net -3864: OK |
| EN373:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 8 | -2447 | 0 | -2447 | 455 | sum -7376 vs net -7376: OK |
| EN373:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | -4928 | 0 | -4928 | 446 | sum -7376 vs net -7376: OK |
| EN373:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 10 | -1513 | 0 | -1513 | 564 | sum -3792 vs net -3792: OK |
| EN373:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 16 | -2278 | 0 | -2278 | 894 | sum -3792 vs net -3792: OK |
| EN373:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 8 | -2447 | 0 | -2447 | 455 | sum -6684 vs net -6684: OK |
| EN373:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | -4236 | 0 | -4236 | 440 | sum -6684 vs net -6684: OK |
| EN373:0002/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0002/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0002/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 | 261 | 0 | 261 | 363 | sum 3179 vs net 3179: OK |
| EN373:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 10 | 2919 | 0 | 2919 | 526 | sum 3179 vs net 3179: OK |
| EN373:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | -307 | 0 | -307 | 310 | sum 1973 vs net 1973: OK |
| EN373:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 | 2280 | 0 | 2280 | 264 | sum 1973 vs net 1973: OK |
| EN373:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 | 261 | 0 | 261 | 363 | sum 3179 vs net 3179: OK |
| EN373:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 10 | 2919 | 0 | 2919 | 526 | sum 3179 vs net 3179: OK |
| EN373:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | -307 | 0 | -307 | 310 | sum 1973 vs net 1973: OK |
| EN373:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 | 2280 | 0 | 2280 | 264 | sum 1973 vs net 1973: OK |
| EN373:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 10 | -1128 | 0 | -1128 | 569 | sum -960 vs net -960: OK |
| EN373:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 16 | 168 | 0 | 168 | 915 | sum -960 vs net -960: OK |
| EN373:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 8 | -2447 | 0 | -2447 | 455 | sum -4550 vs net -4550: OK |
| EN373:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | -2102 | 0 | -2102 | 454 | sum -4550 vs net -4550: OK |
| EN373:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 10 | -1513 | 0 | -1513 | 564 | sum -888 vs net -888: OK |
| EN373:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 16 | 625 | 0 | 625 | 902 | sum -888 vs net -888: OK |
| EN373:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 8 | -2447 | 0 | -2447 | 455 | sum -3858 vs net -3858: OK |
| EN373:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | -1410 | 0 | -1410 | 448 | sum -3858 vs net -3858: OK |
| EN373:0004/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0004/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN373:0004/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0001/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0001/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0001/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0001/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0001/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0001/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0001/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0001/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0001/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0001/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0001/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0001/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0002/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0002/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0002/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0002/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0002/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0002/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0002/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0002/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0002/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0002/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0002/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0002/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0003/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0003/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0003/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0003/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0003/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0003/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0003/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0003/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0003/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0003/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0003/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0003/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0004/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0004/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0004/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0004/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0004/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0004/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0004/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0004/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0004/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0004/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0004/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0004/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0005/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0005/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0005/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0005/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0005/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0005/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0005/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0005/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0005/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0005/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0005/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0005/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0006/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0006/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0006/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0006/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0006/SECOND/NIFTY/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0006/SECOND/NIFTY/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0006/SECOND/NIFTY/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0006/SECOND/NIFTY/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0006/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0006/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0006/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN374:0006/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37650 vs net 37650: OK |
| EN375:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31867 | 0 | 31867 | 789 | sum 37650 vs net 37650: OK |
| EN375:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41069 vs net 41069: OK |
| EN375:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32870 | 0 | 32870 | 585 | sum 41069 vs net 41069: OK |
| EN375:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37650 vs net 37650: OK |
| EN375:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31867 | 0 | 31867 | 789 | sum 37650 vs net 37650: OK |
| EN375:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41069 vs net 41069: OK |
| EN375:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32870 | 0 | 32870 | 585 | sum 41069 vs net 41069: OK |
| EN375:0001~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN375:0001~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN375:0001~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN375:0001~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN375:0001~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 2310 vs net 2310: OK |
| EN375:0001~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 2177 vs net 2177: OK |
| EN375:0001~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 2310 vs net 2310: OK |
| EN375:0001~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 2177 vs net 2177: OK |
| EN375:0001~B/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~B/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 653 | 0 | 653 | 104 | sum 303 vs net 303: OK |
| EN375:0001~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | -349 | 0 | -349 | 50 | sum 303 vs net 303: OK |
| EN375:0001~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 533 | 0 | 533 | 104 | sum 131 vs net 131: OK |
| EN375:0001~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | -401 | 0 | -401 | 50 | sum 131 vs net 131: OK |
| EN375:0001~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 653 | 0 | 653 | 104 | sum 303 vs net 303: OK |
| EN375:0001~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | -349 | 0 | -349 | 50 | sum 303 vs net 303: OK |
| EN375:0001~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 533 | 0 | 533 | 104 | sum 131 vs net 131: OK |
| EN375:0001~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | -401 | 0 | -401 | 50 | sum 131 vs net 131: OK |
| EN375:0001~MG/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~MG/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0001~MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 2176 | 0 | 2176 | 677 | sum 11765 vs net 11765: OK |
| EN375:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 9589 | 0 | 9589 | 694 | sum 11765 vs net 11765: OK |
| EN375:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 4219 | 0 | 4219 | 370 | sum 13793 vs net 13793: OK |
| EN375:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 9573 | 0 | 9573 | 489 | sum 13793 vs net 13793: OK |
| EN375:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 2176 | 0 | 2176 | 677 | sum 11765 vs net 11765: OK |
| EN375:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 9589 | 0 | 9589 | 694 | sum 11765 vs net 11765: OK |
| EN375:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 4219 | 0 | 4219 | 370 | sum 13793 vs net 13793: OK |
| EN375:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 9573 | 0 | 9573 | 489 | sum 13793 vs net 13793: OK |
| EN375:0002~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN375:0002~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN375:0002~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN375:0002~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN375:0002~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN375:0002~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN375:0002~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN375:0002~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN375:0002~B/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~B/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 987 | 0 | 987 | 105 | sum 987 vs net 987: OK |
| EN375:0002~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 1117 | 0 | 1117 | 105 | sum 715 vs net 715: OK |
| EN375:0002~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | -401 | 0 | -401 | 50 | sum 715 vs net 715: OK |
| EN375:0002~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 987 | 0 | 987 | 105 | sum 987 vs net 987: OK |
| EN375:0002~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 1117 | 0 | 1117 | 105 | sum 715 vs net 715: OK |
| EN375:0002~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | -401 | 0 | -401 | 50 | sum 715 vs net 715: OK |
| EN375:0002~MG/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~MG/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0002~MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37650 vs net 37650: OK |
| EN375:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31867 | 0 | 31867 | 789 | sum 37650 vs net 37650: OK |
| EN375:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41069 vs net 41069: OK |
| EN375:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32870 | 0 | 32870 | 585 | sum 41069 vs net 41069: OK |
| EN375:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37650 vs net 37650: OK |
| EN375:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31867 | 0 | 31867 | 789 | sum 37650 vs net 37650: OK |
| EN375:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41069 vs net 41069: OK |
| EN375:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32870 | 0 | 32870 | 585 | sum 41069 vs net 41069: OK |
| EN375:0003~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN375:0003~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN375:0003~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN375:0003~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN375:0003~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN375:0003~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN375:0003~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN375:0003~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN375:0003~B/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~B/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -242 | 0 | -242 | 103 | sum -242 vs net -242: OK |
| EN375:0003~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -353 | 0 | -353 | 103 | sum -353 vs net -353: OK |
| EN375:0003~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -242 | 0 | -242 | 103 | sum -242 vs net -242: OK |
| EN375:0003~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -353 | 0 | -353 | 103 | sum -353 vs net -353: OK |
| EN375:0003~MG/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~MG/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0003~MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| EN375:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| EN375:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| EN375:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| EN375:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| EN375:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| EN375:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| EN375:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| EN375:0004~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN375:0004~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN375:0004~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN375:0004~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN375:0004~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 2310 vs net 2310: OK |
| EN375:0004~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 2177 vs net 2177: OK |
| EN375:0004~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 2310 vs net 2310: OK |
| EN375:0004~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 2177 vs net 2177: OK |
| EN375:0004~B/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~B/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 1003 | 0 | 1003 | 105 | sum 654 vs net 654: OK |
| EN375:0004~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | -349 | 0 | -349 | 50 | sum 654 vs net 654: OK |
| EN375:0004~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 880 | 0 | 880 | 105 | sum 478 vs net 478: OK |
| EN375:0004~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | -401 | 0 | -401 | 50 | sum 478 vs net 478: OK |
| EN375:0004~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 1003 | 0 | 1003 | 105 | sum 654 vs net 654: OK |
| EN375:0004~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | -349 | 0 | -349 | 50 | sum 654 vs net 654: OK |
| EN375:0004~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 880 | 0 | 880 | 105 | sum 478 vs net 478: OK |
| EN375:0004~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | -401 | 0 | -401 | 50 | sum 478 vs net 478: OK |
| EN375:0004~MG/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~MG/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0004~MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 2416 | 0 | 2416 | 727 | sum 9510 vs net 9510: OK |
| EN375:0005~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 7094 | 0 | 7094 | 741 | sum 9510 vs net 9510: OK |
| EN375:0005~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 4219 | 0 | 4219 | 370 | sum 12725 vs net 12725: OK |
| EN375:0005~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 8506 | 0 | 8506 | 539 | sum 12725 vs net 12725: OK |
| EN375:0005~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 2416 | 0 | 2416 | 727 | sum 9510 vs net 9510: OK |
| EN375:0005~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 7094 | 0 | 7094 | 741 | sum 9510 vs net 9510: OK |
| EN375:0005~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 4219 | 0 | 4219 | 370 | sum 12725 vs net 12725: OK |
| EN375:0005~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 8506 | 0 | 8506 | 539 | sum 12725 vs net 12725: OK |
| EN375:0005~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN375:0005~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN375:0005~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN375:0005~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN375:0005~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN375:0005~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN375:0005~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN375:0005~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN375:0005~B/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~B/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 877 | 0 | 877 | 105 | sum 877 vs net 877: OK |
| EN375:0005~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 1006 | 0 | 1006 | 105 | sum 605 vs net 605: OK |
| EN375:0005~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | -401 | 0 | -401 | 50 | sum 605 vs net 605: OK |
| EN375:0005~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 877 | 0 | 877 | 105 | sum 877 vs net 877: OK |
| EN375:0005~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 1006 | 0 | 1006 | 105 | sum 605 vs net 605: OK |
| EN375:0005~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | -401 | 0 | -401 | 50 | sum 605 vs net 605: OK |
| EN375:0005~MG/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~MG/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0005~MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| EN375:0006~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| EN375:0006~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| EN375:0006~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| EN375:0006~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| EN375:0006~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| EN375:0006~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| EN375:0006~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| EN375:0006~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN375:0006~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN375:0006~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN375:0006~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN375:0006~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN375:0006~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN375:0006~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN375:0006~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN375:0006~B/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~B/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 108 | 0 | 108 | 103 | sum 108 vs net 108: OK |
| EN375:0006~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -6 | 0 | -6 | 103 | sum -6 vs net -6: OK |
| EN375:0006~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 108 | 0 | 108 | 103 | sum 108 vs net 108: OK |
| EN375:0006~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -6 | 0 | -6 | 103 | sum -6 vs net -6: OK |
| EN375:0006~MG/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~MG/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN375:0006~MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | -1876 | 0 | -1876 | 667 | sum 30166 vs net 30166: OK |
| EN376:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 32042 | 0 | 32042 | 686 | sum 30166 vs net 30166: OK |
| EN376:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 666 | 0 | 666 | 312 | sum 33815 vs net 33815: OK |
| EN376:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 33149 | 0 | 33149 | 482 | sum 33815 vs net 33815: OK |
| EN376:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | -1876 | 0 | -1876 | 667 | sum 30166 vs net 30166: OK |
| EN376:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 32042 | 0 | 32042 | 686 | sum 30166 vs net 30166: OK |
| EN376:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 666 | 0 | 666 | 312 | sum 33815 vs net 33815: OK |
| EN376:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 33149 | 0 | 33149 | 482 | sum 33815 vs net 33815: OK |
| EN376:0001~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0001~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0001~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0001~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0001~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 764 vs net 764: OK |
| EN376:0001~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 123 | 0 | 123 | 104 | sum 764 vs net 764: OK |
| EN376:0001~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 547 | 0 | 547 | 103 | sum 547 vs net 547: OK |
| EN376:0001~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 0 | 0 | 0 | 104 | sum 547 vs net 547: OK |
| EN376:0001~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 764 vs net 764: OK |
| EN376:0001~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 123 | 0 | 123 | 104 | sum 764 vs net 764: OK |
| EN376:0001~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 547 | 0 | 547 | 103 | sum 547 vs net 547: OK |
| EN376:0001~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 0 | 0 | 0 | 104 | sum 547 vs net 547: OK |
| EN376:0001~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0001~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0001~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0001~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | -1876 | 0 | -1876 | 667 | sum 30166 vs net 30166: OK |
| EN376:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 32042 | 0 | 32042 | 686 | sum 30166 vs net 30166: OK |
| EN376:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 666 | 0 | 666 | 312 | sum 33815 vs net 33815: OK |
| EN376:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 33149 | 0 | 33149 | 482 | sum 33815 vs net 33815: OK |
| EN376:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | -1876 | 0 | -1876 | 667 | sum 30166 vs net 30166: OK |
| EN376:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 32042 | 0 | 32042 | 686 | sum 30166 vs net 30166: OK |
| EN376:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 666 | 0 | 666 | 312 | sum 33815 vs net 33815: OK |
| EN376:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 33149 | 0 | 33149 | 482 | sum 33815 vs net 33815: OK |
| EN376:0002~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0002~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0002~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0002~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0002~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 764 vs net 764: OK |
| EN376:0002~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | 123 | 0 | 123 | 104 | sum 764 vs net 764: OK |
| EN376:0002~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | 547 | 0 | 547 | 103 | sum 547 vs net 547: OK |
| EN376:0002~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | 0 | 0 | 0 | 104 | sum 547 vs net 547: OK |
| EN376:0002~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 641 | 0 | 641 | 103 | sum 764 vs net 764: OK |
| EN376:0002~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | 123 | 0 | 123 | 104 | sum 764 vs net 764: OK |
| EN376:0002~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 547 | 0 | 547 | 103 | sum 547 vs net 547: OK |
| EN376:0002~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | 0 | 0 | 0 | 104 | sum 547 vs net 547: OK |
| EN376:0002~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0002~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0002~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0002~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| EN376:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| EN376:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| EN376:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| EN376:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| EN376:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| EN376:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| EN376:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| EN376:0003~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0003~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0003~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0003~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0003~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN376:0003~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN376:0003~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN376:0003~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN376:0003~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN376:0003~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN376:0003~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN376:0003~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN376:0003~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0003~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0003~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0003~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| EN376:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| EN376:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| EN376:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| EN376:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| EN376:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| EN376:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| EN376:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| EN376:0004~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0004~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0004~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0004~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0004~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN376:0004~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN376:0004~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN376:0004~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN376:0004~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN376:0004~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN376:0004~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN376:0004~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN376:0004~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0004~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0004~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0004~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0005~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 1754 | 0 | 1754 | 725 | sum 37300 vs net 37300: OK |
| EN376:0005~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 35545 | 0 | 35545 | 796 | sum 37300 vs net 37300: OK |
| EN376:0005~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 4219 | 0 | 4219 | 370 | sum 40738 vs net 40738: OK |
| EN376:0005~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 36519 | 0 | 36519 | 592 | sum 40738 vs net 40738: OK |
| EN376:0005~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 1754 | 0 | 1754 | 725 | sum 37300 vs net 37300: OK |
| EN376:0005~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 35545 | 0 | 35545 | 796 | sum 37300 vs net 37300: OK |
| EN376:0005~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 4219 | 0 | 4219 | 370 | sum 40738 vs net 40738: OK |
| EN376:0005~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 36519 | 0 | 36519 | 592 | sum 40738 vs net 40738: OK |
| EN376:0005~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0005~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0005~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0005~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0005~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN376:0005~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN376:0005~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN376:0005~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN376:0005~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN376:0005~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN376:0005~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN376:0005~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN376:0005~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0005~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0005~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0005~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0006~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 1754 | 0 | 1754 | 725 | sum 37300 vs net 37300: OK |
| EN376:0006~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 35545 | 0 | 35545 | 796 | sum 37300 vs net 37300: OK |
| EN376:0006~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 4219 | 0 | 4219 | 370 | sum 40738 vs net 40738: OK |
| EN376:0006~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 36519 | 0 | 36519 | 592 | sum 40738 vs net 40738: OK |
| EN376:0006~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 1754 | 0 | 1754 | 725 | sum 37300 vs net 37300: OK |
| EN376:0006~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 35545 | 0 | 35545 | 796 | sum 37300 vs net 37300: OK |
| EN376:0006~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 4219 | 0 | 4219 | 370 | sum 40738 vs net 40738: OK |
| EN376:0006~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 36519 | 0 | 36519 | 592 | sum 40738 vs net 40738: OK |
| EN376:0006~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0006~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0006~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0006~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0006~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN376:0006~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN376:0006~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN376:0006~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN376:0006~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN376:0006~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN376:0006~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN376:0006~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN376:0006~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0006~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0006~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0006~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0007~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| EN376:0007~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| EN376:0007~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| EN376:0007~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| EN376:0007~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| EN376:0007~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| EN376:0007~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| EN376:0007~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| EN376:0007~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0007~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0007~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0007~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0007~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN376:0007~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN376:0007~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN376:0007~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN376:0007~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN376:0007~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN376:0007~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN376:0007~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN376:0007~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0007~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0007~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0007~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0008~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| EN376:0008~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| EN376:0008~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| EN376:0008~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| EN376:0008~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 37689 vs net 37689: OK |
| EN376:0008~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31906 | 0 | 31906 | 789 | sum 37689 vs net 37689: OK |
| EN376:0008~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| EN376:0008~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| EN376:0008~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0008~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0008~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN376:0008~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN376:0008~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN376:0008~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN376:0008~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN376:0008~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN376:0008~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN376:0008~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN376:0008~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN376:0008~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN376:0008~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0008~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0008~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN376:0008~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 6276 | 0 | 6276 | 734 | sum 34847 vs net 34847: OK |
| EN377:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 28571 | 0 | 28571 | 731 | sum 34847 vs net 34847: OK |
| EN377:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37855 vs net 37855: OK |
| EN377:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 29655 | 0 | 29655 | 527 | sum 37855 vs net 37855: OK |
| EN377:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 6276 | 0 | 6276 | 734 | sum 34847 vs net 34847: OK |
| EN377:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 28571 | 0 | 28571 | 731 | sum 34847 vs net 34847: OK |
| EN377:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37855 vs net 37855: OK |
| EN377:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 29655 | 0 | 29655 | 527 | sum 37855 vs net 37855: OK |
| EN377:0001~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN377:0001~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN377:0001~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN377:0001~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN377:0001~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -510 | 0 | -510 | 101 | sum -1951 vs net -1951: OK |
| EN377:0001~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -1951 vs net -1951: OK |
| EN377:0001~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -595 | 0 | -595 | 101 | sum -2132 vs net -2132: OK |
| EN377:0001~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2132 vs net -2132: OK |
| EN377:0001~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -510 | 0 | -510 | 101 | sum -1951 vs net -1951: OK |
| EN377:0001~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -1951 vs net -1951: OK |
| EN377:0001~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -595 | 0 | -595 | 101 | sum -2132 vs net -2132: OK |
| EN377:0001~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2132 vs net -2132: OK |
| EN377:0001~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0001~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0001~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0001~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 6341 | 0 | 6341 | 734 | sum 34945 vs net 34945: OK |
| EN377:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 28604 | 0 | 28604 | 731 | sum 34945 vs net 34945: OK |
| EN377:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37887 vs net 37887: OK |
| EN377:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 29688 | 0 | 29688 | 527 | sum 37887 vs net 37887: OK |
| EN377:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 6341 | 0 | 6341 | 734 | sum 34945 vs net 34945: OK |
| EN377:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 28604 | 0 | 28604 | 731 | sum 34945 vs net 34945: OK |
| EN377:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37887 vs net 37887: OK |
| EN377:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 29688 | 0 | 29688 | 527 | sum 37887 vs net 37887: OK |
| EN377:0002~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN377:0002~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN377:0002~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN377:0002~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN377:0002~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN377:0002~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN377:0002~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN377:0002~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN377:0002~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN377:0002~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN377:0002~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN377:0002~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN377:0002~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0002~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0002~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0002~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 6309 | 0 | 6309 | 734 | sum 34880 vs net 34880: OK |
| EN377:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 28571 | 0 | 28571 | 731 | sum 34880 vs net 34880: OK |
| EN377:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37855 vs net 37855: OK |
| EN377:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 29655 | 0 | 29655 | 527 | sum 37855 vs net 37855: OK |
| EN377:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 6309 | 0 | 6309 | 734 | sum 34880 vs net 34880: OK |
| EN377:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 28571 | 0 | 28571 | 731 | sum 34880 vs net 34880: OK |
| EN377:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37855 vs net 37855: OK |
| EN377:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 29655 | 0 | 29655 | 527 | sum 37855 vs net 37855: OK |
| EN377:0003~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN377:0003~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN377:0003~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN377:0003~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN377:0003~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -510 | 0 | -510 | 101 | sum -1951 vs net -1951: OK |
| EN377:0003~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -1951 vs net -1951: OK |
| EN377:0003~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -595 | 0 | -595 | 101 | sum -2132 vs net -2132: OK |
| EN377:0003~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2132 vs net -2132: OK |
| EN377:0003~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -510 | 0 | -510 | 101 | sum -1951 vs net -1951: OK |
| EN377:0003~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -1951 vs net -1951: OK |
| EN377:0003~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -595 | 0 | -595 | 101 | sum -2132 vs net -2132: OK |
| EN377:0003~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2132 vs net -2132: OK |
| EN377:0003~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0003~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0003~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0003~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 6289 | 0 | 6289 | 734 | sum 34893 vs net 34893: OK |
| EN377:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 28604 | 0 | 28604 | 731 | sum 34893 vs net 34893: OK |
| EN377:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37887 vs net 37887: OK |
| EN377:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 29688 | 0 | 29688 | 527 | sum 37887 vs net 37887: OK |
| EN377:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 6289 | 0 | 6289 | 734 | sum 34893 vs net 34893: OK |
| EN377:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 28604 | 0 | 28604 | 731 | sum 34893 vs net 34893: OK |
| EN377:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 37887 vs net 37887: OK |
| EN377:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 29688 | 0 | 29688 | 527 | sum 37887 vs net 37887: OK |
| EN377:0004~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN377:0004~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN377:0004~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN377:0004~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN377:0004~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN377:0004~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN377:0004~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN377:0004~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN377:0004~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN377:0004~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN377:0004~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN377:0004~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN377:0004~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0004~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0004~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN377:0004~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 3561 | 0 | 3561 | 629 | sum 35369 vs net 35369: OK |
| EN378:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31808 | 0 | 31808 | 685 | sum 35369 vs net 35369: OK |
| EN378:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 5752 | 0 | 5752 | 322 | sum 38668 vs net 38668: OK |
| EN378:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32916 | 0 | 32916 | 481 | sum 38668 vs net 38668: OK |
| EN378:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 3561 | 0 | 3561 | 629 | sum 35369 vs net 35369: OK |
| EN378:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31808 | 0 | 31808 | 685 | sum 35369 vs net 35369: OK |
| EN378:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 5752 | 0 | 5752 | 322 | sum 38668 vs net 38668: OK |
| EN378:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32916 | 0 | 32916 | 481 | sum 38668 vs net 38668: OK |
| EN378:0001~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN378:0001~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN378:0001~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN378:0001~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN378:0001~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN378:0001~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN378:0001~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN378:0001~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN378:0001~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN378:0001~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN378:0001~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN378:0001~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN378:0001~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0001~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0001~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0001~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 3561 | 0 | 3561 | 629 | sum 35369 vs net 35369: OK |
| EN378:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31808 | 0 | 31808 | 685 | sum 35369 vs net 35369: OK |
| EN378:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 5752 | 0 | 5752 | 322 | sum 38668 vs net 38668: OK |
| EN378:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32916 | 0 | 32916 | 481 | sum 38668 vs net 38668: OK |
| EN378:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 3561 | 0 | 3561 | 629 | sum 35369 vs net 35369: OK |
| EN378:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31808 | 0 | 31808 | 685 | sum 35369 vs net 35369: OK |
| EN378:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 5752 | 0 | 5752 | 322 | sum 38668 vs net 38668: OK |
| EN378:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32916 | 0 | 32916 | 481 | sum 38668 vs net 38668: OK |
| EN378:0002~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN378:0002~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN378:0002~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN378:0002~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN378:0002~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN378:0002~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN378:0002~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN378:0002~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN378:0002~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN378:0002~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN378:0002~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN378:0002~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN378:0002~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0002~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0002~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0002~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 3561 | 0 | 3561 | 629 | sum 35369 vs net 35369: OK |
| EN378:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31808 | 0 | 31808 | 685 | sum 35369 vs net 35369: OK |
| EN378:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 5752 | 0 | 5752 | 322 | sum 38668 vs net 38668: OK |
| EN378:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32916 | 0 | 32916 | 481 | sum 38668 vs net 38668: OK |
| EN378:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 3561 | 0 | 3561 | 629 | sum 35369 vs net 35369: OK |
| EN378:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31808 | 0 | 31808 | 685 | sum 35369 vs net 35369: OK |
| EN378:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 5752 | 0 | 5752 | 322 | sum 38668 vs net 38668: OK |
| EN378:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32916 | 0 | 32916 | 481 | sum 38668 vs net 38668: OK |
| EN378:0003~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN378:0003~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN378:0003~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN378:0003~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN378:0003~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN378:0003~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN378:0003~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN378:0003~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN378:0003~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN378:0003~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN378:0003~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN378:0003~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN378:0003~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0003~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0003~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0003~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 3561 | 0 | 3561 | 629 | sum 35369 vs net 35369: OK |
| EN378:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 | 31808 | 0 | 31808 | 685 | sum 35369 vs net 35369: OK |
| EN378:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 5752 | 0 | 5752 | 322 | sum 38668 vs net 38668: OK |
| EN378:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32916 | 0 | 32916 | 481 | sum 38668 vs net 38668: OK |
| EN378:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 3561 | 0 | 3561 | 629 | sum 35369 vs net 35369: OK |
| EN378:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31808 | 0 | 31808 | 685 | sum 35369 vs net 35369: OK |
| EN378:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 5752 | 0 | 5752 | 322 | sum 38668 vs net 38668: OK |
| EN378:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32916 | 0 | 32916 | 481 | sum 38668 vs net 38668: OK |
| EN378:0004~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN378:0004~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN378:0004~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN378:0004~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN378:0004~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN378:0004~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN378:0004~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN378:0004~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN378:0004~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | -812 | 0 | -812 | 100 | sum -2252 vs net -2252: OK |
| EN378:0004~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 | -1440 | 0 | -1440 | 101 | sum -2252 vs net -2252: OK |
| EN378:0004~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | -893 | 0 | -893 | 100 | sum -2431 vs net -2431: OK |
| EN378:0004~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 | -1538 | 0 | -1538 | 101 | sum -2431 vs net -2431: OK |
| EN378:0004~V0/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0004~V0/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0004~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN378:0004~V0/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1116 vs net 1116: OK |
| EN379:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1051 vs net 1051: OK |
| EN379:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1116 vs net 1116: OK |
| EN379:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1051 vs net 1051: OK |
| EN379:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1116 vs net 1116: OK |
| EN379:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1051 vs net 1051: OK |
| EN379:0001/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0001/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0001/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0001/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0001/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1116 vs net 1116: OK |
| EN379:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1051 vs net 1051: OK |
| EN379:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1116 vs net 1116: OK |
| EN379:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1051 vs net 1051: OK |
| EN379:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 1116 vs net 1116: OK |
| EN379:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1051 vs net 1051: OK |
| EN379:0002/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0002/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0002/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0002/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0002/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 2096 vs net 2096: OK |
| EN379:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 1 | 980 | 0 | 980 | 53 | sum 2096 vs net 2096: OK |
| EN379:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1966 vs net 1966: OK |
| EN379:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 1 | 915 | 0 | 915 | 53 | sum 1966 vs net 1966: OK |
| EN379:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 2096 vs net 2096: OK |
| EN379:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | 980 | 0 | 980 | 53 | sum 2096 vs net 2096: OK |
| EN379:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1966 vs net 1966: OK |
| EN379:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | 915 | 0 | 915 | 53 | sum 1966 vs net 1966: OK |
| EN379:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1116 | 0 | 1116 | 54 | sum 2096 vs net 2096: OK |
| EN379:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | 980 | 0 | 980 | 53 | sum 2096 vs net 2096: OK |
| EN379:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1051 | 0 | 1051 | 54 | sum 1966 vs net 1966: OK |
| EN379:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | 915 | 0 | 915 | 53 | sum 1966 vs net 1966: OK |
| EN379:0003/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0003/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0003/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0003/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0003/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 2862 | 0 | 2862 | 63 | sum 3842 vs net 3842: OK |
| EN379:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 1 | 980 | 0 | 980 | 53 | sum 3842 vs net 3842: OK |
| EN379:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 2699 | 0 | 2699 | 63 | sum 3614 vs net 3614: OK |
| EN379:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 1 | 915 | 0 | 915 | 53 | sum 3614 vs net 3614: OK |
| EN379:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 2862 | 0 | 2862 | 63 | sum 3842 vs net 3842: OK |
| EN379:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 | 980 | 0 | 980 | 53 | sum 3842 vs net 3842: OK |
| EN379:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 2699 | 0 | 2699 | 63 | sum 3614 vs net 3614: OK |
| EN379:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 | 915 | 0 | 915 | 53 | sum 3614 vs net 3614: OK |
| EN379:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 2862 | 0 | 2862 | 63 | sum 3842 vs net 3842: OK |
| EN379:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 | 980 | 0 | 980 | 53 | sum 3842 vs net 3842: OK |
| EN379:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 2699 | 0 | 2699 | 63 | sum 3614 vs net 3614: OK |
| EN379:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 | 915 | 0 | 915 | 53 | sum 3614 vs net 3614: OK |
| EN379:0004/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0004/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0004/MINUTE/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0004/MINUTE/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN379:0004/MINUTE/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 | 641 | 0 | 641 | 103 | sum 39036 vs net 39036: OK |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 39036 vs net 39036: OK |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/A | 2 | 675 | 0 | 675 | 105 | sum 39036 vs net 39036: OK |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 39036 vs net 39036: OK |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 | 768 | 0 | 768 | 103 | sum 42421 vs net 42421: OK |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 42421 vs net 42421: OK |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/A | 2 | 545 | 0 | 545 | 105 | sum 42421 vs net 42421: OK |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 42421 vs net 42421: OK |
| EN380:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 | 641 | 0 | 641 | 103 | sum 39036 vs net 39036: OK |
| EN380:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 39036 vs net 39036: OK |
| EN380:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/A | 2 | 675 | 0 | 675 | 105 | sum 39036 vs net 39036: OK |
| EN380:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 39036 vs net 39036: OK |
| EN380:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 | 768 | 0 | 768 | 103 | sum 42421 vs net 42421: OK |
| EN380:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 42421 vs net 42421: OK |
| EN380:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/A | 2 | 545 | 0 | 545 | 105 | sum 42421 vs net 42421: OK |
| EN380:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 42421 vs net 42421: OK |
| EN380:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 | 641 | 0 | 641 | 103 | sum 39036 vs net 39036: OK |
| EN380:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 39036 vs net 39036: OK |
| EN380:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/A | 2 | 675 | 0 | 675 | 105 | sum 39036 vs net 39036: OK |
| EN380:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 39036 vs net 39036: OK |
| EN380:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 | 768 | 0 | 768 | 103 | sum 42421 vs net 42421: OK |
| EN380:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 42421 vs net 42421: OK |
| EN380:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/A | 2 | 545 | 0 | 545 | 105 | sum 42421 vs net 42421: OK |
| EN380:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 42421 vs net 42421: OK |
| EN380:0001/MINUTE/SENSEX/AUTHORIZED10 | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN380:0001/MINUTE/SENSEX/AUTHORIZED10 | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN380:0001/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN380:0001/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN380:0001/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN380:0001/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN380:0001/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0001/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0001/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0001/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0001/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0001/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0001/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN380:0001/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN380:0001/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN380:0001/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN380:0001/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN380:0001/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN380:0001/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0001/SECOND/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0001/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0001/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0001/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0001/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 1 | 2862 | 0 | 2862 | 63 | sum 41562 vs net 41562: OK |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 41562 vs net 41562: OK |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/A | 1 | 980 | 0 | 980 | 53 | sum 41562 vs net 41562: OK |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 41562 vs net 41562: OK |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 1 | 2699 | 0 | 2699 | 63 | sum 44722 vs net 44722: OK |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 44722 vs net 44722: OK |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/A | 1 | 915 | 0 | 915 | 53 | sum 44722 vs net 44722: OK |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 44722 vs net 44722: OK |
| EN380:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 1 | 2862 | 0 | 2862 | 63 | sum 41562 vs net 41562: OK |
| EN380:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 41562 vs net 41562: OK |
| EN380:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/A | 1 | 980 | 0 | 980 | 53 | sum 41562 vs net 41562: OK |
| EN380:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 41562 vs net 41562: OK |
| EN380:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 1 | 2699 | 0 | 2699 | 63 | sum 44722 vs net 44722: OK |
| EN380:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 44722 vs net 44722: OK |
| EN380:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/A | 1 | 915 | 0 | 915 | 53 | sum 44722 vs net 44722: OK |
| EN380:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 44722 vs net 44722: OK |
| EN380:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 1 | 2862 | 0 | 2862 | 63 | sum 41562 vs net 41562: OK |
| EN380:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 41562 vs net 41562: OK |
| EN380:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/A | 1 | 980 | 0 | 980 | 53 | sum 41562 vs net 41562: OK |
| EN380:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 41562 vs net 41562: OK |
| EN380:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 1 | 2699 | 0 | 2699 | 63 | sum 44722 vs net 44722: OK |
| EN380:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 44722 vs net 44722: OK |
| EN380:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/A | 1 | 915 | 0 | 915 | 53 | sum 44722 vs net 44722: OK |
| EN380:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 44722 vs net 44722: OK |
| EN380:0002/MINUTE/SENSEX/AUTHORIZED10 | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN380:0002/MINUTE/SENSEX/AUTHORIZED10 | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN380:0002/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN380:0002/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN380:0002/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN380:0002/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN380:0002/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0002/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0002/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0002/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0002/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0002/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0002/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN380:0002/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN380:0002/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN380:0002/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN380:0002/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN380:0002/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN380:0002/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0002/SECOND/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0002/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0002/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0002/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0002/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 | 641 | 0 | 641 | 103 | sum 39036 vs net 39036: OK |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 39036 vs net 39036: OK |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/A | 2 | 675 | 0 | 675 | 105 | sum 39036 vs net 39036: OK |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 39036 vs net 39036: OK |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 | 768 | 0 | 768 | 103 | sum 42421 vs net 42421: OK |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 42421 vs net 42421: OK |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/A | 2 | 545 | 0 | 545 | 105 | sum 42421 vs net 42421: OK |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 42421 vs net 42421: OK |
| EN380:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 | 641 | 0 | 641 | 103 | sum 39036 vs net 39036: OK |
| EN380:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 39036 vs net 39036: OK |
| EN380:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/A | 2 | 675 | 0 | 675 | 105 | sum 39036 vs net 39036: OK |
| EN380:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 39036 vs net 39036: OK |
| EN380:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 | 768 | 0 | 768 | 103 | sum 42421 vs net 42421: OK |
| EN380:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 42421 vs net 42421: OK |
| EN380:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/A | 2 | 545 | 0 | 545 | 105 | sum 42421 vs net 42421: OK |
| EN380:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 42421 vs net 42421: OK |
| EN380:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 | 641 | 0 | 641 | 103 | sum 38680 vs net 38680: OK |
| EN380:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5555 | 0 | 5555 | 730 | sum 38680 vs net 38680: OK |
| EN380:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/A | 2 | 675 | 0 | 675 | 105 | sum 38680 vs net 38680: OK |
| EN380:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31808 | 0 | 31808 | 685 | sum 38680 vs net 38680: OK |
| EN380:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 | 768 | 0 | 768 | 103 | sum 42232 vs net 42232: OK |
| EN380:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8004 | 0 | 8004 | 375 | sum 42232 vs net 42232: OK |
| EN380:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/A | 2 | 545 | 0 | 545 | 105 | sum 42232 vs net 42232: OK |
| EN380:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32916 | 0 | 32916 | 481 | sum 42232 vs net 42232: OK |
| EN380:0003/MINUTE/SENSEX/AUTHORIZED10 | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN380:0003/MINUTE/SENSEX/AUTHORIZED10 | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN380:0003/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN380:0003/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN380:0003/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN380:0003/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN380:0003/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0003/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0003/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0003/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0003/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0003/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0003/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN380:0003/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN380:0003/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN380:0003/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN380:0003/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1304 | 0 | 1304 | 55 | sum 1304 vs net 1304: OK |
| EN380:0003/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1226 | 0 | 1226 | 55 | sum 1226 vs net 1226: OK |
| EN380:0003/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0003/SECOND/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0003/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0003/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0003/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0003/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 1 | 2862 | 0 | 2862 | 63 | sum 41562 vs net 41562: OK |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 41562 vs net 41562: OK |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/A | 1 | 980 | 0 | 980 | 53 | sum 41562 vs net 41562: OK |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 41562 vs net 41562: OK |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 1 | 2699 | 0 | 2699 | 63 | sum 44722 vs net 44722: OK |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 44722 vs net 44722: OK |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/A | 1 | 915 | 0 | 915 | 53 | sum 44722 vs net 44722: OK |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 44722 vs net 44722: OK |
| EN380:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 1 | 2862 | 0 | 2862 | 63 | sum 41562 vs net 41562: OK |
| EN380:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 | 5783 | 0 | 5783 | 733 | sum 41562 vs net 41562: OK |
| EN380:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/A | 1 | 980 | 0 | 980 | 53 | sum 41562 vs net 41562: OK |
| EN380:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 | 31937 | 0 | 31937 | 738 | sum 41562 vs net 41562: OK |
| EN380:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 1 | 2699 | 0 | 2699 | 63 | sum 44722 vs net 44722: OK |
| EN380:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 44722 vs net 44722: OK |
| EN380:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/A | 1 | 915 | 0 | 915 | 53 | sum 44722 vs net 44722: OK |
| EN380:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 44722 vs net 44722: OK |
| EN380:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 1 | 2862 | 0 | 2862 | 63 | sum 41205 vs net 41205: OK |
| EN380:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 | 5555 | 0 | 5555 | 730 | sum 41205 vs net 41205: OK |
| EN380:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/A | 1 | 980 | 0 | 980 | 53 | sum 41205 vs net 41205: OK |
| EN380:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 | 31808 | 0 | 31808 | 685 | sum 41205 vs net 41205: OK |
| EN380:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 1 | 2699 | 0 | 2699 | 63 | sum 44534 vs net 44534: OK |
| EN380:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8004 | 0 | 8004 | 375 | sum 44534 vs net 44534: OK |
| EN380:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/A | 1 | 915 | 0 | 915 | 53 | sum 44534 vs net 44534: OK |
| EN380:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32916 | 0 | 32916 | 481 | sum 44534 vs net 44534: OK |
| EN380:0004/MINUTE/SENSEX/AUTHORIZED10 | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN380:0004/MINUTE/SENSEX/AUTHORIZED10 | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN380:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN380:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN380:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 | -924 | 0 | -924 | 51 | sum -924 vs net -924: OK |
| EN380:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 | -968 | 0 | -968 | 50 | sum -968 vs net -968: OK |
| EN380:0004/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0004/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0004/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0004/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0004/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0004/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0004/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN380:0004/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN380:0004/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| EN380:0004/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| EN380:0004/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1304 | 0 | 1304 | 55 | sum 1304 vs net 1304: OK |
| EN380:0004/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1226 | 0 | 1226 | 55 | sum 1226 vs net 1226: OK |
| EN380:0004/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0004/SECOND/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0004/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0004/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0004/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0004/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0005/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0005/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0005/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0005/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0005/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0005/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0005/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| EN380:0005/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| EN380:0005/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| EN380:0005/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| EN380:0005/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| EN380:0005/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| EN380:0005/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| EN380:0005/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| EN380:0005/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| EN380:0005/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| EN380:0005/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| EN380:0005/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| EN380:0005/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0005/SECOND/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0005/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0005/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0005/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0005/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0006/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0006/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0006/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0006/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0006/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0006/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0006/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| EN380:0006/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| EN380:0006/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| EN380:0006/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| EN380:0006/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| EN380:0006/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| EN380:0006/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| EN380:0006/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| EN380:0006/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| EN380:0006/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| EN380:0006/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| EN380:0006/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| EN380:0006/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0006/SECOND/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0006/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0006/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0006/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0006/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0007/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0007/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0007/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0007/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0007/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0007/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0007/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| EN380:0007/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| EN380:0007/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| EN380:0007/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| EN380:0007/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| EN380:0007/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| EN380:0007/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| EN380:0007/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| EN380:0007/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3001 vs net 3001: OK |
| EN380:0007/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1998 | 0 | 1998 | 56 | sum 3001 vs net 3001: OK |
| EN380:0007/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 2793 vs net 2793: OK |
| EN380:0007/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1913 | 0 | 1913 | 56 | sum 2793 vs net 2793: OK |
| EN380:0007/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0007/SECOND/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0007/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0007/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0007/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0007/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0008/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0008/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0008/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0008/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0008/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0008/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0008/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| EN380:0008/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| EN380:0008/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| EN380:0008/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| EN380:0008/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3313 vs net 3313: OK |
| EN380:0008/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 3313 vs net 3313: OK |
| EN380:0008/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 3056 vs net 3056: OK |
| EN380:0008/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 3056 vs net 3056: OK |
| EN380:0008/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 | 1003 | 0 | 1003 | 105 | sum 3001 vs net 3001: OK |
| EN380:0008/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1998 | 0 | 1998 | 56 | sum 3001 vs net 3001: OK |
| EN380:0008/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 | 880 | 0 | 880 | 105 | sum 2793 vs net 2793: OK |
| EN380:0008/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1913 | 0 | 1913 | 56 | sum 2793 vs net 2793: OK |
| EN380:0008/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0008/SECOND/SENSEX/AUTHORIZED10 | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0008/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0008/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0008/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| EN380:0008/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 14 | 5117 | 0 | 5117 | 886 | sum 36885 vs net 36885: OK |
| REF34:B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 13 | 31768 | 0 | 31768 | 839 | sum 36885 vs net 36885: OK |
| REF34:B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| REF34:B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| REF34:B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 14 | 5117 | 0 | 5117 | 886 | sum 36885 vs net 36885: OK |
| REF34:B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 13 | 31768 | 0 | 31768 | 839 | sum 36885 vs net 36885: OK |
| REF34:B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 | 8199 | 0 | 8199 | 378 | sum 41108 vs net 41108: OK |
| REF34:B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 | 32909 | 0 | 32909 | 586 | sum 41108 vs net 41108: OK |
| REF34:B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 3 | -2587 | 0 | -2587 | 152 | sum -1570 vs net -1570: OK |
| REF34:B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 1 | 1017 | 0 | 1017 | 106 | sum -1570 vs net -1570: OK |
| REF34:B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 3 | -2720 | 0 | -2720 | 152 | sum -3479 vs net -3479: OK |
| REF34:B/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 1 | -759 | 0 | -759 | 51 | sum -3479 vs net -3479: OK |
| REF34:B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 3 | -2587 | 0 | -2587 | 152 | sum -1570 vs net -1570: OK |
| REF34:B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 1 | 1017 | 0 | 1017 | 106 | sum -1570 vs net -1570: OK |
| REF34:B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 3 | -2720 | 0 | -2720 | 152 | sum -3479 vs net -3479: OK |
| REF34:B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 1 | -759 | 0 | -759 | 51 | sum -3479 vs net -3479: OK |
| REF34:B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| REF34:B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| REF34:B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 1268 | 0 | 1268 | 106 | sum 1268 vs net 1268: OK |
| REF34:B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 1145 | 0 | 1145 | 106 | sum 1145 vs net 1145: OK |
| REF34:B/SECOND/SENSEX/LEGACY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:B/SECOND/SENSEX/LEGACY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:B/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:B/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:L/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 19 | -2226 | 0 | -2226 | 981 | sum 29467 vs net 29467: OK |
| REF34:L/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 20 | 31693 | 0 | 31693 | 1096 | sum 29467 vs net 29467: OK |
| REF34:L/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 8 | 2017 | 0 | 2017 | 418 | sum 34454 vs net 34454: OK |
| REF34:L/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 12 | 32438 | 0 | 32438 | 686 | sum 34454 vs net 34454: OK |
| REF34:L/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 4 | -3633 | 0 | -3633 | 202 | sum 2417 vs net 2417: OK |
| REF34:L/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 2 | 6050 | 0 | 6050 | 116 | sum 2417 vs net 2417: OK |
| REF34:L/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 3 | -2720 | 0 | -2720 | 152 | sum -3479 vs net -3479: OK |
| REF34:L/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 1 | -759 | 0 | -759 | 51 | sum -3479 vs net -3479: OK |
| REF34:L/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:L/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:L/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 583 | 0 | 583 | 54 | sum 583 vs net 583: OK |
| REF34:L/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 512 | 0 | 512 | 53 | sum 512 vs net 512: OK |
| REF34:L/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:L/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 | 166 | 0 | 166 | 103 | sum 166 vs net 166: OK |
| REF34:MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 | 53 | 0 | 53 | 103 | sum 53 vs net 53: OK |
| REF34:MG/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:MG/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:S15/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:S15/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:S15/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 | 2310 | 0 | 2310 | 108 | sum 2310 vs net 2310: OK |
| REF34:S15/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 | 2177 | 0 | 2177 | 108 | sum 2177 vs net 2177: OK |
| REF34:S15/SECOND/SENSEX/PRIMARY | ordinary | (no campaigns) | 0 | - | - | - | - | OK |
| REF34:S15/SECOND/SENSEX/PRIMARY | adverse | (no campaigns) | 0 | - | - | - | - | OK |

## 2. Every comparison: component deltas (case minus comparator)

| Book | Scenario | Component | Campaigns case / comparator | Case net | Comparator net | Delta |
|---|---|---|---|---|---|---|
| CTL36:367:DIRECT:2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 55 | 0 | -2100 | 2100 |
| CTL36:367:DIRECT:2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 52 | -116 | -9454 | 9338 |
| CTL36:367:DIRECT:2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 25 | 0 | 557 | -557 |
| CTL36:367:DIRECT:2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 36 | -207 | -9334 | 9126 |
| CTL36:367:DIRECT:2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 55 | 0 | -2100 | 2100 |
| CTL36:367:DIRECT:2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 52 | -116 | -9454 | 9338 |
| CTL36:367:DIRECT:2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 25 | 0 | 557 | -557 |
| CTL36:367:DIRECT:2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 36 | -207 | -9334 | 9126 |
| CTL36:367:DIRECT:2/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 8 | 0 | -819 | 819 |
| CTL36:367:DIRECT:2/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | 351 | -351 |
| CTL36:367:DIRECT:2/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 5 | 0 | -304 | 304 |
| CTL36:367:DIRECT:2/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 6 | 0 | 13 | -13 |
| CTL36:367:DIRECT:2/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 8 | 0 | -819 | 819 |
| CTL36:367:DIRECT:2/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | 351 | -351 |
| CTL36:367:DIRECT:2/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 5 | 0 | -304 | 304 |
| CTL36:367:DIRECT:2/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 6 | 0 | 13 | -13 |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 63 | -909 | -11030 | 10121 |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 70 | -940 | -11540 | 10600 |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 30 | 0 | -7221 | 7221 |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 47 | -1038 | -7603 | 6565 |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 63 | -909 | -11030 | 10121 |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 70 | -940 | -11540 | 10600 |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 30 | 0 | -7221 | 7221 |
| CTL36:367:DIRECT:4/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 47 | -1038 | -7603 | 6565 |
| CTL36:367:DIRECT:4/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 10 | 0 | -708 | 708 |
| CTL36:367:DIRECT:4/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 11 | 0 | -341 | 341 |
| CTL36:367:DIRECT:4/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -15 | 15 |
| CTL36:367:DIRECT:4/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 7 | 0 | -947 | 947 |
| CTL36:367:DIRECT:4/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 10 | 0 | -708 | 708 |
| CTL36:367:DIRECT:4/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 11 | 0 | -341 | 341 |
| CTL36:367:DIRECT:4/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -15 | 15 |
| CTL36:367:DIRECT:4/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 7 | 0 | -947 | 947 |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 3 / 70 | -888 | -10543 | 9654 |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 5 / 72 | 3298 | -11854 | 15152 |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 36 | -90 | -7162 | 7072 |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 / 45 | 3069 | -8138 | 11207 |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 3 / 70 | -888 | -10543 | 9654 |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 5 / 72 | 3298 | -11854 | 15152 |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 36 | -90 | -7162 | 7072 |
| CTL36:367:DIRECT:8/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 / 45 | 3069 | -8138 | 11207 |
| CTL36:367:DIRECT:8/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 13 | 0 | -4424 | 4424 |
| CTL36:367:DIRECT:8/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | -1985 | 1985 |
| CTL36:367:DIRECT:8/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -1655 | 1655 |
| CTL36:367:DIRECT:8/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 5 | 0 | -2566 | 2566 |
| CTL36:367:DIRECT:8/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 13 | 0 | -4424 | 4424 |
| CTL36:367:DIRECT:8/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | -1985 | 1985 |
| CTL36:367:DIRECT:8/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -1655 | 1655 |
| CTL36:367:DIRECT:8/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 5 | 0 | -2566 | 2566 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 55 | 0 | -2100 | 2100 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 52 | 0 | -9454 | 9454 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 25 | 0 | 557 | -557 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 36 | 0 | -9334 | 9334 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 55 | 0 | -2100 | 2100 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 52 | 0 | -9454 | 9454 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 25 | 0 | 557 | -557 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 36 | 0 | -9334 | 9334 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 8 | 0 | -819 | 819 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | 351 | -351 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 5 | 0 | -304 | 304 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 6 | 0 | 13 | -13 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 8 | 0 | -819 | 819 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | 351 | -351 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 5 | 0 | -304 | 304 |
| CTL36:367:UNCONDITIONAL:2/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 6 | 0 | 13 | -13 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 63 | 0 | -11030 | 11030 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 70 | 0 | -11540 | 11540 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 30 | 0 | -7221 | 7221 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 47 | 0 | -7603 | 7603 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 63 | 0 | -11030 | 11030 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 70 | 0 | -11540 | 11540 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 30 | 0 | -7221 | 7221 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 47 | 0 | -7603 | 7603 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 10 | 0 | -708 | 708 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 11 | 0 | -341 | 341 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -15 | 15 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 7 | 0 | -947 | 947 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 10 | 0 | -708 | 708 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 11 | 0 | -341 | 341 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -15 | 15 |
| CTL36:367:UNCONDITIONAL:4/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 7 | 0 | -947 | 947 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 70 | 0 | -10543 | 10543 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 72 | 0 | -11854 | 11854 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 36 | 0 | -7162 | 7162 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 45 | 0 | -8138 | 8138 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 70 | 0 | -10543 | 10543 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 72 | 0 | -11854 | 11854 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 36 | 0 | -7162 | 7162 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 45 | 0 | -8138 | 8138 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 13 | 0 | -4424 | 4424 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | -1985 | 1985 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -1655 | 1655 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 5 | 0 | -2566 | 2566 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 13 | 0 | -4424 | 4424 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | -1985 | 1985 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -1655 | 1655 |
| CTL36:367:UNCONDITIONAL:8/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 5 | 0 | -2566 | 2566 |
| CTL36:367:ZERO:2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 55 | 0 | -2100 | 2100 |
| CTL36:367:ZERO:2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 52 | 519 | -9454 | 9974 |
| CTL36:367:ZERO:2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 25 | 0 | 557 | -557 |
| CTL36:367:ZERO:2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 36 | 461 | -9334 | 9794 |
| CTL36:367:ZERO:2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 55 | 0 | -2100 | 2100 |
| CTL36:367:ZERO:2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 52 | 519 | -9454 | 9974 |
| CTL36:367:ZERO:2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 25 | 0 | 557 | -557 |
| CTL36:367:ZERO:2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 36 | 461 | -9334 | 9794 |
| CTL36:367:ZERO:2/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 8 | 0 | -819 | 819 |
| CTL36:367:ZERO:2/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | 351 | -351 |
| CTL36:367:ZERO:2/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 5 | 0 | -304 | 304 |
| CTL36:367:ZERO:2/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 6 | 0 | 13 | -13 |
| CTL36:367:ZERO:2/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 8 | 0 | -819 | 819 |
| CTL36:367:ZERO:2/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | 351 | -351 |
| CTL36:367:ZERO:2/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 5 | 0 | -304 | 304 |
| CTL36:367:ZERO:2/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 6 | 0 | 13 | -13 |
| CTL36:367:ZERO:4/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 63 | 0 | -11030 | 11030 |
| CTL36:367:ZERO:4/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 70 | 0 | -11540 | 11540 |
| CTL36:367:ZERO:4/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 30 | 0 | -7221 | 7221 |
| CTL36:367:ZERO:4/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 47 | 0 | -7603 | 7603 |
| CTL36:367:ZERO:4/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 63 | 0 | -11030 | 11030 |
| CTL36:367:ZERO:4/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 70 | 0 | -11540 | 11540 |
| CTL36:367:ZERO:4/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 30 | 0 | -7221 | 7221 |
| CTL36:367:ZERO:4/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 47 | 0 | -7603 | 7603 |
| CTL36:367:ZERO:4/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 10 | 0 | -708 | 708 |
| CTL36:367:ZERO:4/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 11 | 0 | -341 | 341 |
| CTL36:367:ZERO:4/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -15 | 15 |
| CTL36:367:ZERO:4/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 7 | 0 | -947 | 947 |
| CTL36:367:ZERO:4/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 10 | 0 | -708 | 708 |
| CTL36:367:ZERO:4/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 11 | 0 | -341 | 341 |
| CTL36:367:ZERO:4/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -15 | 15 |
| CTL36:367:ZERO:4/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 7 | 0 | -947 | 947 |
| CTL36:367:ZERO:8/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 3 / 70 | -1162 | -10543 | 9381 |
| CTL36:367:ZERO:8/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 72 | -196 | -11854 | 11658 |
| CTL36:367:ZERO:8/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 36 | -370 | -7162 | 6792 |
| CTL36:367:ZERO:8/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 45 | -229 | -8138 | 7910 |
| CTL36:367:ZERO:8/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 3 / 70 | -1162 | -10543 | 9381 |
| CTL36:367:ZERO:8/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 72 | -196 | -11854 | 11658 |
| CTL36:367:ZERO:8/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 36 | -370 | -7162 | 6792 |
| CTL36:367:ZERO:8/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 45 | -229 | -8138 | 7910 |
| CTL36:367:ZERO:8/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 13 | 0 | -4424 | 4424 |
| CTL36:367:ZERO:8/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | -1985 | 1985 |
| CTL36:367:ZERO:8/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -1655 | 1655 |
| CTL36:367:ZERO:8/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 5 | 0 | -2566 | 2566 |
| CTL36:367:ZERO:8/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 13 | 0 | -4424 | 4424 |
| CTL36:367:ZERO:8/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | -1985 | 1985 |
| CTL36:367:ZERO:8/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -1655 | 1655 |
| CTL36:367:ZERO:8/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 5 | 0 | -2566 | 2566 |
| CTL36:368:BASERATE/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 2 | 0 | 641 | -641 |
| CTL36:368:BASERATE/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| CTL36:368:BASERATE/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| CTL36:368:BASERATE/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| CTL36:368:BASERATE/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 2 | 0 | 641 | -641 |
| CTL36:368:BASERATE/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| CTL36:368:BASERATE/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| CTL36:368:BASERATE/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| CTL36:368:BASERATE/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:BASERATE/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:BASERATE/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:BASERATE/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:CASH/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 2 | 0 | 641 | -641 |
| CTL36:368:CASH/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| CTL36:368:CASH/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| CTL36:368:CASH/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| CTL36:368:CASH/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 2 | 0 | 641 | -641 |
| CTL36:368:CASH/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| CTL36:368:CASH/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| CTL36:368:CASH/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| CTL36:368:CASH/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:CASH/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:CASH/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:CASH/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:FIXED_CALL/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 3 / 2 | 31 | 641 | -611 |
| CTL36:368:FIXED_CALL/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| CTL36:368:FIXED_CALL/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 3 / 2 | 105 | 768 | -663 |
| CTL36:368:FIXED_CALL/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| CTL36:368:FIXED_CALL/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 3 / 2 | 31 | 641 | -611 |
| CTL36:368:FIXED_CALL/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| CTL36:368:FIXED_CALL/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 3 / 2 | 105 | 768 | -663 |
| CTL36:368:FIXED_CALL/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| CTL36:368:FIXED_CALL/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:FIXED_CALL/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:FIXED_CALL/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:FIXED_CALL/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | -611 | 641 | -1252 |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 / 2 | -180 | 675 | -854 |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | -663 | 768 | -1430 |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 482 | 545 | -62 |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | -611 | 641 | -1252 |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 / 2 | -180 | 675 | -854 |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | -663 | 768 | -1430 |
| CTL36:368:RANDOM_SIDE/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 482 | 545 | -62 |
| CTL36:368:RANDOM_SIDE/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:RANDOM_SIDE/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:RANDOM_SIDE/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:RANDOM_SIDE/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 1 | -2746 | 753 | -3499 |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 15 / 5 | 456 | 1808 | -1352 |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 8 / 1 | -2307 | 688 | -2995 |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 12 / 4 | 1506 | 2250 | -744 |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 1 | -2746 | 753 | -3499 |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 15 / 5 | 456 | 1808 | -1352 |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 8 / 1 | -2307 | 688 | -2995 |
| CTL36:368:UNCUSHIONED:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 12 / 4 | 1506 | 2250 | -744 |
| CTL36:368:UNCUSHIONED:0001/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0001/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0001/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 23 / 1 | -4169 | 1116 | -5285 |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 18 / 6 | -3352 | 1309 | -4661 |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 14 / 1 | -3151 | 1051 | -4203 |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 14 / 5 | -2305 | 1699 | -4003 |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 23 / 1 | -4169 | 1116 | -5285 |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 18 / 6 | -3352 | 1309 | -4661 |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 14 / 1 | -3151 | 1051 | -4203 |
| CTL36:368:UNCUSHIONED:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 14 / 5 | -2305 | 1699 | -4003 |
| CTL36:368:UNCUSHIONED:0002/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0002/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0002/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 24 / 3 | -4717 | 587 | -5304 |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 21 / 6 | -560 | 1826 | -2386 |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 15 / 3 | -3848 | 541 | -4389 |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 12 / 5 | 381 | 2242 | -1862 |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 24 / 3 | -4717 | 587 | -5304 |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 21 / 6 | -560 | 1826 | -2386 |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 15 / 3 | -3848 | 541 | -4389 |
| CTL36:368:UNCUSHIONED:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 12 / 5 | 381 | 2242 | -1862 |
| CTL36:368:UNCUSHIONED:0003/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0003/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0003/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 22 / 2 | -2607 | 641 | -3248 |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 23 / 2 | -5079 | 675 | -5754 |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 9 / 2 | -1924 | 768 | -2692 |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 15 / 2 | -6250 | 545 | -6795 |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 22 / 2 | -2607 | 641 | -3248 |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 23 / 2 | -5079 | 675 | -5754 |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 9 / 2 | -1924 | 768 | -2692 |
| CTL36:368:UNCUSHIONED:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 15 / 2 | -6250 | 545 | -6795 |
| CTL36:368:UNCUSHIONED:0004/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0004/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0004/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 18 / 3 | -4258 | 48 | -4307 |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 20 / 4 | -731 | 2768 | -3499 |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 10 / 3 | -3648 | 9 | -3657 |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 11 / 4 | -1319 | 2508 | -3827 |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 18 / 3 | -4258 | 48 | -4307 |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 20 / 4 | -731 | 2768 | -3499 |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 10 / 3 | -3648 | 9 | -3657 |
| CTL36:368:UNCUSHIONED:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 11 / 4 | -1319 | 2508 | -3827 |
| CTL36:368:UNCUSHIONED:0005/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0005/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0005/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0005/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 39 / 7 | -7265 | -3985 | -3280 |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 35 / 13 | -6147 | -320 | -5827 |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 17 / 2 | -792 | -737 | -55 |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 20 / 10 | -10055 | 931 | -10986 |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 39 / 7 | -7265 | -3985 | -3280 |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 35 / 13 | -6147 | -320 | -5827 |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 17 / 2 | -792 | -737 | -55 |
| CTL36:368:UNCUSHIONED:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 20 / 10 | -10055 | 931 | -10986 |
| CTL36:368:UNCUSHIONED:0006/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0006/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0006/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:368:UNCUSHIONED:0006/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 1 | 0 | -519 | 519 |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 5 | 0 | -1343 | 1343 |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 1 | 0 | -422 | 422 |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 4 | 0 | -850 | 850 |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 1 | 0 | -519 | 519 |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 5 | 0 | -1343 | 1343 |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 1 | 0 | -422 | 422 |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 4 | 0 | -850 | 850 |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0001/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 78 / 0 | -14146 | 0 | -14146 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 107 / 0 | -12562 | 0 | -12562 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 41 / 0 | -3158 | 0 | -3158 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 39 / 0 | -2045 | 0 | -2045 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 78 / 0 | -14146 | 0 | -14146 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 107 / 0 | -12562 | 0 | -12562 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 41 / 0 | -3158 | 0 | -3158 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 39 / 0 | -2045 | 0 | -2045 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 12 / 0 | -2647 | 0 | -2647 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 10 / 0 | -1239 | 0 | -1239 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 6 / 0 | -1764 | 0 | -1764 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 9 / 0 | -835 | 0 | -835 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 12 / 0 | -2647 | 0 | -2647 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 10 / 0 | -1239 | 0 | -1239 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 6 / 0 | -1764 | 0 | -1764 |
| CTL36:369:UNCONDITIONAL:0002/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 9 / 0 | -835 | 0 | -835 |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 7 | 0 | -1537 | 1537 |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 9 | 0 | -2866 | 2866 |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 123 | -123 |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 4 | 0 | -2175 | 2175 |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 7 | 0 | -1537 | 1537 |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 9 | 0 | -2866 | 2866 |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 123 | -123 |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 4 | 0 | -2175 | 2175 |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0003/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 90 / 8 | -16780 | -2747 | -14033 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 104 / 11 | -12561 | -1605 | -10956 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 45 / 3 | 160 | -929 | 1089 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 35 / 7 | -2640 | -2619 | -21 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 90 / 8 | -16780 | -2747 | -14033 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 104 / 11 | -12561 | -1605 | -10956 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 45 / 3 | 160 | -929 | 1089 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 35 / 7 | -2640 | -2619 | -21 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 18 / 0 | -5810 | 0 | -5810 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 14 / 0 | 2729 | 0 | 2729 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 10 / 0 | -3686 | 0 | -3686 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 10 / 0 | -17 | 0 | -17 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 18 / 0 | -5810 | 0 | -5810 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 14 / 0 | 2729 | 0 | 2729 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 10 / 0 | -3686 | 0 | -3686 |
| CTL36:369:UNCONDITIONAL:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 10 / 0 | -17 | 0 | -17 |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 8 | 0 | -904 | 904 |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 10 | 0 | -3035 | 3035 |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | -338 | 338 |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 5 | 0 | -1137 | 1137 |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 8 | 0 | -904 | 904 |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 10 | 0 | -3035 | 3035 |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | -338 | 338 |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 5 | 0 | -1137 | 1137 |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0005/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 107 / 4 | -22153 | -2056 | -20097 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 125 / 13 | -22779 | 2194 | -24973 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 54 / 1 | -4633 | 51 | -4684 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 44 / 8 | -8198 | 2622 | -10820 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 107 / 4 | -22153 | -2056 | -20097 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 125 / 13 | -22779 | 2194 | -24973 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 54 / 1 | -4633 | 51 | -4684 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 44 / 8 | -8198 | 2622 | -10820 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 18 / 0 | -7417 | 0 | -7417 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 16 / 0 | 5073 | 0 | 5073 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 9 / 0 | -4901 | 0 | -4901 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 11 / 0 | 4310 | 0 | 4310 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 18 / 0 | -7417 | 0 | -7417 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 16 / 0 | 5073 | 0 | 5073 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 9 / 0 | -4901 | 0 | -4901 |
| CTL36:369:UNCONDITIONAL:0006/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 11 / 0 | 4310 | 0 | 4310 |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | -519 | -519 | 0 |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 5 / 5 | -1343 | -1343 | 0 |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | -422 | -422 | 0 |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 / 4 | -850 | -850 | 0 |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | -519 | -519 | 0 |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 5 / 5 | -1343 | -1343 | 0 |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | -422 | -422 | 0 |
| CTL36:369:V0EXIT:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 / 4 | -850 | -850 | 0 |
| CTL36:369:V0EXIT:0001/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0001/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0001/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0002/MINUTE/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0002/MINUTE/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0002/MINUTE/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0002/MINUTE/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0002/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0002/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0002/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 / 7 | -1265 | -1537 | 272 |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 9 / 9 | -3534 | -2866 | -668 |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 1394 | 123 | 1272 |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 / 4 | -2175 | -2175 | 0 |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 / 7 | -1265 | -1537 | 272 |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 9 / 9 | -3534 | -2866 | -668 |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 1394 | 123 | 1272 |
| CTL36:369:V0EXIT:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 / 4 | -2175 | -2175 | 0 |
| CTL36:369:V0EXIT:0003/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0003/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0003/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 8 / 8 | -2332 | -2747 | 415 |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 / 11 | -1054 | -1605 | 551 |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 3 / 3 | -792 | -929 | 136 |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 7 / 7 | -1347 | -2619 | 1272 |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 8 / 8 | -2332 | -2747 | 415 |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 11 / 11 | -1054 | -1605 | 551 |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 3 / 3 | -792 | -929 | 136 |
| CTL36:369:V0EXIT:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 7 / 7 | -1347 | -2619 | 1272 |
| CTL36:369:V0EXIT:0004/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0004/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0004/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 8 / 8 | -1883 | -904 | -980 |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 10 / 10 | -3138 | -3035 | -104 |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 1394 | -338 | 1732 |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 / 5 | -1857 | -1137 | -720 |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 8 / 8 | -1883 | -904 | -980 |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 10 / 10 | -3138 | -3035 | -104 |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 1394 | -338 | 1732 |
| CTL36:369:V0EXIT:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 / 5 | -1857 | -1137 | -720 |
| CTL36:369:V0EXIT:0005/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0005/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0005/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0005/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 4 / 4 | -1758 | -2056 | 298 |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 13 / 13 | 274 | 2194 | -1920 |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 343 | 51 | 292 |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | -93 | 2622 | -2715 |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 4 / 4 | -1758 | -2056 | 298 |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 13 / 13 | 274 | 2194 | -1920 |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 343 | 51 | 292 |
| CTL36:369:V0EXIT:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | -93 | 2622 | -2715 |
| CTL36:369:V0EXIT:0006/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0006/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0006/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:369:V0EXIT:0006/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 / 2 | 279 | 675 | -396 |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 / 2 | 97 | 545 | -448 |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 / 2 | 279 | 675 | -396 |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| CTL36:370:COMMON:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 / 2 | 97 | 545 | -448 |
| CTL36:370:COMMON:10_2/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:10_2/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:10_2/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:10_2/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 / 2 | 279 | 675 | -396 |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 / 2 | 97 | 545 | -448 |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 / 2 | 279 | 675 | -396 |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| CTL36:370:COMMON:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 / 2 | 97 | 545 | -448 |
| CTL36:370:COMMON:10_3/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:10_3/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:10_3/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:10_3/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 1459 | 641 | 817 |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 675 | 675 | 0 |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 1355 | 768 | 587 |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 545 | 545 | 0 |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 1459 | 641 | 817 |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 675 | 675 | 0 |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 1355 | 768 | 587 |
| CTL36:370:COMMON:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 545 | 545 | 0 |
| CTL36:370:COMMON:5_2/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:5_2/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:5_2/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:5_2/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 1459 | 641 | 817 |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 675 | 675 | 0 |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 1355 | 768 | 587 |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 545 | 545 | 0 |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 1459 | 641 | 817 |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 675 | 675 | 0 |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 1355 | 768 | 587 |
| CTL36:370:COMMON:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 545 | 545 | 0 |
| CTL36:370:COMMON:5_3/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:5_3/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:5_3/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:COMMON:5_3/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 1110 | 641 | 468 |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 / 2 | -1083 | 675 | -1758 |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 980 | 768 | 212 |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 / 2 | -1252 | 545 | -1797 |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 1110 | 641 | 468 |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 / 2 | -1083 | 675 | -1758 |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 980 | 768 | 212 |
| CTL36:370:OWN:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 / 2 | -1252 | 545 | -1797 |
| CTL36:370:OWN:10_2/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:OWN:10_2/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:OWN:10_2/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:OWN:10_2/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 1110 | 641 | 468 |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 / 2 | -1083 | 675 | -1758 |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 980 | 768 | 212 |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 / 2 | -1252 | 545 | -1797 |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 1110 | 641 | 468 |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 / 2 | -1083 | 675 | -1758 |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 980 | 768 | 212 |
| CTL36:370:OWN:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 / 2 | -1252 | 545 | -1797 |
| CTL36:370:OWN:10_3/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:OWN:10_3/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:OWN:10_3/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:OWN:10_3/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 811 | 641 | 170 |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 2036 | 675 | 1361 |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 1873 | 545 | 1329 |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 811 | 641 | 170 |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 2036 | 675 | 1361 |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| CTL36:370:OWN:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 1873 | 545 | 1329 |
| CTL36:370:OWN:5_2/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:OWN:5_2/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:OWN:5_2/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:OWN:5_2/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 811 | 641 | 170 |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 2036 | 675 | 1361 |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 1873 | 545 | 1329 |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 811 | 641 | 170 |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 2036 | 675 | 1361 |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| CTL36:370:OWN:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 1873 | 545 | 1329 |
| CTL36:370:OWN:5_3/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:OWN:5_3/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:OWN:5_3/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:OWN:5_3/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 3321 | 675 | 2647 |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 768 | 768 | 0 |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 3159 | 545 | 2614 |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 3321 | 675 | 2647 |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 768 | 768 | 0 |
| CTL36:370:SHUFFLED:10_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 3159 | 545 | 2614 |
| CTL36:370:SHUFFLED:10_2/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:10_2/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:10_2/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:10_2/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 797 | 641 | 156 |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 4 / 2 | 2288 | 675 | 1614 |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 703 | 768 | -65 |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 / 2 | 2789 | 545 | 2244 |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 797 | 641 | 156 |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 4 / 2 | 2288 | 675 | 1614 |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 703 | 768 | -65 |
| CTL36:370:SHUFFLED:10_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 / 2 | 2789 | 545 | 2244 |
| CTL36:370:SHUFFLED:10_3/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:10_3/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:10_3/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:10_3/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 / 2 | -53 | 675 | -728 |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 768 | 768 | 0 |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 545 | 545 | 0 |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 / 2 | -53 | 675 | -728 |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 768 | 768 | 0 |
| CTL36:370:SHUFFLED:5_2/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 545 | 545 | 0 |
| CTL36:370:SHUFFLED:5_2/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:5_2/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:5_2/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:5_2/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 / 2 | -53 | 675 | -728 |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 768 | 768 | 0 |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 545 | 545 | 0 |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 / 2 | -53 | 675 | -728 |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 768 | 768 | 0 |
| CTL36:370:SHUFFLED:5_3/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 545 | 545 | 0 |
| CTL36:370:SHUFFLED:5_3/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:5_3/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:5_3/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:370:SHUFFLED:5_3/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 18 / 2 | -8854 | 641 | -9495 |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 19 / 2 | -926 | 675 | -1601 |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 7 / 2 | -3937 | 768 | -4705 |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 16 / 2 | -377 | 545 | -922 |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 18 / 2 | -8854 | 641 | -9495 |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 19 / 2 | -926 | 675 | -1601 |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 7 / 2 | -3937 | 768 | -4705 |
| CTL36:371:CONT_EXPERT:20/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 16 / 2 | -377 | 545 | -922 |
| CTL36:371:CONT_EXPERT:20/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:CONT_EXPERT:20/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:CONT_EXPERT:20/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:CONT_EXPERT:20/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 18 / 2 | -8854 | 641 | -9495 |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 19 / 2 | -926 | 675 | -1601 |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 7 / 2 | -3937 | 768 | -4705 |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 16 / 2 | -377 | 545 | -922 |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 18 / 2 | -8854 | 641 | -9495 |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 19 / 2 | -926 | 675 | -1601 |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 7 / 2 | -3937 | 768 | -4705 |
| CTL36:371:CONT_EXPERT:40/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 16 / 2 | -377 | 545 | -922 |
| CTL36:371:CONT_EXPERT:40/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:CONT_EXPERT:40/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:CONT_EXPERT:40/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:CONT_EXPERT:40/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 2 | -1070 | 641 | -1711 |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 25 / 2 | -1728 | 675 | -2403 |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 9 / 2 | 339 | 768 | -429 |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 19 / 2 | -4747 | 545 | -5291 |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 2 | -1070 | 641 | -1711 |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 25 / 2 | -1728 | 675 | -2403 |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 9 / 2 | 339 | 768 | -429 |
| CTL36:371:REV_EXPERT:20/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 19 / 2 | -4747 | 545 | -5291 |
| CTL36:371:REV_EXPERT:20/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:REV_EXPERT:20/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:REV_EXPERT:20/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:REV_EXPERT:20/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 2 | -1070 | 641 | -1711 |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 25 / 2 | -1728 | 675 | -2403 |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 9 / 2 | 339 | 768 | -429 |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 19 / 2 | -4747 | 545 | -5291 |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 2 | -1070 | 641 | -1711 |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 25 / 2 | -1728 | 675 | -2403 |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 9 / 2 | 339 | 768 | -429 |
| CTL36:371:REV_EXPERT:40/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 19 / 2 | -4747 | 545 | -5291 |
| CTL36:371:REV_EXPERT:40/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:REV_EXPERT:40/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:REV_EXPERT:40/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:REV_EXPERT:40/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 1 | -240 | -909 | 669 |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 0 | 2905 | 0 | 2905 |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 0 | -337 | 0 | -337 |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 0 | 2743 | 0 | 2743 |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 1 | -240 | -909 | 669 |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 0 | 2905 | 0 | 2905 |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 0 | -337 | 0 | -337 |
| CTL36:371:SHUFFLED:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 0 | 2743 | 0 | 2743 |
| CTL36:371:SHUFFLED:0001/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0001/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0001/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 1 | 0 | -325 | 325 |
| CTL36:371:SHUFFLED:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 1 | 0 | -481 | 481 |
| CTL36:371:SHUFFLED:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 1 | 0 | -325 | 325 |
| CTL36:371:SHUFFLED:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 1 | 0 | -481 | 481 |
| CTL36:371:SHUFFLED:0002/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0002/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0002/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 1 | 460 | -909 | 1369 |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 / 5 | -313 | -909 | 596 |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 0 | -519 | 0 | -519 |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 3 / 5 | -468 | -1169 | 700 |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 1 | 460 | -909 | 1369 |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 / 5 | -313 | -909 | 596 |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 0 | -519 | 0 | -519 |
| CTL36:371:SHUFFLED:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 3 / 5 | -468 | -1169 | 700 |
| CTL36:371:SHUFFLED:0003/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0003/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0003/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0004/MINUTE/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0004/MINUTE/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0004/MINUTE/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0004/MINUTE/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0004/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0004/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:371:SHUFFLED:0004/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 5 | -797 | 1058 | -1855 |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 3 / 8 | -441 | 2833 | -3274 |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 4 | -885 | 578 | -1463 |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 3 | -768 | 3049 | -3817 |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 5 | -797 | 1058 | -1855 |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 3 / 8 | -441 | 2833 | -3274 |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 4 | -885 | 578 | -1463 |
| CTL36:373:NEAR_ONLY:2500/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 3 | -768 | 3049 | -3817 |
| CTL36:373:NEAR_ONLY:2500/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:373:NEAR_ONLY:2500/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:373:NEAR_ONLY:2500/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:373:NEAR_ONLY:2500/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 8 | -712 | -127 | -585 |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 4 / 14 | -724 | 794 | -1518 |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 7 | 0 | -2091 | 2091 |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 7 | -1415 | -1635 | 220 |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 8 | -712 | -513 | -200 |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 4 / 14 | -724 | 1251 | -1976 |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 7 | 0 | -2091 | 2091 |
| CTL36:373:NEAR_ONLY:5000/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 7 | -1415 | -944 | -471 |
| CTL36:373:NEAR_ONLY:5000/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:373:NEAR_ONLY:5000/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:373:NEAR_ONLY:5000/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:373:NEAR_ONLY:5000/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 / 7 | -336 | 261 | -597 |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 10 / 10 | 324 | 2919 | -2594 |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | -506 | -307 | -199 |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 / 5 | 289 | 2280 | -1992 |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 / 7 | -336 | 261 | -597 |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 10 / 10 | 324 | 2919 | -2594 |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | -506 | -307 | -199 |
| CTL36:373:ONE_LOT:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 / 5 | 289 | 2280 | -1992 |
| CTL36:373:ONE_LOT:0001/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0001/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0001/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 10 / 10 | -1500 | -1128 | -372 |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 16 / 16 | -2017 | -2736 | 720 |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 8 / 8 | -983 | -2447 | 1464 |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | -1882 | -4928 | 3046 |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 10 / 10 | -1500 | -1513 | 13 |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 16 / 16 | -2017 | -2278 | 262 |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 8 / 8 | -983 | -2447 | 1464 |
| CTL36:373:ONE_LOT:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | -1882 | -4236 | 2354 |
| CTL36:373:ONE_LOT:0002/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0002/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0002/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 / 7 | -336 | 261 | -597 |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 10 / 10 | 324 | 2919 | -2594 |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | -506 | -307 | -199 |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 / 5 | 289 | 2280 | -1992 |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 / 7 | -336 | 261 | -597 |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 10 / 10 | 324 | 2919 | -2594 |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | -506 | -307 | -199 |
| CTL36:373:ONE_LOT:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 / 5 | 289 | 2280 | -1992 |
| CTL36:373:ONE_LOT:0003/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0003/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0003/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 10 / 10 | -1500 | -1128 | -372 |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 16 / 16 | -654 | 168 | -821 |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 8 / 8 | -983 | -2447 | 1464 |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | -499 | -2102 | 1603 |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 10 / 10 | -1500 | -1513 | 13 |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 16 / 16 | -654 | 625 | -1279 |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 8 / 8 | -983 | -2447 | 1464 |
| CTL36:373:ONE_LOT:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | -499 | -1410 | 911 |
| CTL36:373:ONE_LOT:0004/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0004/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:373:ONE_LOT:0004/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:15/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:15/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:15/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:15/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:15/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:30/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:30/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:30/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:30/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:30/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:5/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:5/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:5/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:5/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:FIXED_2PCT:5/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0001/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0001/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0001/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0001/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0001/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0002/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0002/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0002/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0002/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0002/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0003/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0003/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0003/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0003/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0003/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0004/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0004/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0004/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0004/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0004/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0005/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0005/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0005/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0005/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0005/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0006/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0006/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0006/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0006/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:ONE_LOT:0006/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:15/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:15/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:15/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:15/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:15/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:30/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:30/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:30/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:30/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:30/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:5/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:5/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:5/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:5/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:374:UNCAPPED:5/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 1959 | 2066 | -107 |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 11759 | 30164 | -18405 |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 4423 | 4530 | -107 |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 13109 | 31187 | -18077 |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 1959 | 2066 | -107 |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 11759 | 30164 | -18405 |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 4423 | 4530 | -107 |
| CTL36:375:FIXED_HOLD~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 13109 | 31187 | -18077 |
| CTL36:375:FIXED_HOLD~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:375:FIXED_HOLD~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:375:FIXED_HOLD~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:375:FIXED_HOLD~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 2952 | 2310 | 642 |
| CTL36:375:FIXED_HOLD~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 2809 | 2177 | 633 |
| CTL36:375:FIXED_HOLD~B/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| CTL36:375:FIXED_HOLD~B/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:FIXED_HOLD~B/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 1003 | 1003 | 0 |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 1 | -349 | -349 | 0 |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 880 | 880 | 0 |
| CTL36:375:FIXED_HOLD~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 1 | -401 | -401 | 0 |
| CTL36:375:FIXED_HOLD~MG/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| CTL36:375:FIXED_HOLD~MG/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:FIXED_HOLD~MG/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 6260 | 5783 | 477 |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 28565 | 31867 | -3302 |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 29649 | 32870 | -3221 |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 6260 | 5783 | 477 |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 28565 | 31867 | -3302 |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 29649 | 32870 | -3221 |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~B/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -651 | -242 | -409 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 0 | -220 | 0 | -220 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -742 | -353 | -389 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 0 | -272 | 0 | -272 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -651 | -242 | -409 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 0 | -220 | 0 | -220 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -742 | -353 | -389 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 0 | -272 | 0 | -272 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.25~MG/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 6260 | 5783 | 477 |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 28565 | 31906 | -3341 |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 29649 | 32909 | -3260 |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 6260 | 5783 | 477 |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 28565 | 31906 | -3341 |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 29649 | 32909 | -3260 |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~B/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -651 | 108 | -759 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 0 | -220 | 0 | -220 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -742 | -6 | -736 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 0 | -272 | 0 | -272 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -651 | 108 | -759 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 0 | -220 | 0 | -220 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -742 | -6 | -736 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 0 | -272 | 0 | -272 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:BOTH:0.5~MG/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | -1007 | 2176 | -3183 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | -561 | 9589 | -10150 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | -430 | 4219 | -4649 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | -135 | 9573 | -9709 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | -1007 | 2176 | -3183 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | -561 | 9589 | -10150 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | -430 | 4219 | -4649 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | -135 | 9573 | -9709 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | 8 | -924 | 931 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -46 | -968 | 922 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | 8 | -924 | 931 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -46 | -968 | 922 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 77 | 1268 | -1191 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 12 | 1145 | -1133 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 77 | 1268 | -1191 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 12 | 1145 | -1133 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -567 | 987 | -1554 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 0 | 79 | 0 | 79 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -658 | 1117 | -1774 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 1 | 27 | -401 | 428 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -567 | 987 | -1554 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 0 | 79 | 0 | 79 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -658 | 1117 | -1774 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 1 | 27 | -401 | 428 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | -1007 | 2416 | -3423 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | -561 | 7094 | -7655 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | -430 | 4219 | -4649 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | -135 | 8506 | -8641 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | -1007 | 2416 | -3423 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | -561 | 7094 | -7655 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | -430 | 4219 | -4649 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | -135 | 8506 | -8641 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | 8 | -924 | 931 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -46 | -968 | 922 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | 8 | -924 | 931 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -46 | -968 | 922 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 77 | 1268 | -1191 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 12 | 1145 | -1133 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 77 | 1268 | -1191 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 12 | 1145 | -1133 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -567 | 877 | -1443 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 0 | 79 | 0 | 79 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -658 | 1006 | -1664 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 1 | 27 | -401 | 428 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -567 | 877 | -1443 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 0 | 79 | 0 | 79 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -658 | 1006 | -1664 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 1 | 27 | -401 | 428 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | -826 | -400 | -426 |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 5144 | 3724 | 1420 |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 666 | 666 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 6660 | 5253 | 1407 |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | -826 | -400 | -426 |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 5144 | 3724 | 1420 |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 666 | 666 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 6660 | 5253 | 1407 |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 123 | 123 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 547 | 547 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 0 | 0 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 123 | 123 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 547 | 547 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 0 | 0 | 0 |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:0.5:0.25~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 727 | -400 | 1127 |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 6394 | 3724 | 2670 |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 2274 | 666 | 1608 |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 7851 | 5253 | 2598 |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 727 | -400 | 1127 |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 6394 | 3724 | 2670 |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 2274 | 666 | 1608 |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 7851 | 5253 | 2598 |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:376:ALWAYS:0.5:0.5~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -109 | 641 | -750 |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -682 | 123 | -805 |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -197 | 547 | -744 |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -793 | 0 | -792 |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -109 | 641 | -750 |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -682 | 123 | -805 |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -197 | 547 | -744 |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -793 | 0 | -792 |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:0.5:0.5~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 1754 | 1754 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 8647 | 7227 | 1420 |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 4219 | 4219 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 10030 | 8623 | 1407 |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 1754 | 1754 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 8647 | 7227 | 1420 |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 4219 | 4219 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 10030 | 8623 | 1407 |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -812 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -1440 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -893 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -1538 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -812 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -1440 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -893 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -1538 | 0 |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:1.0:0.25~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 3279 | 1754 | 1525 |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 8854 | 7227 | 1627 |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 5724 | 4219 | 1505 |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 10233 | 8623 | 1610 |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 3279 | 1754 | 1525 |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 8854 | 7227 | 1627 |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 5724 | 4219 | 1505 |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 10233 | 8623 | 1610 |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:376:ALWAYS:1.0:0.5~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -812 | 0 |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -1440 | 0 |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -893 | 0 |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -1538 | 0 |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -812 | 0 |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -1440 | 0 |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -893 | 0 |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -1538 | 0 |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:376:ALWAYS:1.0:0.5~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | -400 | 5783 | -6183 |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 3724 | 31906 | -28182 |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 666 | 8199 | -7533 |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 5253 | 32909 | -27656 |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | -400 | 5783 | -6183 |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 3724 | 31906 | -28182 |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 666 | 8199 | -7533 |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 5253 | 32909 | -27656 |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:376:SELL_ALL:0.5~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 123 | 675 | -551 |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 547 | 768 | -221 |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 0 | 545 | -545 |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 123 | 675 | -551 |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 547 | 768 | -221 |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 0 | 545 | -545 |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:376:SELL_ALL:0.5~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 1754 | 5783 | -4029 |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 7227 | 31906 | -24679 |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 4219 | 8199 | -3980 |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 8623 | 32909 | -24286 |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 1754 | 5783 | -4029 |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 7227 | 31906 | -24679 |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 4219 | 8199 | -3980 |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 8623 | 32909 | -24286 |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:376:SELL_ALL:1.0~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 768 | -1661 |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 768 | -1661 |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:376:SELL_ALL:1.0~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5757 | 5783 | -26 |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 28571 | 31906 | -3335 |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 7271 | 8199 | -928 |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 29655 | 32909 | -3253 |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5757 | 5783 | -26 |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 28571 | 31906 | -3335 |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 7271 | 8199 | -928 |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 29655 | 32909 | -3253 |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -654 | -924 | 270 |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -702 | -968 | 266 |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -654 | -924 | 270 |
| CTL36:377:MODEL_ONLY:2~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -702 | -968 | 266 |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -510 | 641 | -1152 |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -595 | 768 | -1362 |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -510 | 641 | -1152 |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -595 | 768 | -1362 |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:377:MODEL_ONLY:2~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 6341 | 5783 | 558 |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 28604 | 31906 | -3302 |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 7518 | 8199 | -681 |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 29688 | 32909 | -3221 |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 6341 | 5783 | 558 |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 28604 | 31906 | -3302 |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 7518 | 8199 | -681 |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 29688 | 32909 | -3221 |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:377:MODEL_ONLY:3~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 768 | -1661 |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 768 | -1661 |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:377:MODEL_ONLY:3~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 6276 | 5783 | 493 |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 28733 | 31906 | -3172 |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 29655 | 32909 | -3253 |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 6276 | 5783 | 493 |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 28733 | 31906 | -3172 |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 29655 | 32909 | -3253 |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:377:STRUCTURE_ONLY:0.5~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -510 | 641 | -1152 |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -595 | 768 | -1362 |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -510 | 641 | -1152 |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -595 | 768 | -1362 |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:377:STRUCTURE_ONLY:0.5~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 6309 | 5783 | 525 |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 28694 | 31906 | -3211 |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 29655 | 32909 | -3253 |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 6309 | 5783 | 525 |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 28694 | 31906 | -3211 |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 29655 | 32909 | -3253 |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:377:STRUCTURE_ONLY:1.0~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -510 | 641 | -1152 |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -595 | 768 | -1362 |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -510 | 641 | -1152 |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -595 | 768 | -1362 |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:377:STRUCTURE_ONLY:1.0~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 6458 | 3561 | 2897 |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 30957 | 31808 | -851 |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8695 | 5752 | 2943 |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32750 | 32916 | -165 |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 6458 | 3561 | 2897 |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 30957 | 31808 | -851 |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8695 | 5752 | 2943 |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32750 | 32916 | -165 |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:378:GAIN_ONLY:0.125~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -1414 | -812 | -602 |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -2904 | -1440 | -1463 |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -1527 | -893 | -634 |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -3056 | -1538 | -1518 |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -1414 | -812 | -602 |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -2904 | -1440 | -1463 |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -1527 | -893 | -634 |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -3056 | -1538 | -1518 |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:378:GAIN_ONLY:0.125~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5626 | 3561 | 2065 |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 30657 | 31808 | -1151 |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 5410 | 5752 | -343 |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32492 | 32916 | -423 |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5626 | 3561 | 2065 |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 30657 | 31808 | -1151 |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 5410 | 5752 | -343 |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32492 | 32916 | -423 |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:378:GAIN_ONLY:0.25~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -1414 | -812 | -602 |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -2279 | -1440 | -839 |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -1527 | -893 | -634 |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -2403 | -1538 | -865 |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -1414 | -812 | -602 |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -2279 | -1440 | -839 |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -1527 | -893 | -634 |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -2403 | -1538 | -865 |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:378:GAIN_ONLY:0.25~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 9700 | 3561 | 6139 |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 69188 | 31808 | 37380 |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 14162 | 5752 | 8409 |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 71789 | 32916 | 38874 |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 9472 | 3561 | 5911 |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 69172 | 31808 | 37364 |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 13967 | 5752 | 8214 |
| CTL36:378:LARGER_INITIAL~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 71789 | 32916 | 38874 |
| CTL36:378:LARGER_INITIAL~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -1800 | -924 | -876 |
| CTL36:378:LARGER_INITIAL~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -1890 | -968 | -921 |
| CTL36:378:LARGER_INITIAL~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -1800 | -924 | -876 |
| CTL36:378:LARGER_INITIAL~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -1890 | -968 | -921 |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -2530 | -812 | -1718 |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -2786 | -1440 | -1346 |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -2777 | -893 | -1883 |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -2981 | -1538 | -1443 |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -2240 | -812 | -1428 |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -2786 | -1440 | -1346 |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -2435 | -893 | -1542 |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -2981 | -1538 | -1443 |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:378:LARGER_INITIAL~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 3561 | 5783 | -2223 |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31808 | 31906 | -97 |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 5752 | 8199 | -2447 |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32916 | 32909 | 7 |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 3561 | 5783 | -2223 |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31808 | 31906 | -97 |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 5752 | 8199 | -2447 |
| CTL36:378:NO_ADD~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32916 | 32909 | 7 |
| CTL36:378:NO_ADD~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:378:NO_ADD~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:378:NO_ADD~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:378:NO_ADD~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 768 | -1661 |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 768 | -1661 |
| CTL36:378:NO_ADD~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| CTL36:378:NO_ADD~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:378:NO_ADD~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:378:NO_ADD~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:378:NO_ADD~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 2 / 2 | 60 | 641 | -582 |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 2 / 2 | 290 | 675 | -384 |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 2 / 2 | 218 | 768 | -549 |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 2 / 2 | 225 | 545 | -320 |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 60 | 641 | -582 |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 290 | 675 | -384 |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 218 | 768 | -549 |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 225 | 545 | -320 |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 60 | 641 | -582 |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 290 | 675 | -384 |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 218 | 768 | -549 |
| CTL36:379:CONSTANT_QTY/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 225 | 545 | -320 |
| CTL36:379:CONSTANT_QTY/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:CONSTANT_QTY/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| CTL36:379:CONSTANT_QTY/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:CONSTANT_QTY/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:379:CONSTANT_QTY/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:CONSTANT_QTY/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FIXED2500/MINUTE/NIFTY/AUTHORIZED10 | - | MISSING comparator | - | - | - | - |
| CTL36:379:FIXED2500/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| CTL36:379:FIXED2500/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 675 | 675 | 0 |
| CTL36:379:FIXED2500/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 768 | 768 | 0 |
| CTL36:379:FIXED2500/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 545 | 545 | 0 |
| CTL36:379:FIXED2500/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| CTL36:379:FIXED2500/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 675 | 675 | 0 |
| CTL36:379:FIXED2500/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 768 | 768 | 0 |
| CTL36:379:FIXED2500/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 545 | 545 | 0 |
| CTL36:379:FIXED2500/MINUTE/SENSEX/AUTHORIZED10 | - | MISSING comparator | - | - | - | - |
| CTL36:379:FIXED2500/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FIXED2500/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FIXED2500/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FIXED2500/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 2 / 1 | 60 | 1116 | -1057 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 2 / 0 | 290 | 0 | 290 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 2 / 1 | 218 | 1051 | -833 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 2 / 0 | 225 | 0 | 225 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 1 | 60 | 1116 | -1057 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 0 | 290 | 0 | 290 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 1 | 218 | 1051 | -833 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 0 | 225 | 0 | 225 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 1 | 60 | 1116 | -1057 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 0 | 290 | 0 | 290 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 1 | 218 | 1051 | -833 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 0 | 225 | 0 | 225 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0001/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 2 / 1 | 60 | 1116 | -1057 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 2 / 0 | 290 | 0 | 290 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 2 / 1 | 218 | 1051 | -833 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 2 / 0 | 225 | 0 | 225 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 1 | 60 | 1116 | -1057 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 0 | 290 | 0 | 290 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 1 | 218 | 1051 | -833 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 0 | 225 | 0 | 225 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 1 | 60 | 1116 | -1057 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 0 | 290 | 0 | 290 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 1 | 218 | 1051 | -833 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 0 | 225 | 0 | 225 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0002/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 2 / 1 | 60 | 1116 | -1057 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 2 / 1 | 290 | 980 | -690 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 2 / 1 | 218 | 1051 | -833 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 2 / 1 | 225 | 915 | -690 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 1 | 60 | 1116 | -1057 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 1 | 290 | 980 | -690 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 1 | 218 | 1051 | -833 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 1 | 225 | 915 | -690 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 1 | 60 | 1116 | -1057 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 1 | 290 | 980 | -690 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 1 | 218 | 1051 | -833 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 1 | 225 | 915 | -690 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0003/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 2 / 1 | 795 | 2862 | -2066 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 2 / 1 | 675 | 980 | -305 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 2 / 1 | 639 | 2699 | -2060 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 2 / 1 | 545 | 915 | -370 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 1 | 795 | 2862 | -2066 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 1 | 675 | 980 | -305 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 1 | 639 | 2699 | -2060 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 1 | 545 | 915 | -370 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 1 | 795 | 2862 | -2066 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 1 | 675 | 980 | -305 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 1 | 639 | 2699 | -2060 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 1 | 545 | 915 | -370 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:379:FLAT_MATCHED:0004/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 1 / 0 | 1116 | 0 | 1116 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 1 / 0 | 1051 | 0 | 1051 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 1 / 0 | 1116 | 0 | 1116 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 1 / 0 | 1051 | 0 | 1051 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 1 / 0 | 1116 | 0 | 1116 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 1 / 0 | 1051 | 0 | 1051 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/SENSEX/AUTHORIZED10 | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/SENSEX/AUTHORIZED10 | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:B_PLUS_V0/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 1 / 2 | 852 | 1003 | -151 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/A | 1 / 0 | -349 | 0 | -349 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 1 / 2 | 765 | 880 | -115 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/A | 1 / 0 | -401 | 0 | -401 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 1 / 2 | 852 | 1003 | -151 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | ordinary | N_LATE/PUT/A | 1 / 0 | -349 | 0 | -349 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 1 / 2 | 765 | 880 | -115 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/LEGACY | adverse | N_LATE/PUT/A | 1 / 0 | -401 | 0 | -401 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 1 / 2 | 852 | 1003 | -151 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/A | 1 / 0 | -349 | 0 | -349 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 1 / 2 | 765 | 880 | -115 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/A | 1 / 0 | -401 | 0 | -401 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| CTL36:380:IDLE_SLEEVE:S15_MG05_PLUS_V0/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN367:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 55 | 0 | -2100 | 2100 |
| EN367:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 52 | 519 | -9454 | 9974 |
| EN367:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 25 | 0 | 557 | -557 |
| EN367:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 36 | 461 | -9334 | 9794 |
| EN367:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 55 | 0 | -2100 | 2100 |
| EN367:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 52 | 519 | -9454 | 9974 |
| EN367:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 25 | 0 | 557 | -557 |
| EN367:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 36 | 461 | -9334 | 9794 |
| EN367:0001/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 8 | 0 | -819 | 819 |
| EN367:0001/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | 351 | -351 |
| EN367:0001/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 5 | 0 | -304 | 304 |
| EN367:0001/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 6 | 0 | 13 | -13 |
| EN367:0001/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 8 | 0 | -819 | 819 |
| EN367:0001/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | 351 | -351 |
| EN367:0001/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 5 | 0 | -304 | 304 |
| EN367:0001/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 6 | 0 | 13 | -13 |
| EN367:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 55 | 0 | -2100 | 2100 |
| EN367:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 52 | 519 | -9454 | 9974 |
| EN367:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 25 | 0 | 557 | -557 |
| EN367:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 36 | 461 | -9334 | 9794 |
| EN367:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 55 | 0 | -2100 | 2100 |
| EN367:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 52 | 519 | -9454 | 9974 |
| EN367:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 25 | 0 | 557 | -557 |
| EN367:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 36 | 461 | -9334 | 9794 |
| EN367:0002/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 8 | 0 | -819 | 819 |
| EN367:0002/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | 351 | -351 |
| EN367:0002/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 5 | 0 | -304 | 304 |
| EN367:0002/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 6 | 0 | 13 | -13 |
| EN367:0002/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 8 | 0 | -819 | 819 |
| EN367:0002/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | 351 | -351 |
| EN367:0002/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 5 | 0 | -304 | 304 |
| EN367:0002/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 6 | 0 | 13 | -13 |
| EN367:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 63 | -909 | -11030 | 10121 |
| EN367:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 70 | 0 | -11540 | 11540 |
| EN367:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 30 | 0 | -7221 | 7221 |
| EN367:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 47 | 0 | -7603 | 7603 |
| EN367:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 63 | -909 | -11030 | 10121 |
| EN367:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 70 | 0 | -11540 | 11540 |
| EN367:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 30 | 0 | -7221 | 7221 |
| EN367:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 47 | 0 | -7603 | 7603 |
| EN367:0003/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 10 | 0 | -708 | 708 |
| EN367:0003/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 11 | 0 | -341 | 341 |
| EN367:0003/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -15 | 15 |
| EN367:0003/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 7 | 0 | -947 | 947 |
| EN367:0003/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 10 | 0 | -708 | 708 |
| EN367:0003/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 11 | 0 | -341 | 341 |
| EN367:0003/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -15 | 15 |
| EN367:0003/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 7 | 0 | -947 | 947 |
| EN367:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 63 | -909 | -11030 | 10121 |
| EN367:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 70 | 0 | -11540 | 11540 |
| EN367:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 30 | 0 | -7221 | 7221 |
| EN367:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 47 | 0 | -7603 | 7603 |
| EN367:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 63 | -909 | -11030 | 10121 |
| EN367:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 70 | 0 | -11540 | 11540 |
| EN367:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 30 | 0 | -7221 | 7221 |
| EN367:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 47 | 0 | -7603 | 7603 |
| EN367:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 10 | 0 | -708 | 708 |
| EN367:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 11 | 0 | -341 | 341 |
| EN367:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -15 | 15 |
| EN367:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 7 | 0 | -947 | 947 |
| EN367:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 10 | 0 | -708 | 708 |
| EN367:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 11 | 0 | -341 | 341 |
| EN367:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -15 | 15 |
| EN367:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 7 | 0 | -947 | 947 |
| EN367:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 4 / 70 | -2636 | -10543 | 7907 |
| EN367:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 72 | 1628 | -11854 | 13482 |
| EN367:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 36 | -429 | -7162 | 6733 |
| EN367:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 45 | 1557 | -8138 | 9695 |
| EN367:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 4 / 70 | -2636 | -10543 | 7907 |
| EN367:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 72 | 1628 | -11854 | 13482 |
| EN367:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 36 | -429 | -7162 | 6733 |
| EN367:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 45 | 1557 | -8138 | 9695 |
| EN367:0005/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 13 | 0 | -4424 | 4424 |
| EN367:0005/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | -1985 | 1985 |
| EN367:0005/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -1655 | 1655 |
| EN367:0005/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 5 | 0 | -2566 | 2566 |
| EN367:0005/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 13 | 0 | -4424 | 4424 |
| EN367:0005/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | -1985 | 1985 |
| EN367:0005/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -1655 | 1655 |
| EN367:0005/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 5 | 0 | -2566 | 2566 |
| EN367:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 5 / 70 | -1657 | -10543 | 8886 |
| EN367:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 72 | 1628 | -11854 | 13482 |
| EN367:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 36 | -630 | -7162 | 6531 |
| EN367:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 45 | 1557 | -8138 | 9695 |
| EN367:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 5 / 70 | -1657 | -10543 | 8886 |
| EN367:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 72 | 1628 | -11854 | 13482 |
| EN367:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 36 | -630 | -7162 | 6531 |
| EN367:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 45 | 1557 | -8138 | 9695 |
| EN367:0006/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 13 | 0 | -4424 | 4424 |
| EN367:0006/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | -1985 | 1985 |
| EN367:0006/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -1655 | 1655 |
| EN367:0006/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 5 | 0 | -2566 | 2566 |
| EN367:0006/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 13 | 0 | -4424 | 4424 |
| EN367:0006/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 7 | 0 | -1985 | 1985 |
| EN367:0006/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 3 | 0 | -1655 | 1655 |
| EN367:0006/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 5 | 0 | -2566 | 2566 |
| EN368:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | 753 | 641 | 112 |
| EN368:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 5 / 2 | 1808 | 675 | 1134 |
| EN368:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 688 | 768 | -80 |
| EN368:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 / 2 | 2250 | 545 | 1705 |
| EN368:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | 753 | 641 | 112 |
| EN368:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 5 / 2 | 1808 | 675 | 1134 |
| EN368:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 688 | 768 | -80 |
| EN368:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 / 2 | 2250 | 545 | 1705 |
| EN368:0001/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN368:0001/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN368:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN368:0001/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN368:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN368:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 6 / 2 | 1309 | 675 | 634 |
| EN368:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN368:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 / 2 | 1699 | 545 | 1154 |
| EN368:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN368:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 6 / 2 | 1309 | 675 | 634 |
| EN368:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN368:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 / 2 | 1699 | 545 | 1154 |
| EN368:0002/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN368:0002/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN368:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN368:0002/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN368:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 3 / 2 | 587 | 641 | -55 |
| EN368:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 6 / 2 | 1826 | 675 | 1152 |
| EN368:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 3 / 2 | 541 | 768 | -227 |
| EN368:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 / 2 | 2242 | 545 | 1697 |
| EN368:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 3 / 2 | 587 | 641 | -55 |
| EN368:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 6 / 2 | 1826 | 675 | 1152 |
| EN368:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 3 / 2 | 541 | 768 | -227 |
| EN368:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 / 2 | 2242 | 545 | 1697 |
| EN368:0003/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN368:0003/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN368:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN368:0003/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN368:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 133 | 641 | -7769 | 8410 |
| EN368:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 156 | 675 | -23116 | 23790 |
| EN368:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 122 | 768 | 1942 | -1175 |
| EN368:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 117 | 545 | -35928 | 36472 |
| EN368:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 133 | 641 | -7769 | 8410 |
| EN368:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 156 | 675 | -23116 | 23790 |
| EN368:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 122 | 768 | 1942 | -1175 |
| EN368:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 117 | 545 | -35928 | 36472 |
| EN368:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 0 / 19 | 0 | -9663 | 9663 |
| EN368:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/PUT/P | 0 / 17 | 0 | 1836 | -1836 |
| EN368:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 0 / 18 | 0 | -8289 | 8289 |
| EN368:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/PUT/P | 0 / 15 | 0 | -1974 | 1974 |
| EN368:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 0 / 19 | 0 | -9663 | 9663 |
| EN368:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/PUT/P | 0 / 17 | 0 | 1836 | -1836 |
| EN368:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 0 / 18 | 0 | -8289 | 8289 |
| EN368:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/PUT/P | 0 / 15 | 0 | -1974 | 1974 |
| EN368:0004/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN368:0004/SECOND/NIFTY_PARTIAL/PRIMARY | - | MISSING comparator | - | - | - | - |
| EN368:0004/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN368:0004/SECOND/NIFTY/PRIMARY | - | MISSING comparator | - | - | - | - |
| EN368:0004/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN368:0004/SECOND/SENSEX/PRIMARY | - | MISSING comparator | - | - | - | - |
| EN368:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 3 / 2 | 48 | 641 | -593 |
| EN368:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 4 / 2 | 2768 | 675 | 2093 |
| EN368:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 3 / 2 | 9 | 768 | -759 |
| EN368:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 / 2 | 2508 | 545 | 1963 |
| EN368:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 3 / 2 | 48 | 641 | -593 |
| EN368:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 4 / 2 | 2768 | 675 | 2093 |
| EN368:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 3 / 2 | 9 | 768 | -759 |
| EN368:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 / 2 | 2508 | 545 | 1963 |
| EN368:0005/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN368:0005/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN368:0005/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN368:0005/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN368:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 / 2 | -3985 | 641 | -4626 |
| EN368:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 13 / 2 | -320 | 675 | -994 |
| EN368:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -737 | 768 | -1505 |
| EN368:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 10 / 2 | 931 | 545 | 387 |
| EN368:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 / 2 | -3985 | 641 | -4626 |
| EN368:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 13 / 2 | -320 | 675 | -994 |
| EN368:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -737 | 768 | -1505 |
| EN368:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 10 / 2 | 931 | 545 | 387 |
| EN368:0006/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN368:0006/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN368:0006/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN368:0006/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN369:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | -519 | 641 | -1161 |
| EN369:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 5 / 2 | -1343 | 675 | -2018 |
| EN369:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | -422 | 768 | -1190 |
| EN369:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 / 2 | -850 | 545 | -1394 |
| EN369:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | -519 | 641 | -1161 |
| EN369:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 5 / 2 | -1343 | 675 | -2018 |
| EN369:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | -422 | 768 | -1190 |
| EN369:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 / 2 | -850 | 545 | -1394 |
| EN369:0001/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN369:0001/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN369:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN369:0001/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN369:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 2 | 0 | 641 | -641 |
| EN369:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| EN369:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| EN369:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| EN369:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 2 | 0 | 641 | -641 |
| EN369:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| EN369:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| EN369:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| EN369:0002/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN369:0002/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN369:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN369:0002/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN369:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 / 2 | -1537 | 641 | -2179 |
| EN369:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 9 / 2 | -2866 | 675 | -3540 |
| EN369:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 123 | 768 | -645 |
| EN369:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 / 2 | -2175 | 545 | -2719 |
| EN369:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 / 2 | -1537 | 641 | -2179 |
| EN369:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 9 / 2 | -2866 | 675 | -3540 |
| EN369:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 123 | 768 | -645 |
| EN369:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 / 2 | -2175 | 545 | -2719 |
| EN369:0003/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN369:0003/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN369:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN369:0003/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN369:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 8 / 2 | -2747 | 641 | -3388 |
| EN369:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 / 2 | -1605 | 675 | -2280 |
| EN369:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 3 / 2 | -929 | 768 | -1696 |
| EN369:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 7 / 2 | -2619 | 545 | -3163 |
| EN369:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 8 / 2 | -2747 | 641 | -3388 |
| EN369:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 11 / 2 | -1605 | 675 | -2280 |
| EN369:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 3 / 2 | -929 | 768 | -1696 |
| EN369:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 7 / 2 | -2619 | 545 | -3163 |
| EN369:0004/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN369:0004/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN369:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN369:0004/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN369:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 8 / 2 | -904 | 641 | -1545 |
| EN369:0005/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 10 / 2 | -3035 | 675 | -3709 |
| EN369:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -338 | 768 | -1105 |
| EN369:0005/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 / 2 | -1137 | 545 | -1682 |
| EN369:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 8 / 2 | -904 | 641 | -1545 |
| EN369:0005/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 10 / 2 | -3035 | 675 | -3709 |
| EN369:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -338 | 768 | -1105 |
| EN369:0005/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 / 2 | -1137 | 545 | -1682 |
| EN369:0005/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN369:0005/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN369:0005/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN369:0005/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN369:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 4 / 2 | -2056 | 641 | -2697 |
| EN369:0006/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 13 / 2 | 2194 | 675 | 1520 |
| EN369:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 51 | 768 | -717 |
| EN369:0006/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 2 | 2622 | 545 | 2077 |
| EN369:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 4 / 2 | -2056 | 641 | -2697 |
| EN369:0006/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 13 / 2 | 2194 | 675 | 1520 |
| EN369:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 51 | 768 | -717 |
| EN369:0006/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 2 | 2622 | 545 | 2077 |
| EN369:0006/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN369:0006/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN369:0006/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN369:0006/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN370:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN370:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 685 | 675 | 10 |
| EN370:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN370:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 367 | 545 | -178 |
| EN370:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN370:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 685 | 675 | 10 |
| EN370:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN370:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 367 | 545 | -178 |
| EN370:0001/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN370:0001/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN370:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN370:0001/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN370:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN370:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 675 | 675 | 0 |
| EN370:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN370:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 545 | 545 | 0 |
| EN370:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN370:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 675 | 675 | 0 |
| EN370:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN370:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 545 | 545 | 0 |
| EN370:0002/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN370:0002/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN370:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN370:0002/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN370:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 1110 | 641 | 468 |
| EN370:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 4 / 2 | -1183 | 675 | -1857 |
| EN370:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 980 | 768 | 212 |
| EN370:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 4 / 2 | -1592 | 545 | -2137 |
| EN370:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 1110 | 641 | 468 |
| EN370:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 4 / 2 | -1183 | 675 | -1857 |
| EN370:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 980 | 768 | 212 |
| EN370:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 4 / 2 | -1592 | 545 | -2137 |
| EN370:0003/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN370:0003/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN370:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN370:0003/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN370:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 1110 | 641 | 468 |
| EN370:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 6 / 2 | -2247 | 675 | -2922 |
| EN370:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 980 | 768 | 212 |
| EN370:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 6 / 2 | -2767 | 545 | -3312 |
| EN370:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 1110 | 641 | 468 |
| EN370:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 6 / 2 | -2247 | 675 | -2922 |
| EN370:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 980 | 768 | 212 |
| EN370:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 6 / 2 | -2767 | 545 | -3312 |
| EN370:0004/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN370:0004/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN370:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN370:0004/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN371:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | -909 | 641 | -1550 |
| EN371:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| EN371:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| EN371:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| EN371:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | -909 | 641 | -1550 |
| EN371:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| EN371:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| EN371:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| EN371:0001/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN371:0001/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN371:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN371:0001/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN371:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 2 | 0 | 641 | -641 |
| EN371:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 2 | -325 | 675 | -999 |
| EN371:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| EN371:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 2 | -481 | 545 | -1025 |
| EN371:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 2 | 0 | 641 | -641 |
| EN371:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 2 | -325 | 675 | -999 |
| EN371:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| EN371:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 2 | -481 | 545 | -1025 |
| EN371:0002/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN371:0002/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN371:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN371:0002/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN371:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | -909 | 641 | -1550 |
| EN371:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 5 / 2 | -909 | 675 | -1584 |
| EN371:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| EN371:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 / 2 | -1169 | 545 | -1713 |
| EN371:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | -909 | 641 | -1550 |
| EN371:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 5 / 2 | -909 | 675 | -1584 |
| EN371:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| EN371:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 / 2 | -1169 | 545 | -1713 |
| EN371:0003/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN371:0003/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN371:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN371:0003/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN371:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 0 / 2 | 0 | 641 | -641 |
| EN371:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| EN371:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| EN371:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| EN371:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 0 / 2 | 0 | 641 | -641 |
| EN371:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| EN371:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 0 / 2 | 0 | 768 | -768 |
| EN371:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| EN371:0004/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN371:0004/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN371:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN371:0004/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN373:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 / 5 | 261 | 1058 | -797 |
| EN373:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 10 / 8 | 2919 | 2833 | 85 |
| EN373:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 4 | -307 | 578 | -885 |
| EN373:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 / 3 | 2280 | 3049 | -768 |
| EN373:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 / 5 | 261 | 1058 | -797 |
| EN373:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 10 / 8 | 2919 | 2833 | 85 |
| EN373:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 4 | -307 | 578 | -885 |
| EN373:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 / 3 | 2280 | 3049 | -768 |
| EN373:0001/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN373:0001/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN373:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN373:0001/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN373:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 10 / 8 | -1128 | -127 | -1000 |
| EN373:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 16 / 14 | -2736 | 794 | -3530 |
| EN373:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 8 / 7 | -2447 | -2091 | -356 |
| EN373:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 7 | -4928 | -1635 | -3293 |
| EN373:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 10 / 8 | -1513 | -513 | -1000 |
| EN373:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 16 / 14 | -2278 | 1251 | -3530 |
| EN373:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 8 / 7 | -2447 | -2091 | -356 |
| EN373:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 7 | -4236 | -944 | -3293 |
| EN373:0002/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN373:0002/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN373:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN373:0002/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN373:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 7 / 5 | 261 | 1058 | -797 |
| EN373:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 10 / 8 | 2919 | 2833 | 85 |
| EN373:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 4 | -307 | 578 | -885 |
| EN373:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 5 / 3 | 2280 | 3049 | -768 |
| EN373:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 7 / 5 | 261 | 1058 | -797 |
| EN373:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 10 / 8 | 2919 | 2833 | 85 |
| EN373:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 4 | -307 | 578 | -885 |
| EN373:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 5 / 3 | 2280 | 3049 | -768 |
| EN373:0003/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN373:0003/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN373:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN373:0003/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN373:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 10 / 8 | -1128 | -127 | -1000 |
| EN373:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 16 / 14 | 168 | 794 | -626 |
| EN373:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 8 / 7 | -2447 | -2091 | -356 |
| EN373:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 7 | -2102 | -1635 | -467 |
| EN373:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 10 / 8 | -1513 | -513 | -1000 |
| EN373:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 16 / 14 | 625 | 1251 | -626 |
| EN373:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 8 / 7 | -2447 | -2091 | -356 |
| EN373:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 7 | -1410 | -944 | -467 |
| EN373:0004/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN373:0004/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN373:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN373:0004/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0001/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0001/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0001/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0001/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0001/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0001/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0001/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0001/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0001/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0001/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0001/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0001/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0002/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0002/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0002/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0002/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0002/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0002/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0002/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0002/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0002/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0002/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0002/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0002/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0003/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0003/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0003/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0003/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0003/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0003/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0003/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0003/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0003/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0003/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0003/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0003/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0004/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0004/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0004/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0004/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0004/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0004/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0004/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0004/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0004/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0004/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0004/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0004/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0005/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0005/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0005/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0005/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0005/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0005/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0005/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0005/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0005/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0005/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0005/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0005/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0006/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0006/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0006/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0006/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0006/SECOND/NIFTY/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0006/SECOND/NIFTY/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0006/SECOND/NIFTY/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0006/SECOND/NIFTY/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN374:0006/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN374:0006/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN374:0006/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN374:0006/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 2066 | 3717 |
| EN375:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31867 | 30164 | 1703 |
| EN375:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 4530 | 3669 |
| EN375:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32870 | 31187 | 1684 |
| EN375:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 2066 | 3717 |
| EN375:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31867 | 30164 | 1703 |
| EN375:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 4530 | 3669 |
| EN375:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32870 | 31187 | 1684 |
| EN375:0001~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN375:0001~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN375:0001~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN375:0001~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN375:0001~B/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0001~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0001~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0001~B/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0001~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| EN375:0001~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| EN375:0001~B/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0001~B/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0001~B/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0001~MG/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0001~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0001~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0001~MG/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0001~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 653 | 1003 | -350 |
| EN375:0001~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 1 | -349 | -349 | 0 |
| EN375:0001~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 533 | 880 | -347 |
| EN375:0001~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 1 | -401 | -401 | 0 |
| EN375:0001~MG/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0001~MG/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0001~MG/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 2176 | 2066 | 111 |
| EN375:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 9589 | 30164 | -20575 |
| EN375:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 4219 | 4530 | -311 |
| EN375:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 9573 | 31187 | -21613 |
| EN375:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 2176 | 2066 | 111 |
| EN375:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 9589 | 30164 | -20575 |
| EN375:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 4219 | 4530 | -311 |
| EN375:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 9573 | 31187 | -21613 |
| EN375:0002~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN375:0002~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN375:0002~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN375:0002~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN375:0002~B/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0002~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0002~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0002~B/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0002~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 2310 | -1041 |
| EN375:0002~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 2177 | -1032 |
| EN375:0002~B/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0002~B/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0002~B/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0002~MG/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0002~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0002~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0002~MG/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0002~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 987 | 1003 | -16 |
| EN375:0002~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 1 | 0 | -349 | 349 |
| EN375:0002~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 1117 | 880 | 237 |
| EN375:0002~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 1 | -401 | -401 | 0 |
| EN375:0002~MG/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0002~MG/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0002~MG/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 2066 | 3717 |
| EN375:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31867 | 30164 | 1703 |
| EN375:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 4530 | 3669 |
| EN375:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32870 | 31187 | 1684 |
| EN375:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 2066 | 3717 |
| EN375:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31867 | 30164 | 1703 |
| EN375:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 4530 | 3669 |
| EN375:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32870 | 31187 | 1684 |
| EN375:0003~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN375:0003~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN375:0003~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN375:0003~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN375:0003~B/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0003~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0003~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0003~B/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0003~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 2310 | -1041 |
| EN375:0003~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 2177 | -1032 |
| EN375:0003~B/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0003~B/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0003~B/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0003~MG/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0003~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0003~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0003~MG/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0003~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -242 | 1003 | -1246 |
| EN375:0003~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 1 | 0 | -349 | 349 |
| EN375:0003~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -353 | 880 | -1233 |
| EN375:0003~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 1 | 0 | -401 | 401 |
| EN375:0003~MG/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0003~MG/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0003~MG/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 2066 | 3717 |
| EN375:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31906 | 30164 | 1742 |
| EN375:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 4530 | 3669 |
| EN375:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 31187 | 1722 |
| EN375:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 2066 | 3717 |
| EN375:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31906 | 30164 | 1742 |
| EN375:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 4530 | 3669 |
| EN375:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 31187 | 1722 |
| EN375:0004~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN375:0004~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN375:0004~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN375:0004~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN375:0004~B/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0004~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0004~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0004~B/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0004~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| EN375:0004~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| EN375:0004~B/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0004~B/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0004~B/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0004~MG/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0004~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0004~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0004~MG/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0004~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 1003 | 1003 | 0 |
| EN375:0004~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 1 | -349 | -349 | 0 |
| EN375:0004~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 880 | 880 | 0 |
| EN375:0004~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 1 | -401 | -401 | 0 |
| EN375:0004~MG/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0004~MG/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0004~MG/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0005~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 2416 | 2066 | 350 |
| EN375:0005~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 7094 | 30164 | -23070 |
| EN375:0005~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 4219 | 4530 | -311 |
| EN375:0005~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 8506 | 31187 | -22680 |
| EN375:0005~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 2416 | 2066 | 350 |
| EN375:0005~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 7094 | 30164 | -23070 |
| EN375:0005~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 4219 | 4530 | -311 |
| EN375:0005~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 8506 | 31187 | -22680 |
| EN375:0005~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN375:0005~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN375:0005~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN375:0005~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN375:0005~B/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0005~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0005~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0005~B/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0005~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 2310 | -1041 |
| EN375:0005~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 2177 | -1032 |
| EN375:0005~B/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0005~B/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0005~B/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0005~MG/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0005~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0005~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0005~MG/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0005~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 877 | 1003 | -126 |
| EN375:0005~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 1 | 0 | -349 | 349 |
| EN375:0005~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 1006 | 880 | 126 |
| EN375:0005~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 1 | -401 | -401 | 0 |
| EN375:0005~MG/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0005~MG/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0005~MG/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0006~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 2066 | 3717 |
| EN375:0006~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31906 | 30164 | 1742 |
| EN375:0006~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 4530 | 3669 |
| EN375:0006~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 31187 | 1722 |
| EN375:0006~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 2066 | 3717 |
| EN375:0006~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31906 | 30164 | 1742 |
| EN375:0006~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 4530 | 3669 |
| EN375:0006~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 31187 | 1722 |
| EN375:0006~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN375:0006~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN375:0006~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN375:0006~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN375:0006~B/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0006~B/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0006~B/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0006~B/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0006~B/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 2310 | -1041 |
| EN375:0006~B/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 2177 | -1032 |
| EN375:0006~B/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0006~B/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0006~B/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0006~MG/SECOND/NIFTY_PARTIAL/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0006~MG/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0006~MG/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN375:0006~MG/SECOND/NIFTY/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0006~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 108 | 1003 | -895 |
| EN375:0006~MG/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 1 | 0 | -349 | 349 |
| EN375:0006~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -6 | 880 | -886 |
| EN375:0006~MG/SECOND/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 1 | 0 | -401 | 401 |
| EN375:0006~MG/SECOND/SENSEX/LEGACY | - | MISSING comparator | - | - | - | - |
| EN375:0006~MG/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN375:0006~MG/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN376:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | -1876 | -400 | -1476 |
| EN376:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 32042 | 3724 | 28318 |
| EN376:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 666 | 666 | 0 |
| EN376:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 33149 | 5253 | 27896 |
| EN376:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | -1876 | -400 | -1476 |
| EN376:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 32042 | 3724 | 28318 |
| EN376:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 666 | 666 | 0 |
| EN376:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 33149 | 5253 | 27896 |
| EN376:0001~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0001~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0001~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0001~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0001~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| EN376:0001~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 123 | 123 | 0 |
| EN376:0001~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 547 | 547 | 0 |
| EN376:0001~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 0 | 0 | 0 |
| EN376:0001~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| EN376:0001~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 123 | 123 | 0 |
| EN376:0001~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 547 | 547 | 0 |
| EN376:0001~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 0 | 0 | 0 |
| EN376:0001~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN376:0001~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN376:0001~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN376:0001~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN376:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | -1876 | -400 | -1476 |
| EN376:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 32042 | 3724 | 28318 |
| EN376:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 666 | 666 | 0 |
| EN376:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 33149 | 5253 | 27896 |
| EN376:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | -1876 | -400 | -1476 |
| EN376:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 32042 | 3724 | 28318 |
| EN376:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 666 | 666 | 0 |
| EN376:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 33149 | 5253 | 27896 |
| EN376:0002~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0002~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0002~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0002~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0002~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| EN376:0002~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | 123 | 123 | 0 |
| EN376:0002~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | 547 | 547 | 0 |
| EN376:0002~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | 0 | 0 | 0 |
| EN376:0002~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | 641 | 641 | 0 |
| EN376:0002~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | 123 | 123 | 0 |
| EN376:0002~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | 547 | 547 | 0 |
| EN376:0002~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | 0 | 0 | 0 |
| EN376:0002~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN376:0002~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN376:0002~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN376:0002~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN376:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | -400 | 6183 |
| EN376:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31906 | 3724 | 28182 |
| EN376:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 666 | 7533 |
| EN376:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 5253 | 27656 |
| EN376:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | -400 | 6183 |
| EN376:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31906 | 3724 | 28182 |
| EN376:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 666 | 7533 |
| EN376:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 5253 | 27656 |
| EN376:0003~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0003~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0003~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0003~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0003~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| EN376:0003~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 123 | -1563 |
| EN376:0003~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 547 | -1440 |
| EN376:0003~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 0 | -1538 |
| EN376:0003~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| EN376:0003~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 123 | -1563 |
| EN376:0003~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 547 | -1440 |
| EN376:0003~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 0 | -1538 |
| EN376:0003~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN376:0003~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN376:0003~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN376:0003~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN376:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | -400 | 6183 |
| EN376:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31906 | 3724 | 28182 |
| EN376:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 666 | 7533 |
| EN376:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 5253 | 27656 |
| EN376:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | -400 | 6183 |
| EN376:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31906 | 3724 | 28182 |
| EN376:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 666 | 7533 |
| EN376:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 5253 | 27656 |
| EN376:0004~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0004~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0004~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0004~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0004~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| EN376:0004~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 123 | -1563 |
| EN376:0004~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 547 | -1440 |
| EN376:0004~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 0 | -1538 |
| EN376:0004~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| EN376:0004~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 123 | -1563 |
| EN376:0004~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 547 | -1440 |
| EN376:0004~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 0 | -1538 |
| EN376:0004~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN376:0004~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN376:0004~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN376:0004~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN376:0005~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 1754 | 1754 | 0 |
| EN376:0005~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 35545 | 7227 | 28318 |
| EN376:0005~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 4219 | 4219 | 0 |
| EN376:0005~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 36519 | 8623 | 27896 |
| EN376:0005~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 1754 | 1754 | 0 |
| EN376:0005~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 35545 | 7227 | 28318 |
| EN376:0005~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 4219 | 4219 | 0 |
| EN376:0005~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 36519 | 8623 | 27896 |
| EN376:0005~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0005~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0005~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0005~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0005~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -812 | 0 |
| EN376:0005~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -1440 | 0 |
| EN376:0005~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -893 | 0 |
| EN376:0005~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -1538 | 0 |
| EN376:0005~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -812 | 0 |
| EN376:0005~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -1440 | 0 |
| EN376:0005~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -893 | 0 |
| EN376:0005~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -1538 | 0 |
| EN376:0005~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN376:0005~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN376:0005~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN376:0005~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN376:0006~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 1754 | 1754 | 0 |
| EN376:0006~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 35545 | 7227 | 28318 |
| EN376:0006~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 4219 | 4219 | 0 |
| EN376:0006~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 36519 | 8623 | 27896 |
| EN376:0006~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 1754 | 1754 | 0 |
| EN376:0006~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 35545 | 7227 | 28318 |
| EN376:0006~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 4219 | 4219 | 0 |
| EN376:0006~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 36519 | 8623 | 27896 |
| EN376:0006~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0006~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0006~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0006~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0006~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -812 | 0 |
| EN376:0006~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -1440 | 0 |
| EN376:0006~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -893 | 0 |
| EN376:0006~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -1538 | 0 |
| EN376:0006~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -812 | 0 |
| EN376:0006~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -1440 | 0 |
| EN376:0006~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -893 | 0 |
| EN376:0006~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -1538 | 0 |
| EN376:0006~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN376:0006~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN376:0006~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN376:0006~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN376:0007~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 1754 | 4029 |
| EN376:0007~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31906 | 7227 | 24679 |
| EN376:0007~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 4219 | 3980 |
| EN376:0007~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 8623 | 24286 |
| EN376:0007~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 1754 | 4029 |
| EN376:0007~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31906 | 7227 | 24679 |
| EN376:0007~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 4219 | 3980 |
| EN376:0007~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 8623 | 24286 |
| EN376:0007~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0007~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0007~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0007~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0007~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -812 | 0 |
| EN376:0007~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -1440 | 0 |
| EN376:0007~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -893 | 0 |
| EN376:0007~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -1538 | 0 |
| EN376:0007~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -812 | 0 |
| EN376:0007~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -1440 | 0 |
| EN376:0007~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -893 | 0 |
| EN376:0007~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -1538 | 0 |
| EN376:0007~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN376:0007~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN376:0007~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN376:0007~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN376:0008~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 1754 | 4029 |
| EN376:0008~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31906 | 7227 | 24679 |
| EN376:0008~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 4219 | 3980 |
| EN376:0008~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 8623 | 24286 |
| EN376:0008~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 1754 | 4029 |
| EN376:0008~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31906 | 7227 | 24679 |
| EN376:0008~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 4219 | 3980 |
| EN376:0008~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 8623 | 24286 |
| EN376:0008~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0008~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0008~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN376:0008~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN376:0008~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -812 | 0 |
| EN376:0008~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -1440 | 0 |
| EN376:0008~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -893 | 0 |
| EN376:0008~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -1538 | 0 |
| EN376:0008~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -812 | 0 |
| EN376:0008~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -1440 | 0 |
| EN376:0008~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -893 | 0 |
| EN376:0008~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -1538 | 0 |
| EN376:0008~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN376:0008~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN376:0008~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN376:0008~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN377:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 6276 | 5783 | 493 |
| EN377:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 28571 | 31906 | -3335 |
| EN377:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN377:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 29655 | 32909 | -3253 |
| EN377:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 6276 | 5783 | 493 |
| EN377:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 28571 | 31906 | -3335 |
| EN377:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN377:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 29655 | 32909 | -3253 |
| EN377:0001~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN377:0001~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN377:0001~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN377:0001~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN377:0001~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -510 | 641 | -1152 |
| EN377:0001~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| EN377:0001~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -595 | 768 | -1362 |
| EN377:0001~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| EN377:0001~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -510 | 641 | -1152 |
| EN377:0001~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| EN377:0001~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -595 | 768 | -1362 |
| EN377:0001~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| EN377:0001~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN377:0001~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN377:0001~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN377:0001~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN377:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 6341 | 5783 | 558 |
| EN377:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 28604 | 31906 | -3302 |
| EN377:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN377:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 29688 | 32909 | -3221 |
| EN377:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 6341 | 5783 | 558 |
| EN377:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 28604 | 31906 | -3302 |
| EN377:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN377:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 29688 | 32909 | -3221 |
| EN377:0002~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN377:0002~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN377:0002~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN377:0002~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN377:0002~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| EN377:0002~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| EN377:0002~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 768 | -1661 |
| EN377:0002~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| EN377:0002~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| EN377:0002~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| EN377:0002~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 768 | -1661 |
| EN377:0002~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| EN377:0002~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN377:0002~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN377:0002~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN377:0002~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN377:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 6309 | 5783 | 525 |
| EN377:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 28571 | 31906 | -3335 |
| EN377:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN377:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 29655 | 32909 | -3253 |
| EN377:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 6309 | 5783 | 525 |
| EN377:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 28571 | 31906 | -3335 |
| EN377:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN377:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 29655 | 32909 | -3253 |
| EN377:0003~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN377:0003~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN377:0003~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN377:0003~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN377:0003~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -510 | 641 | -1152 |
| EN377:0003~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| EN377:0003~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -595 | 768 | -1362 |
| EN377:0003~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| EN377:0003~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -510 | 641 | -1152 |
| EN377:0003~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| EN377:0003~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -595 | 768 | -1362 |
| EN377:0003~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| EN377:0003~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN377:0003~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN377:0003~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN377:0003~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN377:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 6289 | 5783 | 506 |
| EN377:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 28604 | 31906 | -3302 |
| EN377:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN377:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 29688 | 32909 | -3221 |
| EN377:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 6289 | 5783 | 506 |
| EN377:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 28604 | 31906 | -3302 |
| EN377:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN377:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 29688 | 32909 | -3221 |
| EN377:0004~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN377:0004~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN377:0004~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN377:0004~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN377:0004~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| EN377:0004~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| EN377:0004~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 768 | -1661 |
| EN377:0004~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| EN377:0004~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | 641 | -1453 |
| EN377:0004~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | 675 | -2115 |
| EN377:0004~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | 768 | -1661 |
| EN377:0004~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | 545 | -2082 |
| EN377:0004~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN377:0004~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN377:0004~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN377:0004~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN378:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 3561 | 6458 | -2897 |
| EN378:0001~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31808 | 30957 | 851 |
| EN378:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 5752 | 8695 | -2943 |
| EN378:0001~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32916 | 32750 | 165 |
| EN378:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 3561 | 6458 | -2897 |
| EN378:0001~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31808 | 30957 | 851 |
| EN378:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 5752 | 8695 | -2943 |
| EN378:0001~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32916 | 32750 | 165 |
| EN378:0001~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN378:0001~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN378:0001~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN378:0001~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN378:0001~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -1414 | 602 |
| EN378:0001~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -2904 | 1463 |
| EN378:0001~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -1527 | 634 |
| EN378:0001~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -3056 | 1518 |
| EN378:0001~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -1414 | 602 |
| EN378:0001~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -2904 | 1463 |
| EN378:0001~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -1527 | 634 |
| EN378:0001~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -3056 | 1518 |
| EN378:0001~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN378:0001~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN378:0001~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN378:0001~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN378:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 3561 | 6458 | -2897 |
| EN378:0002~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31808 | 30957 | 851 |
| EN378:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 5752 | 8695 | -2943 |
| EN378:0002~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32916 | 32750 | 165 |
| EN378:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 3561 | 6458 | -2897 |
| EN378:0002~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31808 | 30957 | 851 |
| EN378:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 5752 | 8695 | -2943 |
| EN378:0002~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32916 | 32750 | 165 |
| EN378:0002~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN378:0002~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN378:0002~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN378:0002~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN378:0002~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -1414 | 602 |
| EN378:0002~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -2904 | 1463 |
| EN378:0002~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -1527 | 634 |
| EN378:0002~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -3056 | 1518 |
| EN378:0002~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -1414 | 602 |
| EN378:0002~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -2904 | 1463 |
| EN378:0002~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -1527 | 634 |
| EN378:0002~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -3056 | 1518 |
| EN378:0002~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN378:0002~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN378:0002~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN378:0002~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN378:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 3561 | 5626 | -2065 |
| EN378:0003~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31808 | 30657 | 1151 |
| EN378:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 5752 | 5410 | 343 |
| EN378:0003~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32916 | 32492 | 423 |
| EN378:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 3561 | 5626 | -2065 |
| EN378:0003~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31808 | 30657 | 1151 |
| EN378:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 5752 | 5410 | 343 |
| EN378:0003~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32916 | 32492 | 423 |
| EN378:0003~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN378:0003~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN378:0003~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN378:0003~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN378:0003~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -1414 | 602 |
| EN378:0003~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -2279 | 839 |
| EN378:0003~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -1527 | 634 |
| EN378:0003~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -2403 | 865 |
| EN378:0003~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -1414 | 602 |
| EN378:0003~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -2279 | 839 |
| EN378:0003~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -1527 | 634 |
| EN378:0003~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -2403 | 865 |
| EN378:0003~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN378:0003~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN378:0003~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN378:0003~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN378:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 3561 | 5626 | -2065 |
| EN378:0004~B/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 12 / 12 | 31808 | 30657 | 1151 |
| EN378:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 5752 | 5410 | 343 |
| EN378:0004~B/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32916 | 32492 | 423 |
| EN378:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 3561 | 5626 | -2065 |
| EN378:0004~B/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 12 | 31808 | 30657 | 1151 |
| EN378:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 5752 | 5410 | 343 |
| EN378:0004~B/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32916 | 32492 | 423 |
| EN378:0004~B/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN378:0004~B/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN378:0004~B/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN378:0004~B/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN378:0004~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -1414 | 602 |
| EN378:0004~V0/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -2279 | 839 |
| EN378:0004~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -1527 | 634 |
| EN378:0004~V0/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -2403 | 865 |
| EN378:0004~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 2 / 2 | -812 | -1414 | 602 |
| EN378:0004~V0/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 2 / 2 | -1440 | -2279 | 839 |
| EN378:0004~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 2 / 2 | -893 | -1527 | 634 |
| EN378:0004~V0/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 2 / 2 | -1538 | -2403 | 865 |
| EN378:0004~V0/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN378:0004~V0/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN378:0004~V0/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN378:0004~V0/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN379:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN379:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| EN379:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN379:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| EN379:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN379:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| EN379:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN379:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| EN379:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN379:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| EN379:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN379:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| EN379:0001/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN379:0001/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN379:0001/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN379:0001/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN379:0001/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN379:0001/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN379:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN379:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| EN379:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN379:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| EN379:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN379:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| EN379:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN379:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| EN379:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN379:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 0 / 2 | 0 | 675 | -675 |
| EN379:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN379:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 0 / 2 | 0 | 545 | -545 |
| EN379:0002/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN379:0002/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN379:0002/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN379:0002/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN379:0002/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN379:0002/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN379:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN379:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 1 / 2 | 980 | 675 | 305 |
| EN379:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN379:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 1 / 2 | 915 | 545 | 370 |
| EN379:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN379:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 2 | 980 | 675 | 305 |
| EN379:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN379:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 2 | 915 | 545 | 370 |
| EN379:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | 1116 | 641 | 475 |
| EN379:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 2 | 980 | 675 | 305 |
| EN379:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 1051 | 768 | 284 |
| EN379:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 2 | 915 | 545 | 370 |
| EN379:0003/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN379:0003/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN379:0003/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN379:0003/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN379:0003/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN379:0003/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN379:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 2 | 2862 | 641 | 2220 |
| EN379:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 1 / 2 | 980 | 675 | 305 |
| EN379:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 2 | 2699 | 768 | 1931 |
| EN379:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 1 / 2 | 915 | 545 | 370 |
| EN379:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 2 | 2862 | 641 | 2220 |
| EN379:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 1 / 2 | 980 | 675 | 305 |
| EN379:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 2 | 2699 | 768 | 1931 |
| EN379:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 1 / 2 | 915 | 545 | 370 |
| EN379:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 2 | 2862 | 641 | 2220 |
| EN379:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 1 / 2 | 980 | 675 | 305 |
| EN379:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 2 | 2699 | 768 | 1931 |
| EN379:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 1 / 2 | 915 | 545 | 370 |
| EN379:0004/MINUTE/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN379:0004/MINUTE/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN379:0004/MINUTE/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN379:0004/MINUTE/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN379:0004/MINUTE/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN379:0004/MINUTE/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 / 0 | 641 | 0 | 641 |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/A | 2 / 0 | 675 | 0 | 675 |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 / 0 | 768 | 0 | 768 |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/A | 2 / 0 | 545 | 0 | 545 |
| EN380:0001/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| EN380:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 / 0 | 641 | 0 | 641 |
| EN380:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| EN380:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/A | 2 / 0 | 675 | 0 | 675 |
| EN380:0001/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| EN380:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 / 0 | 768 | 0 | 768 |
| EN380:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN380:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/A | 2 / 0 | 545 | 0 | 545 |
| EN380:0001/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| EN380:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 / 0 | 641 | 0 | 641 |
| EN380:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| EN380:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/A | 2 / 0 | 675 | 0 | 675 |
| EN380:0001/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| EN380:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 / 0 | 768 | 0 | 768 |
| EN380:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN380:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/A | 2 / 0 | 545 | 0 | 545 |
| EN380:0001/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| EN380:0001/MINUTE/SENSEX/AUTHORIZED10 | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN380:0001/MINUTE/SENSEX/AUTHORIZED10 | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN380:0001/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN380:0001/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN380:0001/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN380:0001/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN380:0001/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0001/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0001/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0001/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0001/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0001/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0001/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| EN380:0001/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| EN380:0001/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| EN380:0001/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| EN380:0001/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| EN380:0001/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| EN380:0001/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0001/SECOND/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0001/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0001/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0001/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0001/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 1 / 0 | 2862 | 0 | 2862 |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/A | 1 / 0 | 980 | 0 | 980 |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 1 / 0 | 2699 | 0 | 2699 |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/A | 1 / 0 | 915 | 0 | 915 |
| EN380:0002/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| EN380:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 1 / 0 | 2862 | 0 | 2862 |
| EN380:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| EN380:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/A | 1 / 0 | 980 | 0 | 980 |
| EN380:0002/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| EN380:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 1 / 0 | 2699 | 0 | 2699 |
| EN380:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN380:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/A | 1 / 0 | 915 | 0 | 915 |
| EN380:0002/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| EN380:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 1 / 0 | 2862 | 0 | 2862 |
| EN380:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| EN380:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/A | 1 / 0 | 980 | 0 | 980 |
| EN380:0002/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| EN380:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 1 / 0 | 2699 | 0 | 2699 |
| EN380:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN380:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/A | 1 / 0 | 915 | 0 | 915 |
| EN380:0002/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| EN380:0002/MINUTE/SENSEX/AUTHORIZED10 | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN380:0002/MINUTE/SENSEX/AUTHORIZED10 | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN380:0002/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN380:0002/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN380:0002/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN380:0002/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN380:0002/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0002/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0002/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0002/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0002/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0002/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0002/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| EN380:0002/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| EN380:0002/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| EN380:0002/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| EN380:0002/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| EN380:0002/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| EN380:0002/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0002/SECOND/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0002/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0002/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0002/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0002/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 / 0 | 641 | 0 | 641 |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/A | 2 / 0 | 675 | 0 | 675 |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 / 0 | 768 | 0 | 768 |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/A | 2 / 0 | 545 | 0 | 545 |
| EN380:0003/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| EN380:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 / 0 | 641 | 0 | 641 |
| EN380:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| EN380:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/A | 2 / 0 | 675 | 0 | 675 |
| EN380:0003/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| EN380:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 / 0 | 768 | 0 | 768 |
| EN380:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN380:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/A | 2 / 0 | 545 | 0 | 545 |
| EN380:0003/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| EN380:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 / 0 | 641 | 0 | 641 |
| EN380:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5555 | 5783 | -228 |
| EN380:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/A | 2 / 0 | 675 | 0 | 675 |
| EN380:0003/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 11 | 31808 | 31937 | -129 |
| EN380:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 / 0 | 768 | 0 | 768 |
| EN380:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8004 | 8199 | -195 |
| EN380:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/A | 2 / 0 | 545 | 0 | 545 |
| EN380:0003/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32916 | 32909 | 7 |
| EN380:0003/MINUTE/SENSEX/AUTHORIZED10 | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN380:0003/MINUTE/SENSEX/AUTHORIZED10 | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN380:0003/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN380:0003/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN380:0003/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN380:0003/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN380:0003/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0003/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0003/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0003/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0003/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0003/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0003/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| EN380:0003/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| EN380:0003/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| EN380:0003/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| EN380:0003/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1304 | 1268 | 35 |
| EN380:0003/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1226 | 1145 | 81 |
| EN380:0003/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0003/SECOND/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0003/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0003/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0003/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0003/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 1 / 0 | 2862 | 0 | 2862 |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/A | 1 / 0 | 980 | 0 | 980 |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 1 / 0 | 2699 | 0 | 2699 |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/A | 1 / 0 | 915 | 0 | 915 |
| EN380:0004/MINUTE/NIFTY/AUTHORIZED10 | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| EN380:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 1 / 0 | 2862 | 0 | 2862 |
| EN380:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 12 / 12 | 5783 | 5783 | 0 |
| EN380:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/A | 1 / 0 | 980 | 0 | 980 |
| EN380:0004/MINUTE/NIFTY/LEGACY | ordinary | N_LATE/PUT/P | 11 / 11 | 31937 | 31937 | 0 |
| EN380:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 1 / 0 | 2699 | 0 | 2699 |
| EN380:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 6 / 6 | 8199 | 8199 | 0 |
| EN380:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/A | 1 / 0 | 915 | 0 | 915 |
| EN380:0004/MINUTE/NIFTY/LEGACY | adverse | N_LATE/PUT/P | 8 / 8 | 32909 | 32909 | 0 |
| EN380:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 1 / 0 | 2862 | 0 | 2862 |
| EN380:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 12 / 12 | 5555 | 5783 | -228 |
| EN380:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/A | 1 / 0 | 980 | 0 | 980 |
| EN380:0004/MINUTE/NIFTY/PRIMARY | ordinary | N_LATE/PUT/P | 12 / 11 | 31808 | 31937 | -129 |
| EN380:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 1 / 0 | 2699 | 0 | 2699 |
| EN380:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 6 / 6 | 8004 | 8199 | -195 |
| EN380:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/A | 1 / 0 | 915 | 0 | 915 |
| EN380:0004/MINUTE/NIFTY/PRIMARY | adverse | N_LATE/PUT/P | 8 / 8 | 32916 | 32909 | 7 |
| EN380:0004/MINUTE/SENSEX/AUTHORIZED10 | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN380:0004/MINUTE/SENSEX/AUTHORIZED10 | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN380:0004/MINUTE/SENSEX/LEGACY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN380:0004/MINUTE/SENSEX/LEGACY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN380:0004/MINUTE/SENSEX/PRIMARY | ordinary | CROSS/CALL/P | 1 / 1 | -924 | -924 | 0 |
| EN380:0004/MINUTE/SENSEX/PRIMARY | adverse | CROSS/CALL/P | 1 / 1 | -968 | -968 | 0 |
| EN380:0004/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0004/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0004/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0004/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0004/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0004/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0004/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| EN380:0004/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| EN380:0004/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 1268 | 1268 | 0 |
| EN380:0004/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 1145 | 1145 | 0 |
| EN380:0004/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1304 | 1268 | 35 |
| EN380:0004/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1226 | 1145 | 81 |
| EN380:0004/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0004/SECOND/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0004/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0004/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0004/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0004/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0005/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0005/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0005/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0005/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0005/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0005/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0005/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 / 2 | 1003 | 1003 | 0 |
| EN380:0005/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| EN380:0005/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 / 2 | 880 | 880 | 0 |
| EN380:0005/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| EN380:0005/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 / 2 | 1003 | 1003 | 0 |
| EN380:0005/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| EN380:0005/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 / 2 | 880 | 880 | 0 |
| EN380:0005/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| EN380:0005/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 / 2 | 1003 | 1003 | 0 |
| EN380:0005/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| EN380:0005/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 / 2 | 880 | 880 | 0 |
| EN380:0005/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| EN380:0005/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0005/SECOND/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0005/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0005/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0005/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0005/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0006/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0006/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0006/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0006/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0006/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0006/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0006/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 / 2 | 1003 | 1003 | 0 |
| EN380:0006/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| EN380:0006/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 / 2 | 880 | 880 | 0 |
| EN380:0006/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| EN380:0006/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 / 2 | 1003 | 1003 | 0 |
| EN380:0006/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| EN380:0006/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 / 2 | 880 | 880 | 0 |
| EN380:0006/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| EN380:0006/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 / 2 | 1003 | 1003 | 0 |
| EN380:0006/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| EN380:0006/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 / 2 | 880 | 880 | 0 |
| EN380:0006/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| EN380:0006/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0006/SECOND/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0006/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0006/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0006/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0006/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0007/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0007/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0007/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0007/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0007/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0007/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0007/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 / 2 | 1003 | 1003 | 0 |
| EN380:0007/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| EN380:0007/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 / 2 | 880 | 880 | 0 |
| EN380:0007/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| EN380:0007/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 / 2 | 1003 | 1003 | 0 |
| EN380:0007/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| EN380:0007/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 / 2 | 880 | 880 | 0 |
| EN380:0007/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| EN380:0007/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 / 2 | 1003 | 1003 | 0 |
| EN380:0007/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1998 | 2310 | -312 |
| EN380:0007/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 / 2 | 880 | 880 | 0 |
| EN380:0007/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1913 | 2177 | -263 |
| EN380:0007/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0007/SECOND/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0007/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0007/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0007/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0007/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0008/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0008/SECOND/NIFTY_PARTIAL/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0008/SECOND/NIFTY_PARTIAL/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0008/SECOND/NIFTY_PARTIAL/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0008/SECOND/NIFTY_PARTIAL/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0008/SECOND/NIFTY_PARTIAL/PRIMARY | adverse | (no components) | - | - | - | 0 |
| EN380:0008/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/A | 2 / 2 | 1003 | 1003 | 0 |
| EN380:0008/SECOND/NIFTY/AUTHORIZED10 | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| EN380:0008/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/A | 2 / 2 | 880 | 880 | 0 |
| EN380:0008/SECOND/NIFTY/AUTHORIZED10 | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| EN380:0008/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/A | 2 / 2 | 1003 | 1003 | 0 |
| EN380:0008/SECOND/NIFTY/LEGACY | ordinary | N_LATE/CALL/P | 1 / 1 | 2310 | 2310 | 0 |
| EN380:0008/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/A | 2 / 2 | 880 | 880 | 0 |
| EN380:0008/SECOND/NIFTY/LEGACY | adverse | N_LATE/CALL/P | 1 / 1 | 2177 | 2177 | 0 |
| EN380:0008/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/A | 2 / 2 | 1003 | 1003 | 0 |
| EN380:0008/SECOND/NIFTY/PRIMARY | ordinary | N_LATE/CALL/P | 1 / 1 | 1998 | 2310 | -312 |
| EN380:0008/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/A | 2 / 2 | 880 | 880 | 0 |
| EN380:0008/SECOND/NIFTY/PRIMARY | adverse | N_LATE/CALL/P | 1 / 1 | 1913 | 2177 | -263 |
| EN380:0008/SECOND/SENSEX/AUTHORIZED10 | ordinary | (no components) | - | - | - | 0 |
| EN380:0008/SECOND/SENSEX/AUTHORIZED10 | adverse | (no components) | - | - | - | 0 |
| EN380:0008/SECOND/SENSEX/LEGACY | ordinary | (no components) | - | - | - | 0 |
| EN380:0008/SECOND/SENSEX/LEGACY | adverse | (no components) | - | - | - | 0 |
| EN380:0008/SECOND/SENSEX/PRIMARY | ordinary | (no components) | - | - | - | 0 |
| EN380:0008/SECOND/SENSEX/PRIMARY | adverse | (no components) | - | - | - | 0 |
