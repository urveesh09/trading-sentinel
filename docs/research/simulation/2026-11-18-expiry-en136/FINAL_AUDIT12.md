# Post-score correctness findings — original outputs retained

1. Native E03.2/EN55 independent-day references reproduce, but run12's wallet
   dispatcher passes their full daily budget instead of the computed brake-scaled
   budget. Those FOUR raw reference wallet ledgers are invalid. Candidate/S/T
   wallet dispatch is separate and is not affected. post_audit12.py uses the
   unchanged archived lab10.wallet10 contract for corrected reference wallets
   and requires exact parity with round11. Do not compare candidates to the raw
   native wallet column. This correction follows discovery after raw scoring;
   it does not change a candidate, comparator S/T, selection threshold or grid.
2. The first transport attempt computed its native control but failed before
   saving results because price-only bank controls read missing S9/q9 fields
   even with NONE/NONE gates. transport12_v2 initializes those fields to NaN;
   it does not supply valid OI, change the three controls or relax coverage.
   The failed log stays in _local/transport.log. The first verifier completed
   its financial/rerun checks but stopped at the absent transport output;
   retain its log/failure and rerun it after this dependency is complete.
3. See EVALUATION12_V2.md for the pre-result controller mechanism-counter fix
   and EN145 direction/timing attribution limitation. See SELF_AUDIT12 and
   RECOVERY12 for the earlier geometry/population corrections and interrupted
   original attempt. Keep original, supported-fit V1 and counter V2 views.

Added verifier/report/restore utilities are not new strategies. Their sources
and receipts are recorded in the final research commit. No new parameter
search, provider calls, production change or forward registration is made.
