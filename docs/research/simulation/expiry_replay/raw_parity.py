"""Verify all chunks of the exposed Nov 17 export against retained normalized data."""
import json

import numpy as np

from .parity import context
from .recorder import decode


def main():
    _, _, prior, session = context()
    # Full-day byte and decode regression on the index, future and one CE/PE.
    selected = {t: prior.meta[t] for t in [prior.spot, prior.future]}
    for side in ("CE", "PE"):
        token = next(t for t, m in prior.options.items() if m["type"] == side)
        selected[token] = prior.meta[token]
    session.verify_files()
    decoded = decode(session.export_manifest, selected)
    count = 0
    with np.load(session.packet.path, allow_pickle=False) as expected:
        for key, values in decoded.items():
            compare = expected[key]
            # Archived NPZ uses NaN for an empty level; raw decoder keeps zero placeholders.
            if key.endswith(("_ap", "_bp")):
                size = decoded[key[:-1] + "q"]
                np.testing.assert_array_equal(values[size > 0], compare[size > 0])
            else:
                np.testing.assert_array_equal(values, compare)
            if key.endswith("_recv"):
                count += len(values)
    chunks = json.loads(session.export_manifest.path.read_text(encoding="utf-8"))["chunks"]
    print(f"Raw recorder parity: {len(chunks)} chunks verified; {count} packets match on four instruments")


if __name__ == "__main__":
    main()
