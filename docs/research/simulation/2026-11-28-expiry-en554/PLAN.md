# EN554-EN563 Dev implementation plan

2026-11-28. Author: family-tester (Claude Sonnet 5.5) under the owner's
instruction to develop and test the supported stages of the reviewed
proposal. Base Dev HEAD 4e3552be (planning-only). Governing document:
`../2026-11-28-expiry-en554-plan/PROPOSAL-R2.md`, SHA256
5db3913ce4a5a2fb1ad4f5d426288ce3f3eb4e4d0d3290f7c2cb4f13b8621b0a, with
REVIEW_RESOLUTION.md and CLAUDE_REVIEW_R2.md. The proposal is not edited.
Clarifications and amendments live in RULES.md.

## Problem

EN527 plain retest gained on one already exposed NIFTY received-depth expiry
(November 17). The proposal asks which mechanism that lead actually buys.
Every contrast here is a same-date diagnostic. None can qualify a strategy.

## Files and contracts (all new, nothing old edited)

| File | Contract |
| --- | --- |
| adapter554.py | Dated NIFTY adapter: date, universe, underlying, lot, tick, strike increment, evidence paths, terminal calendar; units checked against the dated catalogue; reserved dates refused |
| source554.py | EN527 generator port plus immutable serialized episode fields; EN555/557/558 cue variants; EN556 excursion tracker |
| book554.py | Whole-lot dispatcher port; exit variants; first-packet fill; scheduled latch; dedup; pure-fee repricing |
| witness554.py | Rule reconstruction from raw arrays that does not import source554/book554 decision logic |
| audit554.py | Order, depth, fee, cash, risk and sizing audit from independently decoded raw arrays |
| study554.py | Freeze, guard, parity, count-only, harness, ledger, score and compare commands |
| test554.py | Synthetic funded / nonfill / unresolved dispatch tests and new-rule tests |
| RULES.md | Executable rules, five required clarifications, interpretations, gates |

## Stages and acceptance checks

1. Foundation freeze (code, rules, inputs, settings, interpreter) committed.
2. Parity. The new adapter must rebuild the whole accepted EN527-Q.json
   (break, retest, retest_bid and their opposites; both arrivals, both size
   profiles, both archived fee arms) byte for byte. Ancestor 101 tests,
   5,664-row delivery audit and 144 witnesses must pass. Serialized episode
   fields must equal an independent prefix reconstruction. If any check fails,
   no money stage opens.
3. Count-only EN555, then EN556, then EN557.
4. Pre-money difference witnesses EN558-EN561, EN562 synthetic harness and
   account-independent phase counts, EN563 collision ledger, EN554
   registration inputs.
5. Per-family count-only freeze for each arm that passes its gate, committed
   before any score. Alias, inactive and unsupported arms get a receipt only.
6. Money for opened families only: at most 24 new policies plus the common
   plain-retest reference, 12 whole-book records each, at most 300.
7. Independent audit and witness over every scored row, compare/attribution,
   one results commit per scored family, delivery manifest, checkpoint.
8. family-validator per VALIDATOR.md, at most two passes per family.

## Rollout and rollback

Dev research only. No runtime setting, migration, scheduler, broker call,
download, export, push, deployment or Production edit. Rollback means a
later versioned study supersedes these files. Old freezes and outputs stay.

## Remaining work

Tracked in CHECKPOINT.md, which is updated at each stage.
