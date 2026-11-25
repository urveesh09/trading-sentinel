# Supplied November25 archive: verified scope

This is a counts/identity audit,not a strategy test. No prices,returns or P&L were inspected.

ZIP SHA256: `c54e46c9d7bd0a6cb9b90816d7e99acb556c1eea1de41a32964713eee0e364ba`.
SQLite SHA256: `292a71540484eecd47fbad2550fd42202aae625cd1c7a4e1365c833767135af4`.

17 ZIP members and their CRC/checksum entries pass. Manifest digest and SQLite integrity pass. All3,806,684 OHLC rows pass declared null/range/nonnegative checks. All220 instrument timestamp counts,endpoints and half-open missing masks were independently reconstructed.

| Index/date | Requests complete | Index age≤2s | Futures age≤2s | Option age≤2s range | Option instruments with unrequested intervals |
|---|---|---:|---:|---:|---:|
| NIFTY 2026-11-09 | True | 100.0% | 84.1% | 5.6–100.0% | 0 /42 |
| SENSEX 2026-11-12 | False | 99.8% | 5.7% | 22.1–100.0% | 1 /42 |
| NIFTY 2026-11-03 | True | 100.0% | 90.4% | 39.6–100.0% | 0 /42 |
| SENSEX 2026-11-05 | True | 100.0% | 15.8% | 33.5–100.0% | 0 /42 |
| NIFTY 2026-10-27 | False | 100.0% | 89.4% | 4.2–100.0% | 40 /42 |

Coverage above is for13:00:00–15:13:59 using observation timestamps,not actual receipt times or bid liquidity. It does not assert that all three required instruments were fresh simultaneously. Joint event eligibility must be checked per decision.

The five sessions are not November25 trading results:November25 is the archive/download date. Three request-complete sessions are NIFTYNov9/NIFTYNov3/SENSEXNov5. None has a complete raw-second grid. SENSEXNov12 and NIFTYOct27 remain partial. The source has42 options per session (21 strikes×two legs),plus index and future;that is not an exhaustive chain.

This is native one-second OHLC,not tick-by-tick transactions,bid/ask quotes or order-book depth. Volume semantics and dated lot/tick/expiry identity require separate verification before financial replay. No API requests were spent and the supplied ZIP was unchanged. Previous archives were not merged.

Three audit self-tests passed. An initial shell redirection failed because _local did not exist;no audit ran in that attempt. After creating only the Dev scratch directory,the full audit completed with exit0. Original command outcomes are retained in verification32.json.

Next use:EN329 causal execution parity first;then the fixed entry/exit hypotheses in FAMILIES32. Missing data can make a family unavailable. No missing interval may become a fabricated no-trade or zero-profit day.
