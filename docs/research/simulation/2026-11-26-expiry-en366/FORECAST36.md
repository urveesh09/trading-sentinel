# FORECAST36: model-family scores and the EN366 waterfall

> Scope: development evidence on fully exposed history only (minute nifty 2023-01-25..2026-10-27 (197 dates); minute sensex 2025-07-29..2026-10-08 (63 dates); second nifty 2026-11-03..2026-11-09 (2 dates); second nifty_partial 2026-10-27..2026-10-27 (1 dates); second sensex 2026-11-05..2026-11-12 (2 dates)); no row qualifies anything for live trading and no formal significance is claimed.
> Fees and charges are included in every rupee figure (whole rupees). Independent = each date a fresh 30,000 wallet; continuous = one chronological wallet under the named controller (PRIMARY unless stated).
> Scores are on the common calendar (each index from its 41st date), chronological fits, adverse training labels. Proper score = Brier when class probabilities were stored, else squared error of the expected net against the base prediction.
> FORECAST_USEFUL = proper score better than base on at least 60% of dates and positive top-quintile net under ordinary and adverse labels. Scores are labels of counterfactual engine outcomes, not fills.

## 1. Forecast scores by case and index

| Case|index | Pickle spec | Status | Coverage | Score kinds | Share of dates better than base | Score model / base | Log loss model / base | Top-quintile net ord / adv (mean of date means) | Dates with cushion | Pickle status counts | Index-move RMSE model / zero / unconditional (sigma) | EN369 tail hits; false-alarm net | FORECAST_USEFUL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CTL36:367:DIRECT:2/NIFTY | TWO:2:RIDGE:DIRECT | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.350 | 15070.9448 / 15001.9267 | - / - | -42 / -29 | 157 | READY:157 | 1.758 / 1.759 / 1.760 | - | - |
| CTL36:367:DIRECT:2/SENSEX | TWO:2:RIDGE:DIRECT | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.455 | 16678.2948 / 16518.2098 | - / - | -47 / -36 | 23 | READY:23 | 1.372 / 1.387 / 1.386 | - | - |
| CTL36:367:DIRECT:4/NIFTY | TWO:4:RIDGE:DIRECT | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.427 | 29978.7504 / 29874.5272 | - / - | -46 / -26 | 157 | READY:157 | 2.324 / 2.324 / 2.324 | - | - |
| CTL36:367:DIRECT:4/SENSEX | TWO:4:RIDGE:DIRECT | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.455 | 27014.2418 / 26891.4969 | - / - | -33 / -30 | 23 | READY:23 | 1.796 / 1.825 / 1.819 | - | - |
| CTL36:367:DIRECT:8/NIFTY | TWO:8:RIDGE:DIRECT | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.433 | 60757.1046 / 60556.9512 | - / - | -56 / -29 | 157 | READY:157 | 3.323 / 3.318 / 3.318 | - | - |
| CTL36:367:DIRECT:8/SENSEX | TWO:8:RIDGE:DIRECT | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.227 | 54720.9857 / 53798.5934 | - / - | -65 / -56 | 23 | READY:23 | 2.371 / 2.402 / 2.386 | - | - |
| CTL36:367:UNCONDITIONAL:2/NIFTY | TWO:2:RIDGE:UNCONDITIONAL | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.369 | 15119.1339 / 15001.9267 | - / - | -42 / -31 | 157 | READY:157 | 1.760 / 1.759 / 1.760 | - | - |
| CTL36:367:UNCONDITIONAL:2/SENSEX | TWO:2:RIDGE:UNCONDITIONAL | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.364 | 16565.5617 / 16518.2098 | - / - | -50 / -29 | 23 | READY:23 | 1.386 / 1.387 / 1.386 | - | - |
| CTL36:367:UNCONDITIONAL:4/NIFTY | TWO:4:RIDGE:UNCONDITIONAL | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.382 | 29963.1375 / 29874.5272 | - / - | -44 / -29 | 157 | READY:157 | 2.324 / 2.324 / 2.324 | - | - |
| CTL36:367:UNCONDITIONAL:4/SENSEX | TWO:4:RIDGE:UNCONDITIONAL | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.227 | 27099.5305 / 26891.4969 | - / - | -60 / -34 | 23 | READY:23 | 1.819 / 1.825 / 1.819 | - | - |
| CTL36:367:UNCONDITIONAL:8/NIFTY | TWO:8:RIDGE:UNCONDITIONAL | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.414 | 60695.1617 / 60556.9512 | - / - | -54 / -31 | 157 | READY:157 | 3.318 / 3.318 / 3.318 | - | - |
| CTL36:367:UNCONDITIONAL:8/SENSEX | TWO:8:RIDGE:UNCONDITIONAL | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.364 | 54192.1083 / 53798.5934 | - / - | -60 / -47 | 23 | READY:23 | 2.386 / 2.402 / 2.386 | - | - |
| CTL36:367:VELOCITY:2/NIFTY | VEL:2 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.013 | 39353.9037 / 15001.9267 | - / - | -52 / -36 | 157 | READY:157 | - | - | - |
| CTL36:367:VELOCITY:2/SENSEX | VEL:2 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.000 | 34994.0527 / 16518.2098 | - / - | -41 / -32 | 23 | READY:23 | - | - | - |
| CTL36:367:VELOCITY:4/NIFTY | VEL:4 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.000 | 118985.2144 / 29874.5272 | - / - | -47 / -28 | 157 | READY:157 | - | - | - |
| CTL36:367:VELOCITY:4/SENSEX | VEL:4 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.000 | 99506.7285 / 26891.4969 | - / - | -57 / -44 | 23 | READY:23 | - | - | - |
| CTL36:367:VELOCITY:8/NIFTY | VEL:8 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.000 | 414255.1734 / 60556.9512 | - / - | -66 / -36 | 157 | READY:157 | - | - | - |
| CTL36:367:VELOCITY:8/SENSEX | VEL:8 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.000 | 343862.4191 / 53798.5934 | - / - | -80 / -50 | 23 | READY:23 | - | - | - |
| CTL36:367:ZERO:2/NIFTY | TWO:2:RIDGE:ZERO | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.427 | 15031.0255 / 15001.9267 | - / - | -39 / -28 | 157 | READY:157 | 1.759 / 1.759 / 1.760 | - | - |
| CTL36:367:ZERO:2/SENSEX | TWO:2:RIDGE:ZERO | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.591 | 16514.8383 / 16518.2098 | - / - | -25 / -14 | 23 | READY:23 | 1.387 / 1.387 / 1.386 | - | - |
| CTL36:367:ZERO:4/NIFTY | TWO:4:RIDGE:ZERO | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.433 | 29908.1820 / 29874.5272 | - / - | -49 / -31 | 157 | READY:157 | 2.324 / 2.324 / 2.324 | - | - |
| CTL36:367:ZERO:4/SENSEX | TWO:4:RIDGE:ZERO | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.682 | 26866.6426 / 26891.4969 | - / - | -38 / -36 | 23 | READY:23 | 1.825 / 1.825 / 1.819 | - | - |
| CTL36:367:ZERO:8/NIFTY | TWO:8:RIDGE:ZERO | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.446 | 60581.8743 / 60556.9512 | - / - | -55 / -28 | 157 | READY:157 | 3.318 / 3.318 / 3.318 | - | - |
| CTL36:367:ZERO:8/SENSEX | TWO:8:RIDGE:ZERO | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.500 | 53878.9618 / 53798.5934 | - / - | -34 / -31 | 23 | READY:23 | 2.402 / 2.402 / 2.386 | - | - |
| CTL36:368:BASERATE/NIFTY | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:368:BASERATE/SENSEX | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:368:CASH/NIFTY | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:368:CASH/SENSEX | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:368:FIXED_CALL/NIFTY | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:368:FIXED_CALL/SENSEX | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:368:RANDOM_SIDE/NIFTY | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:368:RANDOM_SIDE/SENSEX | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:368:UNCUSHIONED:0001/NIFTY | VAL:B4_025_020 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.497 | 19329.6657 / 19323.3998 | - / - | -49 / -28 | 157 | READY:157 | - | - | - |
| CTL36:368:UNCUSHIONED:0001/SENSEX | VAL:B4_025_020 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.455 | 25215.7238 / 25116.1223 | - / - | -48 / -41 | 23 | READY:23 | - | - | - |
| CTL36:368:UNCUSHIONED:0002/NIFTY | VAL:B4_050_025 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.471 | 23275.5896 / 23251.6396 | - / - | -49 / -31 | 157 | READY:157 | - | - | - |
| CTL36:368:UNCUSHIONED:0002/SENSEX | VAL:B4_050_025 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.500 | 29020.8640 / 28854.5172 | - / - | -51 / -36 | 23 | READY:23 | - | - | - |
| CTL36:368:UNCUSHIONED:0003/NIFTY | VAL:B8_025_020 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.459 | 25473.9764 / 25420.4476 | - / - | -54 / -33 | 157 | READY:157 | - | - | - |
| CTL36:368:UNCUSHIONED:0003/SENSEX | VAL:B8_025_020 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.455 | 31721.7797 / 31572.7189 | - / - | -34 / -38 | 23 | READY:23 | - | - | - |
| CTL36:368:UNCUSHIONED:0004/NIFTY | VAL:B8_050_025 | OK | 157 / 157 dates, 8278 actions | BRIER:157 | 0.592 | 0.5517 / 0.5567 | 0.9906 / 1.0268 | -54 / -29 | 157 | READY:157 | - | - | - |
| CTL36:368:UNCUSHIONED:0004/SENSEX | VAL:B8_050_025 | OK | 22 / 23 dates, 1440 actions | BRIER:22 | 0.636 | 0.6072 / 0.6108 | 1.0932 / 1.1306 | -53 / -48 | 23 | READY:23 | - | - | - |
| CTL36:368:UNCUSHIONED:0005/NIFTY | VAL:B12_025_020 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.427 | 27164.6925 / 27106.4884 | - / - | -60 / -35 | 157 | READY:157 | - | - | - |
| CTL36:368:UNCUSHIONED:0005/SENSEX | VAL:B12_025_020 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.364 | 34947.0869 / 34567.9498 | - / - | -43 / -41 | 23 | READY:23 | - | - | - |
| CTL36:368:UNCUSHIONED:0006/NIFTY | VAL:B12_050_025 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.535 | 43848.4248 / 43886.1972 | - / - | -59 / -28 | 157 | READY:157 | - | - | - |
| CTL36:368:UNCUSHIONED:0006/SENSEX | VAL:B12_050_025 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.273 | 48971.3181 / 48240.6262 | - / - | -50 / -46 | 23 | READY:23 | - | - | - |
| CTL36:369:UNCONDITIONAL:0001/NIFTY | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:UNCONDITIONAL:0001/SENSEX | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:UNCONDITIONAL:0002/NIFTY | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:UNCONDITIONAL:0002/SENSEX | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:UNCONDITIONAL:0003/NIFTY | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:UNCONDITIONAL:0003/SENSEX | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:UNCONDITIONAL:0004/NIFTY | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:UNCONDITIONAL:0004/SENSEX | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:UNCONDITIONAL:0005/NIFTY | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:UNCONDITIONAL:0005/SENSEX | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:UNCONDITIONAL:0006/NIFTY | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:UNCONDITIONAL:0006/SENSEX | - | NOT_AVAILABLE | NO_LEARNED_MODEL | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:V0EXIT:0001/NIFTY | VAL:T8_100 | OK | 147 / 157 dates, 7831 actions | SQERR:147 | 0.605 | 38931.9761 / 39224.1412 | - / - | -53 / -27 | 147 | READY:147,TAIL_SUPPORT:10 | - | 20/113; false-alarm net ord -82 adv -44 | - |
| CTL36:369:V0EXIT:0001/SENSEX | VAL:T8_100 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.409 | 47095.8954 / 47030.7821 | - / - | -40 / -44 | 23 | READY:23 | - | 1/21; false-alarm net ord -79 adv -62 | - |
| CTL36:369:V0EXIT:0002/NIFTY | VAL:T8_200 | NO_SCORED_DATES | - | - | - | - | - | - | - | - | - | - | - |
| CTL36:369:V0EXIT:0002/SENSEX | VAL:T8_200 | OK | 12 / 23 dates, 664 actions | SQERR:12 | 0.500 | 22487.2691 / 23177.5312 | - / - | -18 / -39 | 13 | READY:13,TAIL_SUPPORT:10 | - | 0/0; false-alarm net ord -41 adv -44 | - |
| CTL36:369:V0EXIT:0003/NIFTY | VAL:T12_100 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.599 | 49638.8901 / 49839.5813 | - / - | -59 / -28 | 157 | READY:157 | - | 35/187; false-alarm net ord -98 adv -54 | - |
| CTL36:369:V0EXIT:0003/SENSEX | VAL:T12_100 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.409 | 55690.7600 / 55593.2080 | - / - | -37 / -47 | 23 | READY:23 | - | 2/29; false-alarm net ord -101 adv -66 | - |
| CTL36:369:V0EXIT:0004/NIFTY | VAL:T12_200 | OK | 116 / 157 dates, 6228 actions | SQERR:116 | 0.750 | 63837.8288 / 65365.1125 | - / - | -52 / -22 | 116 | READY:116,TAIL_SUPPORT:41 | - | 6/37; false-alarm net ord -80 adv -43 | - |
| CTL36:369:V0EXIT:0004/SENSEX | VAL:T12_200 | OK | 21 / 23 dates, 1361 actions | SQERR:21 | 0.810 | 51887.7372 / 54486.0586 | - / - | -37 / -50 | 22 | READY:22,TAIL_SUPPORT:1 | - | 1/6; false-alarm net ord -93 adv -68 | - |
| CTL36:369:V0EXIT:0005/NIFTY | VAL:T20_100 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.592 | 61483.6547 / 61734.3309 | - / - | -61 / -29 | 157 | READY:157 | - | 45/271; false-alarm net ord -110 adv -59 | - |
| CTL36:369:V0EXIT:0005/SENSEX | VAL:T20_100 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.455 | 68925.3811 / 69160.7920 | - / - | -64 / -62 | 23 | READY:23 | - | 5/45; false-alarm net ord -142 adv -83 | - |
| CTL36:369:V0EXIT:0006/NIFTY | VAL:T20_200 | OK | 144 / 157 dates, 7661 actions | SQERR:144 | 0.715 | 90624.8553 / 92412.9242 | - / - | -53 / -27 | 144 | READY:144,TAIL_SUPPORT:13 | - | 15/94; false-alarm net ord -94 adv -52 | - |
| CTL36:369:V0EXIT:0006/SENSEX | VAL:T20_200 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.773 | 73583.9690 / 77314.6158 | - / - | -58 / -60 | 23 | READY:23 | - | 1/9; false-alarm net ord -131 adv -82 | - |
| CTL36:370:COMMON:10_2/NIFTY | CROSS:10_2:COMMON | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.535 | 34549.6237 / 34557.0734 | - / - | -56 / -31 | 157 | READY:157 | - | - | - |
| CTL36:370:COMMON:10_2/SENSEX | CROSS:10_2:COMMON | OK | 22 / 23 dates, 1408 actions | SQERR:22 | 0.364 | 42175.1472 / 41763.3968 | - / - | -27 / -39 | 23 | READY:23 | - | - | - |
| CTL36:370:COMMON:10_3/NIFTY | CROSS:10_3:COMMON | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.535 | 34549.6237 / 34557.0734 | - / - | -56 / -31 | 157 | READY:157 | - | - | - |
| CTL36:370:COMMON:10_3/SENSEX | CROSS:10_3:COMMON | OK | 22 / 23 dates, 1408 actions | SQERR:22 | 0.364 | 42175.1472 / 41763.3968 | - / - | -27 / -39 | 23 | READY:23 | - | - | - |
| CTL36:370:COMMON:5_2/NIFTY | CROSS:5_2:COMMON | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.541 | 34481.1644 / 34557.0734 | - / - | -55 / -29 | 157 | READY:157 | - | - | - |
| CTL36:370:COMMON:5_2/SENSEX | CROSS:5_2:COMMON | OK | 22 / 23 dates, 1409 actions | SQERR:22 | 0.409 | 42129.8216 / 41728.2111 | - / - | -42 / -44 | 23 | READY:23 | - | - | - |
| CTL36:370:COMMON:5_3/NIFTY | CROSS:5_3:COMMON | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.541 | 34481.1644 / 34557.0734 | - / - | -55 / -29 | 157 | READY:157 | - | - | - |
| CTL36:370:COMMON:5_3/SENSEX | CROSS:5_3:COMMON | OK | 22 / 23 dates, 1409 actions | SQERR:22 | 0.409 | 42129.8216 / 41728.2111 | - / - | -42 / -44 | 23 | READY:23 | - | - | - |
| CTL36:370:OWN:10_2/NIFTY | CROSS:10_2:OWN | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.490 | 34590.6041 / 34557.0734 | - / - | -55 / -31 | 157 | READY:157 | - | - | - |
| CTL36:370:OWN:10_2/SENSEX | CROSS:10_2:OWN | OK | 22 / 23 dates, 1408 actions | SQERR:22 | 0.364 | 42130.4660 / 41763.3968 | - / - | -54 / -48 | 23 | READY:23 | - | - | - |
| CTL36:370:OWN:10_3/NIFTY | CROSS:10_3:OWN | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.490 | 34590.6041 / 34557.0734 | - / - | -55 / -31 | 157 | READY:157 | - | - | - |
| CTL36:370:OWN:10_3/SENSEX | CROSS:10_3:OWN | OK | 22 / 23 dates, 1408 actions | SQERR:22 | 0.364 | 42130.4660 / 41763.3968 | - / - | -54 / -48 | 23 | READY:23 | - | - | - |
| CTL36:370:OWN:5_2/NIFTY | CROSS:5_2:OWN | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.497 | 34548.9339 / 34557.0734 | - / - | -56 / -33 | 157 | READY:157 | - | - | - |
| CTL36:370:OWN:5_2/SENSEX | CROSS:5_2:OWN | OK | 22 / 23 dates, 1409 actions | SQERR:22 | 0.318 | 42102.0007 / 41728.2111 | - / - | -40 / -44 | 23 | READY:23 | - | - | - |
| CTL36:370:OWN:5_3/NIFTY | CROSS:5_3:OWN | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.497 | 34548.9339 / 34557.0734 | - / - | -56 / -33 | 157 | READY:157 | - | - | - |
| CTL36:370:OWN:5_3/SENSEX | CROSS:5_3:OWN | OK | 22 / 23 dates, 1409 actions | SQERR:22 | 0.318 | 42102.0007 / 41728.2111 | - / - | -40 / -44 | 23 | READY:23 | - | - | - |
| CTL36:370:SHUFFLED:10_2/NIFTY | CROSS:10_2:SHUFFLED | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.484 | 34603.3790 / 34557.0734 | - / - | -55 / -31 | 157 | READY:157 | - | - | - |
| CTL36:370:SHUFFLED:10_2/SENSEX | CROSS:10_2:SHUFFLED | OK | 22 / 23 dates, 1408 actions | SQERR:22 | 0.318 | 42200.8542 / 41763.3968 | - / - | -51 / -45 | 23 | READY:23 | - | - | - |
| CTL36:370:SHUFFLED:10_3/NIFTY | CROSS:10_3:SHUFFLED | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.465 | 34581.2276 / 34557.0734 | - / - | -55 / -32 | 157 | READY:157 | - | - | - |
| CTL36:370:SHUFFLED:10_3/SENSEX | CROSS:10_3:SHUFFLED | OK | 22 / 23 dates, 1408 actions | SQERR:22 | 0.318 | 42191.1315 / 41763.3968 | - / - | -50 / -44 | 23 | READY:23 | - | - | - |
| CTL36:370:SHUFFLED:5_2/NIFTY | CROSS:5_2:SHUFFLED | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.497 | 34601.3192 / 34557.0734 | - / - | -55 / -32 | 157 | READY:157 | - | - | - |
| CTL36:370:SHUFFLED:5_2/SENSEX | CROSS:5_2:SHUFFLED | OK | 22 / 23 dates, 1409 actions | SQERR:22 | 0.364 | 42221.5485 / 41728.2111 | - / - | -53 / -47 | 23 | READY:23 | - | - | - |
| CTL36:370:SHUFFLED:5_3/NIFTY | CROSS:5_3:SHUFFLED | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.497 | 34578.5624 / 34557.0734 | - / - | -55 / -31 | 157 | READY:157 | - | - | - |
| CTL36:370:SHUFFLED:5_3/SENSEX | CROSS:5_3:SHUFFLED | OK | 22 / 23 dates, 1409 actions | SQERR:22 | 0.364 | 42228.8081 / 41728.2111 | - / - | -67 / -57 | 23 | READY:23 | - | - | - |
| CTL36:370:V0SAME:10_2/NIFTY | CROSS:10_2:V0SAME | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.503 | 34560.6723 / 34557.0734 | - / - | -55 / -30 | 157 | READY:157 | - | - | - |
| CTL36:370:V0SAME:10_2/SENSEX | CROSS:10_2:V0SAME | OK | 22 / 23 dates, 1408 actions | SQERR:22 | 0.318 | 42171.9536 / 41763.3968 | - / - | -58 / -51 | 23 | READY:23 | - | - | - |
| CTL36:370:V0SAME:10_3/NIFTY | CROSS:10_3:V0SAME | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.503 | 34560.6723 / 34557.0734 | - / - | -55 / -30 | 157 | READY:157 | - | - | - |
| CTL36:370:V0SAME:10_3/SENSEX | CROSS:10_3:V0SAME | OK | 22 / 23 dates, 1408 actions | SQERR:22 | 0.318 | 42171.9536 / 41763.3968 | - / - | -58 / -51 | 23 | READY:23 | - | - | - |
| CTL36:370:V0SAME:5_2/NIFTY | CROSS:5_2:V0SAME | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.503 | 34560.6723 / 34557.0734 | - / - | -55 / -30 | 157 | READY:157 | - | - | - |
| CTL36:370:V0SAME:5_2/SENSEX | CROSS:5_2:V0SAME | OK | 22 / 23 dates, 1409 actions | SQERR:22 | 0.318 | 42108.0993 / 41728.2111 | - / - | -58 / -51 | 23 | READY:23 | - | - | - |
| CTL36:370:V0SAME:5_3/NIFTY | CROSS:5_3:V0SAME | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.503 | 34560.6723 / 34557.0734 | - / - | -55 / -30 | 157 | READY:157 | - | - | - |
| CTL36:370:V0SAME:5_3/SENSEX | CROSS:5_3:V0SAME | OK | 22 / 23 dates, 1409 actions | SQERR:22 | 0.318 | 42108.0993 / 41728.2111 | - / - | -58 / -51 | 23 | READY:23 | - | - | - |
| CTL36:371:CONT_EXPERT:20/NIFTY | PERS:20:0.0:CONT_EXPERT | OK | 157 / 157 dates, 4293 actions | SQERR:157 | 0.248 | 38606.6911 / 37186.6451 | - / - | -47 / -29 | 157 | READY:157 | - | - | - |
| CTL36:371:CONT_EXPERT:20/SENSEX | PERS:20:0.0:CONT_EXPERT | OK | 22 / 23 dates, 720 actions | SQERR:22 | 0.273 | 43679.8641 / 42693.7778 | - / - | -56 / -53 | 23 | READY:23 | - | - | - |
| CTL36:371:CONT_EXPERT:40/NIFTY | PERS:40:0.0:CONT_EXPERT | OK | 157 / 157 dates, 4293 actions | SQERR:157 | 0.248 | 38606.6911 / 37186.6451 | - / - | -47 / -29 | 157 | READY:157 | - | - | - |
| CTL36:371:CONT_EXPERT:40/SENSEX | PERS:40:0.0:CONT_EXPERT | OK | 22 / 23 dates, 720 actions | SQERR:22 | 0.273 | 43679.8641 / 42693.7778 | - / - | -56 / -53 | 23 | READY:23 | - | - | - |
| CTL36:371:REV_EXPERT:20/NIFTY | PERS:20:0.0:REV_EXPERT | OK | 157 / 157 dates, 3950 actions | SQERR:157 | 0.325 | 31382.8267 / 30667.3512 | - / - | -48 / -29 | 157 | READY:157 | - | - | - |
| CTL36:371:REV_EXPERT:20/SENSEX | PERS:20:0.0:REV_EXPERT | OK | 22 / 23 dates, 720 actions | SQERR:22 | 0.364 | 41661.2760 / 41169.6804 | - / - | -41 / -19 | 23 | READY:23 | - | - | - |
| CTL36:371:REV_EXPERT:40/NIFTY | PERS:40:0.0:REV_EXPERT | OK | 157 / 157 dates, 3950 actions | SQERR:157 | 0.325 | 31382.8267 / 30667.3512 | - / - | -48 / -29 | 157 | READY:157 | - | - | - |
| CTL36:371:REV_EXPERT:40/SENSEX | PERS:40:0.0:REV_EXPERT | OK | 22 / 23 dates, 720 actions | SQERR:22 | 0.364 | 41661.2760 / 41169.6804 | - / - | -41 / -19 | 23 | READY:23 | - | - | - |
| CTL36:371:SHUFFLED:0001/NIFTY | PERS:20:0.0:SHUFFLED | OK | 157 / 157 dates, 4046 actions | SQERR:157 | 0.369 | 32554.8460 / 32356.8991 | - / - | -54 / -34 | 157 | READY:157 | - | - | - |
| CTL36:371:SHUFFLED:0001/SENSEX | PERS:20:0.0:SHUFFLED | OK | 22 / 23 dates, 720 actions | SQERR:22 | 0.091 | 43639.1208 / 42660.0263 | - / - | -67 / -43 | 23 | READY:23 | - | - | - |
| CTL36:371:SHUFFLED:0002/NIFTY | PERS:20:0.15:SHUFFLED | OK | 25 / 157 dates, 397 actions | SQERR:25 | 0.520 | 42438.9232 / 43351.1851 | - / - | -28 / -24 | 8 | READY:157 | - | - | - |
| CTL36:371:SHUFFLED:0002/SENSEX | PERS:20:0.15:SHUFFLED | OK | 2 / 23 dates, 51 actions | SQERR:2 | 0.000 | 42355.1078 / 40960.0401 | - / - | -158 / -30 | 0 | READY:23 | - | - | - |
| CTL36:371:SHUFFLED:0003/NIFTY | PERS:40:0.0:SHUFFLED | OK | 157 / 157 dates, 4008 actions | SQERR:157 | 0.420 | 32557.8819 / 32415.8652 | - / - | -53 / -29 | 157 | READY:157 | - | - | - |
| CTL36:371:SHUFFLED:0003/SENSEX | PERS:40:0.0:SHUFFLED | OK | 22 / 23 dates, 719 actions | SQERR:22 | 0.182 | 41746.4296 / 41032.9199 | - / - | -55 / -43 | 23 | READY:23 | - | - | - |
| CTL36:371:SHUFFLED:0004/NIFTY | PERS:40:0.15:SHUFFLED | OK | 5 / 157 dates, 90 actions | SQERR:5 | 0.200 | 39493.3361 / 38007.5922 | - / - | -28 / -18 | 0 | READY:157 | - | - | - |
| CTL36:371:SHUFFLED:0004/SENSEX | PERS:40:0.15:SHUFFLED | OK | 5 / 23 dates, 121 actions | SQERR:5 | 0.000 | 85800.4549 / 84156.1504 | - / - | -40 / -25 | 3 | READY:23 | - | - | - |
| CTL36:373:NEAR_ONLY:2500/NIFTY | POOL2500 | OK | 154 / 157 dates, 5497 actions | SQERR:154 | 0.565 | 115757.9809 / 116234.9033 | - / - | -77 / -61 | 157 | READY:157 | - | - | - |
| CTL36:373:NEAR_ONLY:2500/SENSEX | POOL2500 | OK | 22 / 23 dates, 1409 actions | SQERR:22 | 0.591 | 93635.2903 / 93829.9421 | - / - | -88 / -47 | 23 | READY:23 | - | - | - |
| CTL36:373:NEAR_ONLY:5000/NIFTY | POOL5000 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.535 | 139375.1542 / 139541.5154 | - / - | -69 / -60 | 157 | READY:157 | - | - | - |
| CTL36:373:NEAR_ONLY:5000/SENSEX | POOL5000 | OK | 22 / 23 dates, 1427 actions | SQERR:22 | 0.591 | 94429.5358 / 94488.4496 | - / - | -82 / -46 | 23 | READY:23 | - | - | - |
| CTL36:373:ONE_LOT:0001/NIFTY | POOL2500 | OK | 157 / 157 dates, 13805 actions | SQERR:157 | 0.554 | 66804.9728 / 66929.8736 | - / - | -55 / -35 | 157 | READY:157 | - | - | - |
| CTL36:373:ONE_LOT:0001/SENSEX | POOL2500 | OK | 22 / 23 dates, 2990 actions | SQERR:22 | 0.500 | 68237.9421 / 68168.3369 | - / - | -62 / -47 | 23 | READY:23 | - | - | - |
| CTL36:373:ONE_LOT:0002/NIFTY | POOL5000 | OK | 157 / 157 dates, 17690 actions | SQERR:157 | 0.510 | 105127.2299 / 105059.4888 | - / - | -50 / -35 | 157 | READY:157 | - | - | - |
| CTL36:373:ONE_LOT:0002/SENSEX | POOL5000 | OK | 22 / 23 dates, 3348 actions | SQERR:22 | 0.591 | 78878.6257 / 78821.3951 | - / - | -70 / -45 | 23 | READY:23 | - | - | - |
| CTL36:373:ONE_LOT:0003/NIFTY | POOL2500 | OK | 157 / 157 dates, 13805 actions | SQERR:157 | 0.554 | 66804.9728 / 66929.8736 | - / - | -55 / -35 | 157 | READY:157 | - | - | - |
| CTL36:373:ONE_LOT:0003/SENSEX | POOL2500 | OK | 22 / 23 dates, 2990 actions | SQERR:22 | 0.500 | 68237.9421 / 68168.3369 | - / - | -62 / -47 | 23 | READY:23 | - | - | - |
| CTL36:373:ONE_LOT:0004/NIFTY | POOL5000 | OK | 157 / 157 dates, 17690 actions | SQERR:157 | 0.510 | 105127.2299 / 105059.4888 | - / - | -50 / -35 | 157 | READY:157 | - | - | - |
| CTL36:373:ONE_LOT:0004/SENSEX | POOL5000 | OK | 22 / 23 dates, 3348 actions | SQERR:22 | 0.591 | 78878.6257 / 78821.3951 | - / - | -70 / -45 | 23 | READY:23 | - | - | - |
| CTL36:373:ORIG_ONLY:2500/NIFTY | POOL2500 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.459 | 34608.9371 / 34499.3592 | - / - | -49 / -28 | 157 | READY:157 | - | - | - |
| CTL36:373:ORIG_ONLY:2500/SENSEX | POOL2500 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.318 | 42663.1851 / 42085.9782 | - / - | -46 / -40 | 23 | READY:23 | - | - | - |
| CTL36:373:ORIG_ONLY:5000/NIFTY | POOL5000 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.414 | 34801.2404 / 34494.3392 | - / - | -45 / -26 | 157 | READY:157 | - | - | - |
| CTL36:373:ORIG_ONLY:5000/SENSEX | POOL5000 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.318 | 42707.8675 / 42080.6547 | - / - | -62 / -39 | 23 | READY:23 | - | - | - |
| EN367:0001/NIFTY | TWO:2:RIDGE | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.382 | 15094.4441 / 15001.9267 | - / - | -40 / -29 | 157 | READY:157 | 1.758 / 1.759 / 1.760 | - | False |
| EN367:0001/SENSEX | TWO:2:RIDGE | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.591 | 16503.1286 / 16518.2098 | - / - | -30 / -30 | 23 | READY:23 | 1.372 / 1.387 / 1.386 | - | False |
| EN367:0002/NIFTY | TWO:2:HUBER | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.389 | 15100.5215 / 15001.9267 | - / - | -39 / -28 | 157 | READY:157 | 1.757 / 1.759 / 1.760 | - | False |
| EN367:0002/SENSEX | TWO:2:HUBER | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.545 | 16507.8182 / 16518.2098 | - / - | -25 / -24 | 23 | READY:23 | 1.370 / 1.387 / 1.386 | - | False |
| EN367:0003/NIFTY | TWO:4:RIDGE | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.382 | 30002.6470 / 29874.5272 | - / - | -44 / -28 | 157 | READY:157 | 2.324 / 2.324 / 2.324 | - | False |
| EN367:0003/SENSEX | TWO:4:RIDGE | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.455 | 26899.3465 / 26891.4969 | - / - | -22 / -29 | 23 | READY:23 | 1.796 / 1.825 / 1.819 | - | False |
| EN367:0004/NIFTY | TWO:4:HUBER | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.382 | 29976.0902 / 29874.5272 | - / - | -45 / -28 | 157 | READY:157 | 2.324 / 2.324 / 2.324 | - | False |
| EN367:0004/SENSEX | TWO:4:HUBER | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.409 | 26939.4561 / 26891.4969 | - / - | -28 / -32 | 23 | READY:23 | 1.796 / 1.825 / 1.819 | - | False |
| EN367:0005/NIFTY | TWO:8:RIDGE | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.420 | 60714.1456 / 60556.9512 | - / - | -44 / -25 | 157 | READY:157 | 3.323 / 3.318 / 3.318 | - | False |
| EN367:0005/SENSEX | TWO:8:RIDGE | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.409 | 53660.3471 / 53798.5934 | - / - | -12 / -30 | 23 | READY:23 | 2.371 / 2.402 / 2.386 | - | False |
| EN367:0006/NIFTY | TWO:8:HUBER | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.376 | 60734.5214 / 60556.9512 | - / - | -49 / -28 | 157 | READY:157 | 3.322 / 3.318 / 3.318 | - | False |
| EN367:0006/SENSEX | TWO:8:HUBER | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.409 | 53882.7591 / 53798.5934 | - / - | -10 / -28 | 23 | READY:23 | 2.364 / 2.402 / 2.386 | - | False |
| EN368:0001/NIFTY | VAL:B4_025_020 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.497 | 19329.6657 / 19323.3998 | - / - | -49 / -28 | 157 | READY:157 | - | - | False |
| EN368:0001/SENSEX | VAL:B4_025_020 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.455 | 25215.7238 / 25116.1223 | - / - | -48 / -41 | 23 | READY:23 | - | - | False |
| EN368:0002/NIFTY | VAL:B4_050_025 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.471 | 23275.5896 / 23251.6396 | - / - | -49 / -31 | 157 | READY:157 | - | - | False |
| EN368:0002/SENSEX | VAL:B4_050_025 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.500 | 29020.8640 / 28854.5172 | - / - | -51 / -36 | 23 | READY:23 | - | - | False |
| EN368:0003/NIFTY | VAL:B8_025_020 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.459 | 25473.9764 / 25420.4476 | - / - | -54 / -33 | 157 | READY:157 | - | - | False |
| EN368:0003/SENSEX | VAL:B8_025_020 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.455 | 31721.7797 / 31572.7189 | - / - | -34 / -38 | 23 | READY:23 | - | - | False |
| EN368:0004/NIFTY | VAL:B8_050_025 | OK | 157 / 157 dates, 8278 actions | BRIER:157 | 0.592 | 0.5517 / 0.5567 | 0.9906 / 1.0268 | -54 / -29 | 157 | READY:157 | - | - | False |
| EN368:0004/SENSEX | VAL:B8_050_025 | OK | 22 / 23 dates, 1440 actions | BRIER:22 | 0.636 | 0.6072 / 0.6108 | 1.0932 / 1.1306 | -53 / -48 | 23 | READY:23 | - | - | False |
| EN368:0005/NIFTY | VAL:B12_025_020 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.427 | 27164.6925 / 27106.4884 | - / - | -60 / -35 | 157 | READY:157 | - | - | False |
| EN368:0005/SENSEX | VAL:B12_025_020 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.364 | 34947.0869 / 34567.9498 | - / - | -43 / -41 | 23 | READY:23 | - | - | False |
| EN368:0006/NIFTY | VAL:B12_050_025 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.535 | 43848.4248 / 43886.1972 | - / - | -59 / -28 | 157 | READY:157 | - | - | False |
| EN368:0006/SENSEX | VAL:B12_050_025 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.273 | 48971.3181 / 48240.6262 | - / - | -50 / -46 | 23 | READY:23 | - | - | False |
| EN369:0001/NIFTY | VAL:T8_100 | OK | 147 / 157 dates, 7831 actions | SQERR:147 | 0.605 | 38931.9761 / 39224.1412 | - / - | -53 / -27 | 147 | READY:147,TAIL_SUPPORT:10 | - | 20/113; false-alarm net ord -82 adv -44 | False |
| EN369:0001/SENSEX | VAL:T8_100 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.409 | 47095.8954 / 47030.7821 | - / - | -40 / -44 | 23 | READY:23 | - | 1/21; false-alarm net ord -79 adv -62 | False |
| EN369:0002/NIFTY | VAL:T8_200 | NO_SCORED_DATES | - | - | - | - | - | - | - | - | - | - | - |
| EN369:0002/SENSEX | VAL:T8_200 | OK | 12 / 23 dates, 664 actions | SQERR:12 | 0.500 | 22487.2691 / 23177.5312 | - / - | -18 / -39 | 13 | READY:13,TAIL_SUPPORT:10 | - | 0/0; false-alarm net ord -41 adv -44 | False |
| EN369:0003/NIFTY | VAL:T12_100 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.599 | 49638.8901 / 49839.5813 | - / - | -59 / -28 | 157 | READY:157 | - | 35/187; false-alarm net ord -98 adv -54 | False |
| EN369:0003/SENSEX | VAL:T12_100 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.409 | 55690.7600 / 55593.2080 | - / - | -37 / -47 | 23 | READY:23 | - | 2/29; false-alarm net ord -101 adv -66 | False |
| EN369:0004/NIFTY | VAL:T12_200 | OK | 116 / 157 dates, 6228 actions | SQERR:116 | 0.750 | 63837.8288 / 65365.1125 | - / - | -52 / -22 | 116 | READY:116,TAIL_SUPPORT:41 | - | 6/37; false-alarm net ord -80 adv -43 | False |
| EN369:0004/SENSEX | VAL:T12_200 | OK | 21 / 23 dates, 1361 actions | SQERR:21 | 0.810 | 51887.7372 / 54486.0586 | - / - | -37 / -50 | 22 | READY:22,TAIL_SUPPORT:1 | - | 1/6; false-alarm net ord -93 adv -68 | False |
| EN369:0005/NIFTY | VAL:T20_100 | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.592 | 61483.6547 / 61734.3309 | - / - | -61 / -29 | 157 | READY:157 | - | 45/271; false-alarm net ord -110 adv -59 | False |
| EN369:0005/SENSEX | VAL:T20_100 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.455 | 68925.3811 / 69160.7920 | - / - | -64 / -62 | 23 | READY:23 | - | 5/45; false-alarm net ord -142 adv -83 | False |
| EN369:0006/NIFTY | VAL:T20_200 | OK | 144 / 157 dates, 7661 actions | SQERR:144 | 0.715 | 90624.8553 / 92412.9242 | - / - | -53 / -27 | 144 | READY:144,TAIL_SUPPORT:13 | - | 15/94; false-alarm net ord -94 adv -52 | False |
| EN369:0006/SENSEX | VAL:T20_200 | OK | 22 / 23 dates, 1440 actions | SQERR:22 | 0.773 | 73583.9690 / 77314.6158 | - / - | -58 / -60 | 23 | READY:23 | - | 1/9; false-alarm net ord -131 adv -82 | False |
| EN370:0001/NIFTY | CROSS:5_2:ALL | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.503 | 34565.0752 / 34557.0734 | - / - | -54 / -34 | 157 | READY:157 | - | - | False |
| EN370:0001/SENSEX | CROSS:5_2:ALL | OK | 22 / 23 dates, 1409 actions | SQERR:22 | 0.409 | 42164.6765 / 41728.2111 | - / - | -39 / -41 | 23 | READY:23 | - | - | False |
| EN370:0002/NIFTY | CROSS:5_3:ALL | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.522 | 34596.1183 / 34557.0734 | - / - | -57 / -35 | 157 | READY:157 | - | - | False |
| EN370:0002/SENSEX | CROSS:5_3:ALL | OK | 22 / 23 dates, 1409 actions | SQERR:22 | 0.409 | 42156.7206 / 41728.2111 | - / - | -59 / -50 | 23 | READY:23 | - | - | False |
| EN370:0003/NIFTY | CROSS:10_2:ALL | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.490 | 34684.5776 / 34557.0734 | - / - | -56 / -32 | 157 | READY:157 | - | - | False |
| EN370:0003/SENSEX | CROSS:10_2:ALL | OK | 22 / 23 dates, 1408 actions | SQERR:22 | 0.455 | 42203.5945 / 41763.3968 | - / - | -28 / -33 | 23 | READY:23 | - | - | False |
| EN370:0004/NIFTY | CROSS:10_3:ALL | OK | 157 / 157 dates, 8278 actions | SQERR:157 | 0.484 | 34706.5030 / 34557.0734 | - / - | -57 / -33 | 157 | READY:157 | - | - | False |
| EN370:0004/SENSEX | CROSS:10_3:ALL | OK | 22 / 23 dates, 1408 actions | SQERR:22 | 0.545 | 42152.0703 / 41763.3968 | - / - | -29 / -33 | 23 | READY:23 | - | - | False |
| EN371:0001/NIFTY | PERS:20:0.0 | OK | 157 / 157 dates, 3987 actions | SQERR:157 | 0.401 | 31662.3731 / 31512.7849 | - / - | -46 / -22 | 157 | READY:157 | - | - | False |
| EN371:0001/SENSEX | PERS:20:0.0 | OK | 22 / 23 dates, 724 actions | SQERR:22 | 0.136 | 42114.5198 / 41318.9621 | - / - | -25 / -46 | 23 | READY:23 | - | - | False |
| EN371:0002/NIFTY | PERS:20:0.15 | OK | 26 / 157 dates, 480 actions | SQERR:26 | 0.385 | 39359.8119 / 39830.5045 | - / - | -47 / -29 | 13 | READY:157 | - | - | False |
| EN371:0002/SENSEX | PERS:20:0.15 | OK | 1 / 23 dates, 21 actions | SQERR:1 | 0.000 | 29634.3922 / 27368.7695 | - / - | -170 / -60 | 0 | READY:23 | - | - | False |
| EN371:0003/NIFTY | PERS:40:0.0 | OK | 157 / 157 dates, 3958 actions | SQERR:157 | 0.401 | 35349.1088 / 34974.3515 | - / - | -50 / -21 | 157 | READY:157 | - | - | False |
| EN371:0003/SENSEX | PERS:40:0.0 | OK | 22 / 23 dates, 720 actions | SQERR:22 | 0.182 | 41235.5491 / 40562.8013 | - / - | -70 / -55 | 23 | READY:23 | - | - | False |
| EN371:0004/NIFTY | PERS:40:0.15 | OK | 3 / 157 dates, 34 actions | SQERR:3 | 0.000 | 41371.6904 / 36150.2356 | - / - | -58 / -59 | 0 | READY:157 | - | - | False |
| EN371:0004/SENSEX | PERS:40:0.15 | OK | 5 / 23 dates, 124 actions | SQERR:5 | 0.400 | 52396.6553 / 52751.2924 | - / - | 98 / 59 | 0 | READY:23 | - | - | False |
| EN373:0001/NIFTY | POOL2500 | OK | 157 / 157 dates, 13805 actions | SQERR:157 | 0.554 | 66804.9728 / 66929.8736 | - / - | -55 / -35 | 157 | READY:157 | - | - | False |
| EN373:0001/SENSEX | POOL2500 | OK | 22 / 23 dates, 2990 actions | SQERR:22 | 0.500 | 68237.9421 / 68168.3369 | - / - | -62 / -47 | 23 | READY:23 | - | - | False |
| EN373:0002/NIFTY | POOL5000 | OK | 157 / 157 dates, 17690 actions | SQERR:157 | 0.510 | 105127.2299 / 105059.4888 | - / - | -50 / -35 | 157 | READY:157 | - | - | False |
| EN373:0002/SENSEX | POOL5000 | OK | 22 / 23 dates, 3348 actions | SQERR:22 | 0.591 | 78878.6257 / 78821.3951 | - / - | -70 / -45 | 23 | READY:23 | - | - | False |
| EN373:0003/NIFTY | POOL2500 | OK | 157 / 157 dates, 13805 actions | SQERR:157 | 0.554 | 66804.9728 / 66929.8736 | - / - | -55 / -35 | 157 | READY:157 | - | - | False |
| EN373:0003/SENSEX | POOL2500 | OK | 22 / 23 dates, 2990 actions | SQERR:22 | 0.500 | 68237.9421 / 68168.3369 | - / - | -62 / -47 | 23 | READY:23 | - | - | False |
| EN373:0004/NIFTY | POOL5000 | OK | 157 / 157 dates, 17690 actions | SQERR:157 | 0.510 | 105127.2299 / 105059.4888 | - / - | -50 / -35 | 157 | READY:157 | - | - | False |
| EN373:0004/SENSEX | POOL5000 | OK | 22 / 23 dates, 3348 actions | SQERR:22 | 0.591 | 78878.6257 / 78821.3951 | - / - | -70 / -45 | 23 | READY:23 | - | - | False |

## 2. Held-state heads (EN375-EN378)

| Case | Heads (READY dates / test dates) | NOT_ADAPTED |
|---|---|---|
| CTL36:375:FIXED_HOLD~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:375:FIXED_HOLD~MG | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:375:UNARMED:BOTH:0.25~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:375:UNARMED:BOTH:0.25~MG | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:375:UNARMED:BOTH:0.5~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:375:UNARMED:BOTH:0.5~MG | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.25~MG | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:375:UNARMED:VALUE_NEGATIVE:0.5~MG | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:376:ALWAYS:0.5:0.25~B | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:376:ALWAYS:0.5:0.25~V0 | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:376:ALWAYS:0.5:0.5~B | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:376:ALWAYS:0.5:0.5~V0 | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:376:ALWAYS:1.0:0.25~B | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:376:ALWAYS:1.0:0.25~V0 | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:376:ALWAYS:1.0:0.5~B | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:376:ALWAYS:1.0:0.5~V0 | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:376:SELL_ALL:0.5~B | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:376:SELL_ALL:0.5~V0 | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:376:SELL_ALL:1.0~B | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:376:SELL_ALL:1.0~V0 | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:377:MODEL_ONLY:2~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:377:MODEL_ONLY:2~V0 | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:377:MODEL_ONLY:3~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:377:MODEL_ONLY:3~V0 | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:377:STRUCTURE_ONLY:0.5~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:377:STRUCTURE_ONLY:0.5~V0 | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:377:STRUCTURE_ONLY:1.0~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:377:STRUCTURE_ONLY:1.0~V0 | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:378:GAIN_ONLY:0.125~B | HEAD:ADD0.125: 1/157 ready ({'FEW_STATES': 156, 'READY': 1}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:378:GAIN_ONLY:0.125~V0 | HEAD:ADD0.125: 1/157 ready ({'FEW_STATES': 156, 'READY': 1}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:378:GAIN_ONLY:0.25~B | HEAD:ADD0.25: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:378:GAIN_ONLY:0.25~V0 | HEAD:ADD0.25: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| CTL36:378:LARGER_INITIAL~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:378:LARGER_INITIAL~V0 | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:378:NO_ADD~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| CTL36:378:NO_ADD~V0 | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN375:0001~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN375:0001~MG | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN375:0002~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN375:0002~MG | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN375:0003~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN375:0003~MG | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN375:0004~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN375:0004~MG | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN375:0005~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN375:0005~MG | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN375:0006~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN375:0006~MG | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN376:0001~B | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0001~V0 | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0002~B | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0002~V0 | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0003~B | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0003~V0 | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0004~B | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0004~V0 | HEAD:CHECK0.5: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0005~B | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0005~V0 | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0006~B | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0006~V0 | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0007~B | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0007~V0 | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0008~B | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN376:0008~V0 | HEAD:CHECK1.0: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN377:0001~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN377:0001~V0 | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN377:0002~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN377:0002~V0 | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN377:0003~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN377:0003~V0 | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN377:0004~B | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN377:0004~V0 | HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN378:0001~B | HEAD:ADD0.125: 1/157 ready ({'FEW_STATES': 156, 'READY': 1}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN378:0001~V0 | HEAD:ADD0.125: 1/157 ready ({'FEW_STATES': 156, 'READY': 1}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN378:0002~B | HEAD:ADD0.125: 1/157 ready ({'FEW_STATES': 156, 'READY': 1}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN378:0002~V0 | HEAD:ADD0.125: 1/157 ready ({'FEW_STATES': 156, 'READY': 1}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | False |
| EN378:0003~B | HEAD:ADD0.25: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN378:0003~V0 | HEAD:ADD0.25: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN378:0004~B | HEAD:ADD0.25: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |
| EN378:0004~V0 | HEAD:ADD0.25: 0/157 ready ({'FEW_STATES': 157}) ; HEAD:CONT: 157/157 ready ({'READY': 157}) | True |

## 3. EN366 forecast-to-fill waterfall (diagnostic, no book)

| Population|index | Horizon | Population | Scenario | Actions / filled / not filled | Entry slippage (ask to fill) | Post-fill move | Fees | Net | Management reasons | Funded / calendar / zero-trade dates | Forecast errors vs realized (EC2 velocity, zero, base rate) | Fixed-call and random-side action sets | Best two dates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EN366:0001/NIFTY | 2 | EC2 | ordinary | 1457 / 1047 / 410 | -11703 | -11434 | 51612 | -63046 | HORIZON36:957,STOP:71,STRUCTURE:19 | 149 / 157 / 8 | base_rate: mean pred -35 real -43 rmse 237 n 1457 ; velocity: mean pred 81 real -43 rmse 273 n 1457 ; zero: mean pred 0 real -43 rmse 240 n 1457 | call -32607 (n 707); random -34906 (n 737) | 2135 / 2131 |
| EN366:0001/NIFTY | 2 | EC2 | adverse | 1457 / 626 / 831 | -4615 | -21915 | 30825 | -52739 | HORIZON36:558,STOP:58,STRUCTURE:10 | 139 / 157 / 18 | base_rate: mean pred -35 real -36 rmse 189 n 1457 ; velocity: mean pred 81 real -36 rmse 230 n 1457 ; zero: mean pred 0 real -36 rmse 192 n 1457 | call -19111 (n 707); random -28626 (n 737) | 2561 / 1891 |
| EN366:0001/SENSEX | 2 | EC2 | ordinary | 162 / 125 / 37 | -1293 | -189 | 6193 | -6382 | HORIZON36:117,STOP:4,STRUCTURE:4 | 19 / 23 / 4 | base_rate: mean pred -39 real -39 rmse 191 n 162 ; velocity: mean pred 78 real -39 rmse 228 n 162 ; zero: mean pred 0 real -39 rmse 195 n 162 | call -3561 (n 80); random -3032 (n 74) | 797 / 318 |
| EN366:0001/SENSEX | 2 | EC2 | adverse | 162 / 75 / 87 | -548 | -2644 | 3710 | -6354 | HORIZON36:68,STOP:4,STRUCTURE:3 | 18 / 23 / 5 | base_rate: mean pred -39 real -39 rmse 165 n 162 ; velocity: mean pred 78 real -39 rmse 205 n 162 ; zero: mean pred 0 real -39 rmse 169 n 162 | call -3352 (n 80); random -2230 (n 74) | 117 / 89 |
| EN366:0002/NIFTY | 2 | GRID3 | ordinary | 8278 / 6520 / 1758 | -41632 | -72482 | 319902 | -392383 | HORIZON36:6181,STOP:214,STRUCTURE:125 | 157 / 157 / 0 | base_rate: mean pred -32 real -47 rmse 159 n 8278 ; velocity: mean pred -88 real -47 rmse 221 n 8278 ; zero: mean pred 0 real -47 rmse 165 n 8278 | call -193054 (n 4117); random -208397 (n 4158) | 1832 / 1102 |
| EN366:0002/NIFTY | 2 | GRID3 | adverse | 8278 / 3262 / 5016 | -10098 | -107835 | 159920 | -267755 | HORIZON36:3041,STOP:149,STRUCTURE:72 | 157 / 157 / 0 | base_rate: mean pred -32 real -32 rmse 121 n 8278 ; velocity: mean pred -88 real -32 rmse 198 n 8278 ; zero: mean pred 0 real -32 rmse 125 n 8278 | call -130072 (n 4117); random -150253 (n 4158) | 831 / 831 |
| EN366:0002/SENSEX | 2 | GRID3 | ordinary | 1440 / 1121 / 319 | -7858 | -11000 | 55385 | -66385 | HORIZON36:1071,STOP:28,STRUCTURE:22 | 22 / 23 / 1 | base_rate: mean pred -36 real -46 rmse 160 n 1440 ; velocity: mean pred -96 real -46 rmse 209 n 1440 ; zero: mean pred 0 real -46 rmse 166 n 1440 | call -41208 (n 733); random -29658 (n 695) | -8 / -90 |
| EN366:0002/SENSEX | 2 | GRID3 | adverse | 1440 / 642 / 798 | -1974 | -20229 | 31698 | -51927 | HORIZON36:603,STOP:22,STRUCTURE:17 | 22 / 23 / 1 | base_rate: mean pred -36 real -36 rmse 135 n 1440 ; velocity: mean pred -96 real -36 rmse 193 n 1440 ; zero: mean pred 0 real -36 rmse 139 n 1440 | call -27559 (n 733); random -23286 (n 695) | 26 / 2 |
| EN366:0003/NIFTY | 4 | EC2 | ordinary | 1457 / 1047 / 410 | -11703 | -7312 | 51620 | -58933 | HORIZON36:838,STOP:169,STRUCTURE:40 | 149 / 157 / 8 | base_rate: mean pred -36 real -40 rmse 313 n 1457 ; velocity: mean pred 217 real -40 rmse 423 n 1457 ; zero: mean pred 0 real -40 rmse 315 n 1457 | call -27823 (n 707); random -34886 (n 737) | 3466 / 2803 |
| EN366:0003/NIFTY | 4 | EC2 | adverse | 1457 / 626 / 831 | -4615 | -22916 | 30823 | -53738 | HORIZON36:481,STOP:122,STRUCTURE:23 | 139 / 157 / 18 | base_rate: mean pred -36 real -37 rmse 247 n 1457 ; velocity: mean pred 217 real -37 rmse 373 n 1457 ; zero: mean pred 0 real -37 rmse 249 n 1457 | call -16477 (n 707); random -31153 (n 737) | 4341 / 2505 |
| EN366:0003/SENSEX | 4 | EC2 | ordinary | 162 / 125 / 37 | -1293 | -2261 | 6189 | -8450 | HORIZON36:107,STOP:12,STRUCTURE:6 | 19 / 23 / 4 | base_rate: mean pred -22 real -52 rmse 245 n 162 ; velocity: mean pred 209 real -52 rmse 373 n 162 ; zero: mean pred 0 real -52 rmse 249 n 162 | call -5613 (n 80); random -3360 (n 74) | 508 / 337 |
| EN366:0003/SENSEX | 4 | EC2 | adverse | 162 / 75 / 87 | -548 | -4320 | 3707 | -8027 | HORIZON36:59,STOP:12,STRUCTURE:4 | 18 / 23 / 5 | base_rate: mean pred -22 real -50 rmse 215 n 162 ; velocity: mean pred 209 real -50 rmse 351 n 162 ; zero: mean pred 0 real -50 rmse 219 n 162 | call -5349 (n 80); random -1639 (n 74) | 372 / 106 |
| EN366:0004/NIFTY | 4 | GRID3 | ordinary | 8278 / 6520 / 1758 | -41632 | -83948 | 319880 | -403827 | HORIZON36:5597,STOP:593,STRUCTURE:330 | 157 / 157 / 0 | base_rate: mean pred -31 real -49 rmse 230 n 8278 ; velocity: mean pred -121 real -49 rmse 379 n 8278 ; zero: mean pred 0 real -49 rmse 234 n 8278 | call -200838 (n 4117); random -221758 (n 4158) | 3473 / 2448 |
| EN366:0004/NIFTY | 4 | GRID3 | adverse | 8278 / 3262 / 5016 | -10098 | -95495 | 159944 | -255439 | HORIZON36:2738,STOP:357,STRUCTURE:167 | 157 / 157 / 0 | base_rate: mean pred -31 real -31 rmse 176 n 8278 ; velocity: mean pred -121 real -31 rmse 351 n 8278 ; zero: mean pred 0 real -31 rmse 179 n 8278 | call -121558 (n 4117); random -151138 (n 4158) | 6614 / 2357 |
| EN366:0004/SENSEX | 4 | GRID3 | ordinary | 1440 / 1121 / 319 | -7858 | -25528 | 55358 | -80886 | HORIZON36:978,STOP:92,STRUCTURE:51 | 22 / 23 / 1 | base_rate: mean pred -35 real -56 rmse 219 n 1440 ; velocity: mean pred -140 real -56 rmse 351 n 1440 ; zero: mean pred 0 real -56 rmse 225 n 1440 | call -55553 (n 733); random -33992 (n 695) | -128 / -220 |
| EN366:0004/SENSEX | 4 | GRID3 | adverse | 1440 / 642 / 798 | -1974 | -27834 | 31684 | -59518 | HORIZON36:551,STOP:60,STRUCTURE:31 | 22 / 23 / 1 | base_rate: mean pred -35 real -41 rmse 174 n 1440 ; velocity: mean pred -140 real -41 rmse 326 n 1440 ; zero: mean pred 0 real -41 rmse 179 n 1440 | call -32892 (n 733); random -26133 (n 695) | -9 / -276 |
| EN366:0005/NIFTY | 8 | EC2 | ordinary | 1457 / 1047 / 410 | -11703 | -24846 | 51586 | -76433 | HORIZON36:648,STOP:321,STRUCTURE:78 | 149 / 157 / 8 | base_rate: mean pred -43 real -52 rmse 409 n 1457 ; velocity: mean pred 490 real -52 rmse 721 n 1457 ; zero: mean pred 0 real -52 rmse 412 n 1457 | call -31440 (n 707); random -44611 (n 737) | 5161 / 4229 |
| EN366:0005/NIFTY | 8 | EC2 | adverse | 1457 / 626 / 831 | -4615 | -35054 | 30799 | -65854 | HORIZON36:359,STOP:224,STRUCTURE:43 | 139 / 157 / 18 | base_rate: mean pred -43 real -45 rmse 327 n 1457 ; velocity: mean pred 490 real -45 rmse 673 n 1457 ; zero: mean pred 0 real -45 rmse 330 n 1457 | call -19076 (n 707); random -41342 (n 737) | 5204 / 4215 |
| EN366:0005/SENSEX | 8 | EC2 | ordinary | 162 / 125 / 37 | -1293 | -1620 | 6191 | -7811 | HORIZON36:89,STOP:25,STRUCTURE:11 | 19 / 23 / 4 | base_rate: mean pred -28 real -48 rmse 347 n 162 ; velocity: mean pred 470 real -48 rmse 654 n 162 ; zero: mean pred 0 real -48 rmse 349 n 162 | call -6357 (n 80); random -4724 (n 74) | 1307 / 987 |
| EN366:0005/SENSEX | 8 | EC2 | adverse | 162 / 75 / 87 | -548 | -5966 | 3704 | -9670 | HORIZON36:49,STOP:20,STRUCTURE:6 | 18 / 23 / 5 | base_rate: mean pred -28 real -60 rmse 256 n 162 ; velocity: mean pred 470 real -60 rmse 619 n 162 ; zero: mean pred 0 real -60 rmse 261 n 162 | call -7292 (n 80); random -3452 (n 74) | 861 / 244 |
| EN366:0006/NIFTY | 8 | GRID3 | ordinary | 8278 / 6520 / 1758 | -41632 | -125450 | 319776 | -445226 | HORIZON36:4623,None:1,STOP:1299,STRUCTURE:597 | 157 / 157 / 0 | base_rate: mean pred -34 real -54 rmse 328 n 8278 ; velocity: mean pred -187 real -54 rmse 688 n 8278 ; zero: mean pred 0 real -54 rmse 332 n 8278 | call -220418 (n 4117); random -247903 (n 4158) | 5472 / 5375 |
| EN366:0006/NIFTY | 8 | GRID3 | adverse | 8278 / 3262 / 5016 | -10098 | -117543 | 159878 | -277421 | HORIZON36:2207,None:1,STOP:769,STRUCTURE:285 | 157 / 157 / 0 | base_rate: mean pred -34 real -34 rmse 247 n 8278 ; velocity: mean pred -187 real -34 rmse 653 n 8278 ; zero: mean pred 0 real -34 rmse 249 n 8278 | call -134740 (n 4117); random -160776 (n 4158) | 8491 / 7784 |
| EN366:0006/SENSEX | 8 | GRID3 | ordinary | 1440 / 1121 / 319 | -7858 | -35584 | 55338 | -90922 | HORIZON36:816,STOP:214,STRUCTURE:91 | 22 / 23 / 1 | base_rate: mean pred -32 real -63 rmse 314 n 1440 ; velocity: mean pred -229 real -63 rmse 635 n 1440 ; zero: mean pred 0 real -63 rmse 319 n 1440 | call -75352 (n 733); random -34227 (n 695) | 2532 / 174 |
| EN366:0006/SENSEX | 8 | GRID3 | adverse | 1440 / 642 / 798 | -1974 | -28503 | 31683 | -60186 | HORIZON36:452,STOP:140,STRUCTURE:50 | 22 / 23 / 1 | base_rate: mean pred -32 real -42 rmse 247 n 1440 ; velocity: mean pred -229 real -42 rmse 607 n 1440 ; zero: mean pred 0 real -42 rmse 250 n 1440 | call -43870 (n 733); random -21912 (n 695) | 2219 / 109 |
