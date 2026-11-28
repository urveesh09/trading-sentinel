# EN564 causal replay bridge

The corrected R-S source runs against the shared one-lot bar dispatcher.
Engine commit e469c34d adds per-intent buy deadlines and bounded as-of bars.
The source freezes its range, physical menu and token before the break. Its
buy must fit the full risk allowance including a reserve for sale fees.
A post-break gap over five seconds terminates the episode. A smaller gap
keeps the return usable while leaving acceptance undetermined.

- Shared deadline fixtures and six family fixtures exercise actual dispatch,
  funded and nonfilled purchases, admission, gap, prefix and timing checks.
- The 24 archived Q books and 256 orders match parity. Raw verification
  matched 158,831 packets across 401 TR01 chunks and four instruments.
- Nov17 actual S and Q prefixes were cut at 13:20:01, 14:10:01 and 14:59:59.
  Physical decisions and reconstructed range/K fields are recorded in
  prefix.json. S has a different menu and option trade close ceiling from Q.
- 211 exposed sessions were sealed. The independent validator's raw SQLite
  reconstruction matched all recorded availability windows and locks. Joint
  usable native streams were present on 50 sessions. Strict 10-clock
  afternoon coverage passes for 42 NIFTY and three SENSEX sessions.
- The validator independently reconstructed 116 breaks and 46 returns across
  both coverage modes on three sampled dates, and reproduced the physical
  lot register, input manifest identities, fixture gates and archived parity.

The code counts partial clocks separately. It prices no EN564 strategy.
One-lot S fees and fills are declared proxies. SENSEX strike increments
remain unknown in this roster. Volume supports positive-trade evidence
only. Source databases and protected sessions remain unopened except for
the permitted read-only subset. No deployed paths or live orders are involved.
