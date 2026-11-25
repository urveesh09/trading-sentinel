# Round 31 verification and provenance

Initial source freeze:306ddc38. Archive-only amendments:4803762f and aae21084. No threshold, price, input, fee or trading rule changed during recovery. All dates were already exposed. The final score contains112 ledgers:106 minute cohort files and6 one-day quote files.

| Check | Result |
|---|---|
| Mechanics |9 minute tests,5 packet-policy tests,5 real-packet lifecycle tests;the archive regression also calls the actual worker and writer |
| All-off parity |engine31 reproduces engine30 complete sampled records across5 reference configurations and both indices;the combined-exit center was checked on relevant dates in all3 fill scenarios |
| Original score reuse |All106 minute files from the initial freeze match31b,31c and the final index byte for byte;no financial recomputation or selective retention |
| All-file independent rebuild |112 files;37,030 fee events,180,365 marks,36,567 depth cells,137,800 day records,18,061 plan checks,848 necessary exit predicates |
| Continuous wallets |318 independently rebuilt paths,41,340 days |
| Fresh processes |16 complete day reruns spanning every minute family and both indices, exact |
| Packet reconstruction |18 fills checked against separately expanded depth, arrival/receipt/exchange/recognition clocks, whole lots and serialized consumption;marks use the declared one-lot bid proxy |
| Primary stress |All32 minute primary cells plus2 references;34 stress files,53,040 days,11,882 fee events and125,445 marks;a quote no-exit case was independently rebuilt |
| Archive restore |147 score/stress/no-exit files restored byte-identically;22,460,841 bytes;SHA256 in stress31.json |
| Input binding |802 raw export chunks, manifest/master/event hashes, packet cache, immutable native one-second SQLite and106 reused/112 final score files rehashed;input-audit31.json |
| Final reference audit |15,080 original reference day records match by arm/date;the additional catastrophe paths were independently reconstructed |
| Risk ceiling |137,806 score day records checked;maximum daily authorization10,000, maximum commitment9,979.85;no negative cash |
| Process exits |Final31c score, independent verifier, report, stress, input audit and final acceptance exit0;the earlier failed attempts remain |

The exit checker independently recalculates necessary conditions on recorded exit intents. It is **not** an independently duplicated complete management state machine. Complete center parity, restarts and financial reconstruction cover additional contracts. Minute quote/participation assumptions remain assumptions;passing reconstruction cannot verify actual broker execution.

## Failures retained

1. Initial score: a live Rule11 object in quote output was not serializable by the generic JSON writer. Mechanics tests had not exercised the archive boundary. ProcessPool shutdown completed all106 minute files;quotes failed before file write. The first started receipt, log, freeze and source commit remain.
2.31b used existing P18.trim for Rule11 archive conversion and bound106 original hashes, but the actual quote worker had an incorrect Q.Q alias. The standalone codec test missed that call site. No quote file was written. All106 copies were unchanged.
3.31c corrected worker namespace/version routing and extended the regression to the actual worker/writer. Trading rules, settings, engine and inputs were unchanged. Only6 quote archives were completed;106 original minute ledgers were copied unchanged. No selection or financial rescore of minute evidence.
4. The post-score acceptance helper initially assumed dictionary ordering and identical optional catastrophe-wallet coverage in older archives. final_audit31b instead matches every original arm/date by identity;additional paths were independently rebuilt. A second attempt caught a link-check context error:guide banners contain links relative to docs, not their storage folder. final_audit31c handles that explicit context. Earlier helper sources and failed logs remain. No financial result changed.

Round30 retained its stress-finalization dependency failure and the old EN316 random-side control defect. See [VERIFICATION30.md](../2026-11-25-expiry-en314/VERIFICATION30.md). Six corrected FIX31 controls bypass only the post-randomization candidate-side veto;primary candidate totals are unchanged. Funding may still differ by side;these are diagnostics, not identical funded random exposure or fresh statistical inference.

## Safe inspection and reproduction

Use `run31.verify_freeze()` and `input_audit31.py` for nonfinancial source/input checks. Do not call prepare/score in this completed folder. Full reconstruction: `python -B verify31.py 2`;it writes verification31.json, so preserve old receipts before an independent new audit. Stress writes one-shot archives and must not be rerun in place. Commands and outputs are in _local logs;the archive is _local/ledgers31.zip. Git contains code, manifests and tables, not all large evidence. No secrets or provider access are required.

Only research sources changed;no shipped engine, agent, Gateway code or configuration changed. The whole application test suite did not run. This implementation included no Production performance audit, deployment check, new download/export or forward test. The final acceptance manifest binds report and receipt hashes, not future profitability.
