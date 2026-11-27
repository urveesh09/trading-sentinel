"""Proposed contrasts only; this registry is not a scoring freeze."""
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
CONTRASTS = (
    ("INHERITED_DIAGNOSTIC", "EVENT_COUNT_ASSESSMENT", "PREDICTABLE_EVIDENCE"),
    ("DATED_PROXY", "ATTESTED_ONLY", "UNCERTAINTY_BOUNDS"),
    ("SOURCE_REACHABLE", "ALL_CLOCK_UPPER_BOUND", "ARRIVAL_CONSTRAINED_UPPER_BOUND"),
    ("NATIVE_MINUTE", "COMPLETE_TEN_SECONDS", "RECEIVED_INTERVAL_READY"),
    ("SOURCE_LIMIT", "IMMEDIATE_WITHIN_CEILING", "VALUE_TIMED_CROSS"),
    ("SNAPSHOT_CONTROL", "INTEGRATED_PRESSURE", "PRESSURE_RESPONSE_RESIDUAL"),
    ("OWN_RESIDUAL", "LEAVE_OWN_OUT", "PEER_AND_TERM_RESIDUAL"),
    ("INDEX_FUTURE_CONTROL", "DATED_BASKET", "BASKET_SECTOR_RESIDUAL"),
    ("SCHEDULE_ONLY", "AUTHENTIC_SURPRISE", "SURPRISE_AND_RECEIVED_REACTION"),
    ("FIXED_STATE", "INFORMATION_CHANGE", "TWO_CHANNEL_CHANGE"),
    ("P21_REFERENCE", "P21_AND_ONE_CHANNEL", "SOURCE_CALIBRATED_CHANNEL"),
    ("P21_NATIVE_EXIT", "ARCHIVED_STALL", "SUPPORTED_HOLD_VALUE"),
    ("P21_PAID_ADD", "NO_ADD", "MARGINAL_VALUE_ADD"),
    ("P21_ONLY", "P21_FIRST_PAIR", "MARGINAL_VALUE_PRIORITY"),
    ("AUDITED_P21", "ONE_SUPPORTED_ENHANCEMENT", "ONE_SUPPORTED_COMPOSITION"),
)


def registry():
    text = (HERE / "FAMILIES45.md").read_text(encoding="utf-8")
    headings = re.findall(r"^## (EN\d+) — (.+)$", text, re.M)
    assert [ident for ident, _ in headings] == [f"EN{i}" for i in range(501, 516)]
    rows = []
    for idx, ((ident, title), contrasts) in enumerate(zip(headings, CONTRASTS, strict=True)):
        rows.append(dict(id=ident, title=title,
            role="ENABLING" if idx < 3 else "MECHANISM" if idx < 10 else "CONDITIONAL_INTEGRATION",
            state="PROPOSED_NOT_RUN",
            cells=[dict(id=f"{ident}:{i:04d}", contrast=label, status="NOT_RUN")
                   for i, label in enumerate(contrasts, 1)]))
    return dict(baseline="4a27b175", family_count=15, maximum_primary_contrasts=45,
                implementation_order="EN501-503, field/date inventory, at most two supported mechanisms",
                all_families_must_run=False, prospective_hypotheses_max=2,
                no_new_information_means_no_fit=True, families=rows)


if __name__ == "__main__":
    out = registry()
    path = HERE / "families45.json"
    if path.exists():
        assert json.loads(path.read_text(encoding="utf-8")) == out
    else:
        path.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                        encoding="utf-8", newline="\n")
    print("15 conditional families; maximum 45 primary contrasts; none scored")
