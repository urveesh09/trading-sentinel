## November25 round31 actual-worker archive correction

The31b retry exposed a quote-writer module alias error.No quote ledger was written and no
follow-up profit total inspected. All106 minute files remain byte-identical in both folders.
31c fixes only worker namespace/version routing;strategy,settings,data and engine are unchanged.
The real-packet regression now calls the ACTUAL worker and writer,then independently rebuilds
its stored cash,depth and marks. Original freezes,logs and started receipts remain.
Next:complete six quote archives,reuse106 original minute ledgers,then all-file verification,
stress,restore and reports.No Production/runtime/normal F&O/config/migration,acquisition/export,
push or deployment changes. Read IMPL31 and freeze31c for the exact recovery provenance.
