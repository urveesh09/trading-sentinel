# Pre-score development corrections

No new financial score has been inspected when these changes are recorded. All original source/
receipts are untouched. Parity compares existing archived results; synthetic tests use invented prices.

- Initial native initializer invoked obsolete31-row response metadata hooks and lacked noise13.
  The native initializer now reuses the actual open function and initializes only the state consumed
  by the declared native safety/lease policy; it does not reinterpret minute-row hooks as seconds.
- The synthetic ER bound test initially deleted a required endpoint, so its correct result was unavailable.
  The test now checks a short interior gap separately from the long-gap/endpoint refusal tests.
- The reference controller has risk21=None, not an absent field. The test checks semantic equality.
- The inherited rule serializer lost tuple fields within dataclasses. The versioned encoder now recurses
  into rule fields. The restart test compares canonical persisted state bytes because NaN sentinels
  are intentionally unequal in Python object equality. Cash/marks and serialized full records agree.
- Counts showed native ten-minute ER>0.55 never acts on Nov17, although12 impulses exist. Main
  context sampling is now completed minutes; NATIVE_CONTEXT is retained as a named control before P&L.
- The first counts-only phase stopped because new raw-entry settings inherited pick22=None. New
  families now explicitly bind ORIGINAL, while references retain their exact old settings. The failed
  phase log is retained; no financial results were reported or used.
- Additional pre-score review clarified TTL expiry/re-establishment, native feature-age views, omission
  of the traded strike from the new OI filter, and no-add settings for the new stream. These definitions
  are bound in the source freeze and independent local predicate checks, not patched after outcomes.
- Native noise windows require genuinely observed five-second bins; a20-second as-of feature cannot
  create repeated flat bins for the noise estimate. Missing catalogued options are retained as missing.
- Parent OI thresholds incorporate earlier completed supplied sessions chronologically, independent
  of cache load order. The no-add exit study now has its matching no-add comparator; stress sizing
  compares against its same-arm flat-add control, separating size permission from first-arm timing.
