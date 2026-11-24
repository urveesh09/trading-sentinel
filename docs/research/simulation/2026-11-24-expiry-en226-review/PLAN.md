# Round-21 independent review and EN226–EN240 design

Status: audit/design complete, Dev only. Developer freeze `0e5ae036`, results
`fe8db9f3`. This work does not score new strategy variations.

Problem: explain sparse admissions, all seven funded NIFTY 2026 campaign losses,
option-versus-underlying outcomes, and the difference between historical gains
and qualification. Do not accept either 'all losses imply no exit can help' or
'more trades imply better opportunity capture' without testing the proposition.

Contracts/files: immutable round-21 source, registry, archive and score receipts;
read-only access to their already-bound local tapes; new review artifacts only in
this folder. Preserve all older sources/receipts and unrelated dirty documents.
No provider downloads, Production access, runtime changes or forward registration.

Acceptance:
1. Recheck frozen source hashes, run 42 mechanics tests without overwriting receipt.
2. Read and hash every archived ledger; reconstruct finance/rules/wallets; independently
   rederive key daily/year totals and fresh-reproduce a stated sample.
3. Distinguish raw signals, funded campaigns, sessions, underlying direction and
   fee-inclusive option outcomes; inspect seven 2026 campaign paths and missed signals.
4. Review relevant primary research; distinguish explanatory mechanisms from
   demonstrated Indian-expiry forecasting or execution edges.
5. Specify 15 bounded, causal families with grids, controls, availability, learning
   questions and common evidence/selection rules. Old history remains exposed.

Rollout: none. The deliverable is a research plan, not executable trading authority.
Rollback: remove only these review artifacts/our documentation additions. Older
studies and operational books remain untouched. No new strategy is implemented,
qualified, pushed or deployed by this review.

Completed: 42 focused tests; all 344 score and 684 stress archive members checked;
financial/rule/wallet reconstruction and separate event cash/year sums; six
fresh exact record reproductions; raw admission and 2026 campaign diagnostics;
sourced review; EN226–EN240 with 97 bounded designs and named controls.
Atlas regenerated: 315 runtime modules, no diff. No full runtime suite run.

Remaining implementation: all 15 proposed families are unimplemented/unscored.
They are a separate task, not unfinished work in this audit/proposal request.
No qualification, capital/configuration change or promotion is authorized by a
favorable historical description. Final local commit and checks are in delivery.
