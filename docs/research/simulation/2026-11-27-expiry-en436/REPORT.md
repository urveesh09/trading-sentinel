# EN436–EN445 expiry replay delivery

**B remains the benchmark.** The round registered and exercised all 56
variations through their applicable feasibility, support, action-economics or
funded-wallet stage. None earned an advance to fresh forward comparison. There
are ten individual outcome commits, one for every family. See the
[component anatomy](ANATOMY.md), [lessons](LESSONS.md), [checkpoint](CHECKPOINT.md)
and [delivery index](delivery.json).

## Results that change the decision

- **Moderate targets had some after-cost value, with weak concentration.**
  On NIFTY the 6× friction target with episode damage earned ₹2,071.33 ordinary
  and ₹4,915.47 adverse in PRIMARY, compared with ₹3,746.74 and ₹10,764.63 for
  the matched half-premium target. It added 19 positive ordinary dates relative
  to B, alongside 16 new negative dates, and lost ₹2,173.70 ordinary after
  removing the best two dates. SENSEX's best weaker-arm moderate variant was
  12× friction with index noise at ₹3,283.60 ordinary and ₹2,108.09 adverse.
  The matched half-premium control earned ₹3,254.14 and ₹6,302.78. Removing
  the top two dates put both 12× lanes below zero.
- **Event coverage expanded substantially.** The central EN437 source had
  1,312 NIFTY actions on 196 dates. The paired PRIMARY wallets still lost
  ₹2,995.85 and ₹5,225.99. In common tranches, adverse execution reduced net.
  Order-limit and capacity differences changed the rest of the trades.
- **The model fit problem was resolved for the entry-panel variants.** EN439
  and EN444 completed 370 primary case-fold comparisons across the two indices.
  No primary fold opened the earlier-only economic gate. Some selected action
  diagnostics were positive before wallet admission. These are overlapping
  action outcomes.
- **The other mechanisms did not rescue the source.** Recovery and paid rolls
  failed after costs. SENSEX's one profitable friction router was a fixed ITM2
  alias. Held-state learning had zero joint-fill accepted folds. The original
  NIFTY OI/implied-level features joined successfully and failed funded
  admission. The EN445 FIFO comparison admitted an auxiliary on one NIFTY
  expiry, and every funded reserve/allocation arm reduced net versus the
  matched B-only FIFO control. That expiry had zero B clocks. Displacement by
  competing orders was outside the exercised sample.

## Additional matched controls

The residual-off EN438 control measured the original underlying event source on
the same supported test dates. The source alone lost under both fills. The
residual selected fewer ITM attempts and its own after-cost outcome still
failed the joint economic screen. EN441's fixed 20/40-minute holds and
unconditional extra 10/20-minute holds all lost across both fills on both
indices. EN442's best NIFTY roll's destination also lost under both fills when
funded from fresh independent cash at the same observed sale-clock milestones.
These comparisons are in [supplemental-controls.json](supplemental-controls.json).
A separate fresh original EN87 replay matched its 197-day historical archive,
both fill summaries and both wallet histories. The first comparator attempt
left detailed positions disabled, so the winner-count check stopped. The
corrected reproduction retained positions and checked every saved metric.
[Original EN87 receipt](old-en87-parity.json).

## Verification and reproducibility

The exact archived B and L replays matched full records on 197 NIFTY and 63
SENSEX expiries. Selected corrected EN422/423/425/426 control archives were
hash-verified and decoded, with fresh exact reproduction limited to B and L.
The existing eight archived mechanics tests, five new dispatcher/risk tests
and 24 original option-information tests passed.

The independent audit checked 117,504 day ledgers and 908 wallet or independent
paths. It rebuilt 100,446 new single-order prices/fees/cash steps, 14,066 pair
orders, 6,120 legacy-style cash/fee steps, 41,567 entry-policy exit decisions,
1,408 dated windows and 248 sampled direct-ridge predictions. The local archive
was restored and decoded after creation. It stores 172 unique content hashes
across 200 evidence files and aliases. See [verification.json](verification.json).

Two scoring attempts required corrections. One stopped on a no-order journal
before any complete entry book was written. Another stopped on the shared
model's short time/contract control after seven NIFTY cases. Corrected freezes,
failure records and the partial forecast files are retained. Seven accepted
freezes were checked against exact Git blobs after preserving source line-ending
bytes.

## Scope limits

Minute trade candles use a normalized tariff and approximate spread, not
received depth or actual broker execution. New primary lanes use next-open
prices with prior completed volume for capacity, and the preserved complete B
control retains its archived fill model. The old OTM roll destination keeps
the inherited no-add branch and is explicitly identified in the audit. The
₹30,000 and ₹10,000 numbers are research wallet and downside limits in these
experiments. The protected ₹22,000 starting floor can admit at most ₹8,000.

Remaining secondary comparisons include EN438's equal-attempt joint-pair
residual-off control and exact EN304/305 continuation overlays. Those archived
overlays use different entry/management state from the new one-lot ITM policy.
A simultaneous EN445 dispatcher with competing B offers remains unexercised.
Some follow-on stages have ordinary/adverse
coverage only; the full delay, participation, missing exit and writeoff matrix
was executed on EN436/437. Full independent signal/model reconstruction, native
received ticks, historical broker tariffs, fresh dates and qualification remain
open. Stop/target sales are always modeled later or left unresolved.

Dev research only. No runtime configuration, migration, provider call, push,
deployment, or change to Production or normal F&O. Production was checked at
55b5e942. This report makes no broker-profit or completed-year claim.
