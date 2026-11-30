# EN627, EN623, EN628/EN635, EN630-EN634, EN625 and EN624: plan slice

Dev only. Research on historical data. Nothing live, no push, no deployment,
Production not edited. Base: `29b14aa7`; the planner's EN630 folder committed
unchanged at `1f436536`.

## Governing order

* EN630-EN635: `../2026-11-30-expiry-en630-plan/` REVIEW_RESOLUTION, then
  CLAUDE_REVIEW_R1 (C1-C14 binding), then PROPOSAL.
* EN625-EN629: `../2026-11-29-expiry-en625-plan/` (same order), as the EN630
  resolution amends it.
* EN622-EN624: `../2026-11-29-expiry-en615-plan/` (same order).

## The owner's words (2026-11-30), verbatim

First message, with the planner's report and tester message (e) pasted below it:

> "Since we are anyways, just doing testing, you can take decisions for me on this
> testing as long as it is correct. Just ensure correctness and show me the result
> that you got from your testing of this proposal."

Second message, after a "Stop":

> "Where is one thing to right now? Is it mandatory to download the data? If it is
> not then make do with what we have or else you know the breeze downloader, you
> give me a link through which I can do it. I am only operating remotely from my
> mobile, I can login from here and then give you the session key and paste it
> over here, and then you can use it, but for that you give me the link, then you
> continue with it"

It repeated the first message and the pasted tester message, which says:

> "Continue from docs/research/simulation/2026-11-30-expiry-en618/CHECKPOINT.md.
> New plan: docs/research/simulation/2026-11-30-expiry-en630-plan/. In that folder
> REVIEW_RESOLUTION.md governs, then CLAUDE_REVIEW_R1.md (C1–C14 binding), then
> PROPOSAL.md (unedited). The EN615 and EN625 plans still govern their own
> families, as that resolution amends them. Entries only, one lot, ₹30,000 wallet,
> one shared ₹10,000 daily allowance, no ₹1,250 or ₹2,500 limit. Freeze before
> each score, score once, commit each family, at most three families per session.
> No push, nothing live, downloads only through the breeze-history-download skill
> and only as authorised below. Record EN622 as not opened. Session 3: EN628 +
> EN635 registration (only the fully written arms: S-A, S-B, S-C, N-A, N-B and
> EN628's NIFTY CROSS control), EN627. Session 4: EN623, EN630 stage 1. Session 5:
> EN626 phase A, EN631, EN632, only if the skill has a guarded one-second target;
> otherwise write DATA_BLOCKED notes. Session 6: EN625's one opening with tests
> (h), (i), (j), and EN633 and EN634 in its freeze. Session 7: EN626 phase B (if
> unblocked), EN624, final report. Validator only if I ask. These replace my
> earlier four sentences; the EN625 plan's sentence 5 is withdrawn."

Sentences 1′ and 4′, as pasted:

> 1′. "I authorise opening once, for EN625, its conditional tests (h), (i) and (j),
> and the EN634 description only, the SENSEX expiry-day one-minute index,
> front-future and option rows from 12:00 to 15:30 of the 42 SENSEX expiries
> 2024-10-04 to 2025-07-22 listed in
> docs/research/simulation/2026-11-29-expiry-en625-plan/evidence/exposure625.json
> (SHA256 6730c66d04a3f528213717c5e7bd25fb9571dc8bef02c6efd8aa885939561b5b, data
> request 12), accepting that they are partly exposed; no one-second rows, no
> other date, no NIFTY row, no C1 or reserved date."

> 4′. "I register EN628 and its EN635 arms: for each NIFTY and SENSEX expiry after
> their registration commit until 2027-04-30, I will export that day's TR01
> recorder data within 35 days, and I authorise downloading that day's Breeze
> one-minute index, front-future and option rows (13:00 anchor plus or minus 10
> strikes) through the skill, for EN628 and EN635 only. No one-second rows."

## Decisions taken for the owner

Taken on 2026-11-30 before any score in this folder. The owner was told each one
in chat before the work started.

| # | Decision | Why |
|---|---|---|
| D1 | No download. Sentences S, 2′ and 3′ are not used. EN626 (both phases) DATA_BLOCKED; EN631 and EN632 NOT_OPENED | The owner said: "make do with what we have". The skill has no one-second path and its rules forbid edits; the saved Breeze login is from 2026-11-25 |
| D2 | EN622 NOT_OPENED | The tester message says so; the planner recommends it |
| D3 | Sentence 1′ is used: the 42 older SENSEX dates are opened once, after everything that reads them is frozen | EN625 is the only confirmatory test in the programme |
| D4 | Sentence 4′ is used: EN628 and EN635 are registered. The TR01 export stays the owner's own action | Registration is a Dev commit; it changes nothing running |
| D5 | The whole plan runs now, in plan order, with a commit per family. This replaces "at most three families per session" | The owner asked to see the results of testing this proposal and delegated testing decisions |
| D6 | S-A (plain SENSEX CROSS, forward) may reach CONTINUE only if EN625's primary PASSES | EN625-plan C13 bars rules with a failed historical verdict, and CROSS's exposed money verdict failed. Fixed before EN625 is opened, so no result can choose it |

If EN626 has no measured delay by EN625's freeze (it has none), EN625 uses the
mark M = 20, reports 40 beside it, and its verdict carries **UNMEASURED_DELAY**
(EN630 resolution).

## Order and acceptance

| Step | Work | Accepted when |
|---|---|---|
| 1 | EN628 + EN635 registration | Arms written in full; E03.2 cue producer reproduces saved clocks on at least 20 exposed NIFTY dates |
| 2 | EN627 U-lead on 63 exposed SENSEX dates | Count and causal checks, freeze committed, one score, separate rebuild with 0 mismatches |
| 3 | EN623 cheap-minute map, 139 exposed dates | Terciles frozen from ratios only (no return computed), freeze, one score, rebuild |
| 4 | EN630 stage 1 (exposed, report only) and the ITM spread allowance D | D fixed from the 10 SENSEX quote days before any ITM money; freeze, one score, rebuild |
| 5 | Notes: EN622, EN626, EN631, EN632 | Written, with the reason |
| 6 | EN625 one opening with (h), (i), (j), EN633, EN634 | Loader parity on all 63 exposed dates; full rehearsal reproduces EN615; freeze committed; opening marker before the first row; one run; separate rebuild |
| 7 | EN624, report, checkpoint | Recorded |

EN626 phase B is DATA_BLOCKED (D1). EN629 stays closed (EN618 failed).
EN625 test (g) is NOT_OPENED for good (EN619 was not a lead).

## Files, contracts, rollback

* All new code and results are in this folder. The shared engine
  (`../expiry_replay/`) and every earlier study folder are not edited.
* Money: one lot, Rs 30,000 wallet, shared Rs 10,000 daily allowance, no Rs 1,250
  or Rs 2,500 ticket, prompt-fill lane, standard management unless a family says
  otherwise. All money is integer paise.
* Freeze committed before each score. Outputs are create-only. No score is rerun.
* Reserved NIFTY 2026-11-23 and SENSEX 2026-11-19, the C1 cohort, NIFTY 2023 and
  unknown-exposure dates stay closed, except the 42 dates of sentence 1′, opened
  once in step 6.
* Rollback: remove this folder's commits. Nothing at runtime depends on it.
