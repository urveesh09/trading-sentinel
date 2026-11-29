# EN615-EN624 development: session 1 plan

Governing documents, the earlier one winning:
[REVIEW_RESOLUTION.md](../2026-11-29-expiry-en615-plan/REVIEW_RESOLUTION.md),
[CLAUDE_REVIEW_R1.md](../2026-11-29-expiry-en615-plan/CLAUDE_REVIEW_R1.md) (C1-C18,
all binding) and [PROPOSAL.md](../2026-11-29-expiry-en615-plan/PROPOSAL.md)
(committed unchanged in `95414051`). Base `2b7bffc6`. Dev research only.

## Owner instruction (quoted from the tester session, 2026-11-29)

The owner pasted a block headed "Send this to the tester" and wrote "Go and do
it". The block reads:

> Develop EN615–EN624 from docs/research/simulation/2026-11-29-expiry-en615-plan/.
> REVIEW_RESOLUTION.md governs, then CLAUDE_REVIEW_R1.md (C1–C18 binding), then
> PROPOSAL.md. I authorise opening NIFTY 2019–2022 expiry-day index and futures
> minutes for this direction test only: no option rows, no 2023, no C1 or reserved
> dates. Entries only, one lot, no ₹1,250 or ₹2,500 limit. Freeze before each
> score, score once, commit each family. At most three families per session,
> except that the whole direction test is built in session 1. Run one validator at
> the end over all ten, using the instructions in the resolution. No push, no
> download, nothing live.

The owner's own words after the block: "Go and do it, ensure good quality. You
don't need to get it validated. Just ensure correctness and develop it". So no
validator is run by the tester. Every result is **not validated** until the owner
asks for it.

## Scope of this session

Three families: **EN615** (scorecard), **EN616** (spread), **EN617** (direction
lab, including L1-L5, the A choice and the single opening of B, per C1).
EN618-EN624 belong to later sessions.

## Files and contracts

* New folder only: this one. Frozen predecessor folders and the shared engine are
  imported, not edited. No engine, runtime, setting, schema or Production change.
* Order of commits: this plan with the count-only lab roster (before any 2019-22
  price is read); then for each family a method-and-code freeze, one scoring run,
  and one result commit. The lab commits its A choice before B is opened.
* Each family has its own method file (`METHOD616.md`, `METHOD615.md`,
  `METHOD617.md`) bound by its freeze, listing every detail the governing
  documents leave open.

## Acceptance

* C1-C18 as written for the three families.
* Every priced or scored figure is rebuilt by a second, separate implementation.
* Causal checks by cut and by corrupted rows, each with a control that fails.
* Synthetic tests for the new adapters; shared engine tests and parity still pass.
* No option row from 2019-22, no 2023 row, no C1, reserved or later date read.
* Nothing live, pushed, deployed or downloaded.

## Rollback

Revert this session's commits, or delete this folder. Nothing else changes.

## Remaining after this session

EN618 and EN619 (session 2); EN620, EN621, EN622 (session 3); EN623, EN624 and
the report (session 4); one validator run only if the owner asks. The 110-signal
second-by-second download stays on hold until EN616-EN619 are in.
