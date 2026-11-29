"""Planning metadata and saved receipt checks only; no market tape or replay."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OLD = HERE.parent / "2026-11-29-expiry-en594"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    packet = read(HERE / "families.json")
    ids = [item["id"] for item in packet["families"]]
    assert ids == [f"EN{i}" for i in range(604, 614)]
    assert packet["expiry_only"] is True and packet["external_review"] == "WAIVED_BY_OWNER"
    assert packet["capital"] == dict(wallet_rupees=30000, session_all_in_limit_rupees=10000,
                                      new_ticket_cap=None)
    for item in packet["families"]:
        assert item["status"] == "PROPOSED_NOT_IMPLEMENTED_NOT_SCORED"
        assert item["money_now"] is False and item["nearest_prior"] and item["next_stage"]
    text = (HERE / "PROPOSAL.md").read_text(encoding="utf-8")
    assert re.findall(r"^### (EN\d+) —", text, re.M) == ids
    links = 0
    for doc in HERE.glob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+://", target):
                continue
            origin = ROOT / "docs" if doc.name == "BANNER.md" else doc.parent
            name = target.split("#", 1)[0]
            resolved = (origin / name).resolve()
            generating = "--write" in sys.argv and resolved == HERE / "plan-check.json"
            assert not name or resolved.is_file() or generating, (doc.name, target)
            links += 1
    phase = read(OLD / "EN597-results.json")
    cross = read(OLD / "EN596-cross.json")
    entries = read(OLD / "EN598-599-results.json")["profiles"]
    counts = read(OLD / "EN594-results.json")["indices"]
    v = read(OLD / "recompute-entries.json")
    assert phase["admitted_dates"] == 13 and phase["union"]["episodes"] == 27
    assert phase["union"]["seen_by_phase0"] == 7
    assert phase["union"]["number_of_phases_seeing_an_episode"]["1"] == 16
    phase_split = {}
    for index in ("NIFTY", "SENSEX"):
        episodes = [row for row in phase["episodes"] if row["date"].startswith(index + "-")]
        multiple = [row for row in episodes if len(row["phases"]) >= 2]
        phase_split[index] = dict(union=len(episodes), dates=len({r["date"] for r in episodes}),
                                  multiple=len(multiple), multiple_dates=len({r["date"] for r in multiple}))
    assert phase_split["NIFTY"] == dict(union=22, dates=8, multiple=9, multiple_dates=5)
    assert phase_split["SENSEX"] == dict(union=5, dates=2, multiple=2, multiple_dates=1)
    assert cross["source_matches_archive_on_dates"] == 63
    assert cross["summary"]["source_1250"]["dates"] == 6
    assert cross["summary"]["no_source_ceiling"]["dates"] == 57
    assert cross["summary"]["owner_10000"] == cross["summary"]["no_source_ceiling"]
    assert counts["NIFTY"]["date_split"]["SIGNAL_IN_WINDOW"] == 23
    assert counts["NIFTY"]["dates"] == 76
    morning = entries["EN598_MORNING"]
    a, b = [morning["scenarios"][key] for key in ("0.25|1|0|0", "0.25|1|0|1")]
    assert (a["net"], b["net"], b["net_without_two_best_dates"]) == (827392, 199476, -483605)
    assert morning["by_parent_activity"]["B"]["dates_without_one"] == -198258
    assert v["en584_reference"]["net_paise_primary_a"] == 375005
    assert v["en584_reference"]["mismatching_books"] == []
    inputs = {}
    for name in ("REPORT.md", "EN594-results.json", "EN595-results.json", "EN596-cache.json",
                 "EN596-cross.json", "EN597-results.json", "EN598-599-results.json",
                 "recompute-entries.json", "verification.json", "table-parity.json"):
        path = OLD / name
        inputs[path.relative_to(ROOT).as_posix()] = sha256(path.read_bytes()).hexdigest()
    out = dict(
        scope="PLAN_METADATA_AND_SAVED_RECEIPTS_ONLY_NOT_MARKET_OR_STRATEGY_VALIDATION",
        families=ids, links=links, prior_receipt_hashes=inputs,
        facts=dict(nifty_dates=76, nifty_no_afternoon_signal=76-23,
                   phase_dates=13, retrospective_phase_union=phase["union"],
                   retrospective_phase_split=phase_split,
                   cross_count_summary=cross["summary"],
                   morning_a_paise=a["net"], morning_b_paise=b["net"],
                   morning_b_without_best_two_paise=b["net_without_two_best_dates"],
                   morning_b_no_eventual_e03_signal_paise=-198258),
        proposal_sha256=sha256((HERE / "PROPOSAL.md").read_bytes()).hexdigest(),
        packet_sha256=sha256((HERE / "families.json").read_bytes()).hexdigest(),
    )
    result = HERE / "plan-check.json"
    if "--write" in sys.argv:
        with result.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(out, handle, indent=2)
            handle.write("\n")
    else:
        assert read(result) == out, "Planning inputs changed; preserve the old receipt before revision."
    print(json.dumps(dict(status="PASS", scope=out["scope"], families=len(ids),
                          links=links, proposal_sha256=out["proposal_sha256"])))


if __name__ == "__main__":
    main()
