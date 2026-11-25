# Effective follow-up contract before financial scoring

Five families38 primary cells perPLAN31:6 quote,9 exit neighborhood,8 DC economics,9 paid-exposure,6 contract choices. No data-driven replacement of parameters after the freeze. Source/effective settings,tests,phase-zero counts and old archive bindings are committed before new money is read.

## Reuse and implementation

engine31 is engine30 plus seven counted inert replacements:hook wrapper,submission ask/capacity,received-buy wait/drop,tick context,one-second quote observation polling,and serialized quote fill/debit output. With no quote flag/extra family behavior it reproduces round30 complete records. New minute behavior is explicitly in hooks31; immutable ancestors remain unchanged. Counts first omit P&L; no family grid was changed after a financial preview.

EN325 freezes H2 and varies W/u only,avoiding the algebraically redundant horizon multiplication at u0. EN326 uses the independent DC source at k1.5 or2,e0;cost gate is the exact archived C. EN327 retains the same source/combined exit while changing initial cap and one paid same-strike lot;NONE removes the inherited adder and never creates an order. The original R0/age/limits are unchanged by additions. EN328 chooses the neighboring/ATM contract once at the causal decision,then evaluates C on that actual contract. Its cap is relative to that new contract's observed ask,never an arrival-price rebase. Missing/too costly contracts mean refusal.

All minute families use the prior protected cash/floor and50% cumulative-profit sweep. Maximum day authorization remains10000 and own cash;initial5000 is a capital choice. Dated contract tradability remains unavailable outside the particular recorded2026 master. No borrowing,top-ups,shorts or recycled day authorization.

## Quote lifecycle EN324

The fixed EN318 event source is EN314 W10/a0.60 on the native session's completed-minute context. Archived context availability is conservatively minute-end+1second. Index/futures remain completed historical candle context; option observations and execution use actual received packets. This is explicitly **mixed candle-context / received-depth execution**,not a fully observed exchange decision pipeline.

Existing exported Nov17 packets and their audited cache are the only eligible depth expiry. Its dated master gives NIFTY65 lots. At the actual decision poll,freeze the latest received ask;arrival=decision+0.25/1/3sec. Inspect the first fresh post-arrival packet received within2sec,as observed by a one-second poll. Walk actual ask levels inside the1%/2% immutable limit;unfilled or partly filled remainder is cancelled as an IOC proxy,never inferred as passive execution. Fills retain actual receipt and exchange timestamps;book recognition is the first decision poll at or after that receipt. No fill is recognized before its data exists.

Exits use actual bids and queued marketable retries. Each partial sell retry is a new modeled sell order with its own fee;maximum exit-order charges were already reserved per lot. Quotes are debited by token,packet,side,level once across owners/restarts. Marking uses a fresh one-lot executable bid as a disclosed liquidation proxy;actual liquidation walks the full requested depth. Missing prices do not fill;unresolved premium is reported at full possible loss and never silently settled as cash.

This is one day of observation-replay modeled fills,not broker confirmations or an identified queue position. Its six rows are never pooled into the197-session NIFTY totals or a BOTH portfolio. Synthetic and real-packet tests coverfractional arrival,first eligible receipt,staleness,tiny depth,limits,shared consumption,restart,pending exits and no-exit loss reserve. A final current-source run independently rebuilt4 cash events,4 packet fills and966 marks before this freeze;no profit total was read.

## Control-only correction

Round30 EN316 RANDOM_SIDE was re-vetoed by a later candidate-side agreement check. New FIX31 controls bypass that single post-randomization veto. Source clocks/seed,primary candidates and original outputs are unchanged. A synthetic regression proves an opposite randomized direction now survives the candidate veto. Contract availability/cost can still differ by side;these are time-matched random-side diagnostics,not guaranteed identical funded exposure or fresh inference.

## Scope of acceptance

9 follow-up mechanics tests,5 quote-order tests,5 real-packet lifecycle tests and final-source independent rebuild,plus count-only activation. All32 minute primary cells and explicit controls receive ordinary/adverse/catastrophic fresh/continuous paths and delays;all32 primary cells additionally receive the registered full stress panel. Quote arrival conditions are their own execution stress and a no-exit case is added. Independent old fee/inventory/mark/controller code is rerun;packet fill/debit/mark reconstruction is separately coded. Exit checks independently recompute necessary observed conditions;full state behavior is additionally covered by center parity/restart tests,not described as a fully separate duplicate of management.

No full runtime suite is needed to validate changed runtime code because none changed;research-specific checks and extensive financial reconstruction are mandatory. No qualified successor or live deployment follows from this exposed-history search.

## Amendment31b: quote archive serialization

The first score from306ddc38 failed when the generic archive writer encountered the live Rule11 object in a quote group's `r`. Quote mechanics tests had not passed a full real result through that archive writer. No follow-up financial totals were inspected. ProcessPool shutdown completed106 valid minute files while six quote serializations failed;the failed log,first started receipt,source commit and original freeze remain intact.

The correction uses the existing immutable P18.trim codec for quote records (including the no-exit stress archive),preserving all financial and packet fields while converting the rule and anchor representation. A new real-packet archive roundtrip regression independently rebuilds cash,depth and marks. No trading rule,parameter,input,exit,price or fee changes. A new freeze31b binds hashes for all106 unread minute files and copies them byte-identically into a new output folder;it does not financially recompute or selectively retain them. Only quote results need successful serialization. Reuse is explicit provenance,not a second blind score or an invented new holdout.

## Amendment31c: test the actual archive worker

The31b retry exposed an incorrect `Q.Q` module alias in run31's quote-only writer (Q there is already run30). The standalone codec test used a different module alias and therefore missed that call site. No quote file was produced and no follow-up profit total was inspected;all106 minute copies remain byte-identical.31c fixes only the worker namespace/version routing,keeps every trading source and effective setting unchanged,and extends the regression to call the actual worker and writer on real packets. Both failed logs,started receipts and original freezes are preserved. A new output folder still reuses all original106 minute ledgers without recomputation or selection.
