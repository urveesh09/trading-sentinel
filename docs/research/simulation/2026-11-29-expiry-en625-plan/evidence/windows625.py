"""Count EN626 phase-A one-second download windows from the frozen EN615-plan cue list.

Chosen and opposite contracts of each SENSEX CROSS cue, T-60 s to T+120 s, merged
when windows of the same contract-day overlap. Cue metadata only; no price.

    python windows625.py
"""
import collections
import json
import pathlib

CUES = pathlib.Path(__file__).resolve().parents[2] / "2026-11-29-expiry-en615-plan/evidence/cross-cues.json"


def main():
    cues = [c for c in json.loads(CUES.read_text(encoding="utf-8")) if c["index"] == "SENSEX"]
    spans = collections.defaultdict(list)
    for c in cues:
        for right in (c["right"], "PE" if c["right"] == "CE" else "CE"):
            spans[(c["day"], c["strike"], right)].append((c["clock"] - 60, c["clock"] + 120))
    windows = 0
    for parts in spans.values():
        end = None
        for a, b in sorted(parts):
            if end is None or a > end:
                windows += 1
                end = b
            else:
                end = max(end, b)
    print(json.dumps({"cues": len(cues), "dates": len({c["day"] for c in cues}),
                      "contract_days": len(spans), "windows": windows}))


if __name__ == "__main__":
    main()
