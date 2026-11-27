"""Feasibility only for received repricing and executed-pressure policies."""
from pathlib import Path

import numpy as np

from common41 import CELLS, HERE, R, sha

LEGACY = HERE.with_name("2026-11-18-expiry-en41")
MANIFEST = LEGACY / "freeze5b.json"


def inventory():
    rows = []
    for path in sorted((LEGACY / "_local").glob("tr01-2026-11-1[67]-*.npz")):
        day = path.name.split("-")[1:4]
        with np.load(path, allow_pickle=False) as packets:
            tokens = {k.rsplit("_", 1)[0] for k in packets.files}
            token_fields = {k.rsplit("_", 1)[1] for k in packets.files}
            counts = dict(received_snapshots=0, both_clocks=0, quoted_snapshots=0,
                          receipt_and_exch_within_2s=0)
            for token in sorted(tokens):
                recv, exch = (packets[f"{token}_{f}"] for f in ("recv", "exch"))
                assert len(recv) == len(exch)
                have_times = (recv > 0) & (exch > 0)
                age = recv / 1e9 - exch
                counts["received_snapshots"] += len(recv)
                counts["both_clocks"] += int(have_times.sum())
                counts["receipt_and_exch_within_2s"] += int((have_times & (age >= 0) & (age <= 2)).sum())
                if f"{token}_bq" in packets and f"{token}_aq" in packets:
                    quoted = (packets[f"{token}_bq"] > 0).any(axis=1) & (packets[f"{token}_aq"] > 0).any(axis=1)
                    counts["quoted_snapshots"] += int(quoted.sum())
            rows.append(dict(date="-".join(day), path=path.name, sha256=sha(path), tokens=len(tokens),
                             fields=sorted(token_fields), **counts))
    return rows


def main():
    path = HERE / "quote-feasibility.json"
    assert not path.exists()
    rows = inventory()
    dates = sorted({r["date"] for r in rows})
    families = {}
    for family in ("EN451", "EN452"):
        reason = ("Earlier fit/calibration dates and measured decision-to-order latency unavailable "
                  "on the sealed expiry panel." if family == "EN451" else
                  "Insufficient earlier received expiry windows; snapshot volume is not an "
                  "authenticated aggressor-signed executed trade stream.")
        families[family] = dict(cells=CELLS[family], status="DATA_BLOCKED", reason=reason,
                                funded_or_scored=0)
    R.atomic(path, dict(packet_arrays=rows, frozen_dates=dates, legacy_manifest_sha=sha(MANIFEST),
                        families=families, invented_quotes=0, provider_calls=0))
    print(f"{len(dates)} archive dates; EN451/452 policy replay blocked", flush=True)


if __name__ == "__main__":
    main()
