"""Document precisely which point-in-time research contracts the staged archives cannot support."""
from collections import Counter

import action39 as A
import receipts39 as O
from action39 import HERE, R


CONTRACT = {
    "EN429": ("NEXT", "No next-expiry symbols in the accepted minute panel.",
              ("Dated current and next eligible expiry identities and complete contemporaneous chains",
               "Matched historical opening, decision, and fill observations with listed contract lots and fees")),
    "EN432": ("Q", "Archived second-bar instruments are traded OHLC. The known received-depth exercise lacks corresponding futures depth and independent-date support.",
              ("Received and exchange clocks for ordered index/futures and option top-of-book/depth packets",
               "Displayed sizes and cumulative fills or trade observations across at least thirty earlier independent dates plus calibration",
               "Proof of persistent clocks, book consistency, sequence gaps and usable whole-lot capacity")),
    "EN433": ("X", "No sealed archive with synchronized component history and dated weights covering the cohort.",
              ("Historical constituent eligibility, weights and sector classification with actual effective dates",
               "Synchronized received component and index observations with point-in-time quality flags",
               "Earlier-date coverage sufficient to fit and calibrate before the expiry evaluations")),
    "EN434": ("N", "No sealed first-received official event archive with versioning or prior consensus.",
              ("Original payload, receipt clock, event identity and version or revision history",
               "Authentic earlier consensus snapshots where surprise is claimed",
               "Independent events for model support plus separately verified expiry transfer and option execution")),
}


def main():
    prior = A.run37.HERE
    anc = [prior / "family-results" / f"EN{n}.json" for n in (391, 392, 393, 394, 395, 396)]
    phase = prior / "phase0.json"
    read = R.read(phase)
    for path in anc:
        row = R.read(path)
        assert row["status"] == "BLOCKED_DATA"
        assert row["phase0_sha256"] == R.sha(phase)
    receipt = {str(p.relative_to(HERE.parents[3])).replace("\\", "/"): R.sha(p) for p in (*anc, phase)}
    archived = {u: Counter(symbol.startswith(f"{t.und}-{t.day}-")
                          for t in days for symbol in t.symbols)
                for u, days in A.run37.books().items()}
    assert not any(counts[False] for counts in archived.values()), archived
    for key, (tier, reason, required) in CONTRACT.items():
        O.save(key, dict(status="BLOCKED_DATA", evidence=tier, reason=reason, required_evidence=required,
                         ancestor_receipts=receipt, available_current_symbols={u: c[True] for u, c in archived.items()},
                         second_trade_dates=[p["date"] for p in read["recorded_native_dates"]],
                         money=None, model=None))


if __name__ == "__main__":
    main()
