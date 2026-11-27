# Verification receipt and scope

Review baseline `4a27b175`, Dev. No full engine runtime suite was rerun for this
documentation/review task; no runtime source or settings changed.

From the predecessor EN486 folder, isolated Python 3.11 scientific runtime,
`-B -W error::RuntimeWarning`, `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`:

* `verify44.py verify`: exit 0. Fifteen family commits and 45 cell dispositions;
  22 raw ledgers, 6,176 minute orders, 18 received orders, 19,958 minute days,
  1,032 shared days and 1,450 shared journal events reconciled.
* Documented unittest collection: exit 0, 53 tests passed in 1.625 seconds.
  Includes independently reconstructed 19,515 transitions over 1,200 paths.
* Two ad hoc read-only probes computed maxima of the immutable cadence masks
  and the original fixed e-mixture. The versioned `review45.py` reproduces
  those results with independent standard-library arithmetic and directly
  checks the original implementation; it does not score a strategy.

The first exploratory text lookup used a nonexistent repair41 path and a
PowerShell wildcard unsupported by rg. It returned exit 1; no file changed.
The actual repair module was located by `rg --files`, read, and bound in the
new receipt. No scientific result was produced by that failed lookup.

Re-run this package using the same scientific Python:

```
python -B review45.py
python -B registry45.py
python -B validate45.py
```

The review/registry commands refuse conflicting replacement receipts. The
validator checks family coverage, unscored state, source hashes, local links and
package integrity. `validate45.py --seal` creates the proposal manifest once.
No hash by itself proves the market data were truthful or the strategy profitable.

No independently measured full-pipeline FPR is claimed here. The gate ceiling
and e-mixture maxima are exact structural results with explicitly narrow scope.
P21 economic figures are reread checked predecessor receipts, not new broker
cash, independent holdout results, or freshly rescored trade decisions.

Production's tracked tree was checked read-only at `55b5e942`; no tracked diff.
Other agents' dirty Dev files and shared-document working tails are preserved.
Commit identity is supplied by the local Git commit and final delivery. No
provider/acquisition/export, push, deployment, migration or runtime impact.
