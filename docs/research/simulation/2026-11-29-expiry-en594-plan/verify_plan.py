"""Check this proposal and saved EN584 receipts, without opening market tapes."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OLD = HERE.parent / "2026-11-29-expiry-en584"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    packet = read(HERE / "families.json")
    ids = [row["id"] for row in packet["families"]]
    assert ids == [f"EN{i}" for i in range(594, 604)]
    assert all(row["status"] == "PROPOSED_NOT_IMPLEMENTED_NOT_SCORED"
               and row["money_now"] is False for row in packet["families"])
    assert packet["capital"]["session_all_in_ceiling_rupees"] == 10000
    assert packet["capital"]["opening_wallet_rupees"] == 30000
    assert packet["capital"]["new_ticket_cap"] is None
    proposal = (HERE / "PROPOSAL.md").read_text(encoding="utf-8")
    assert re.findall(r"^### (EN\d+) —", proposal, re.M) == ids
    for row in packet["families"]:
        assert row["nearest_prior"] and row["question"] and row["next_stage"]
    links = 0
    for path in HERE.glob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+://", target):
                continue
            origin = ROOT / "docs" if path.name == "BANNER.md" else path.parent
            name = target.split("#", 1)[0]
            resolved = (origin / name).resolve()
            generating_receipt = "--write" in sys.argv and resolved == HERE / "plan-check.json"
            assert not name or resolved.is_file() or generating_receipt, (path, target)
            links += 1
    a, f, s, v = [read(OLD / name) for name in
                  ("EN584-results.json", "EN585-results.json", "source-counts.json", "verification.json")]
    e03 = a["benchmark"]["NIFTY"]["E03.2_RAW|0.25|1|0|0"]
    p21 = a["benchmark"]["NIFTY"]["P21_ARCHIVED_THESIS|0.25|1|0|0"]
    pair = a["same_purchase"]["NIFTY"]["0.25|1|0|0"]
    assert e03["net_paise"] == 375005 and p21["net_paise"] == 220357
    assert e03["net_paise"] - p21["net_paise"] == 154648
    assert pair["matched_closed_buys"] == 18 and pair["e032_only_buys"] == 7
    assert pair["p21_only_buys"] == 0 and pair["matched_delta_paise"] == 0
    funnel = {}
    for index, total, absent, funded in (("NIFTY", 76, 60, 14), ("SENSEX", 63, 57, 6)):
        item = f["indices"][index]
        stage = item["stages"]["ordinary"]
        assert item["dates"] == total and item["full_clock_rows"] == total * 120
        assert stage["NO_OBSERVED_THESIS"] == absent and stage["FUNDED"] == funded
        assert sum(stage.values()) == total
        funnel[index] = dict(dates=total, clock_rows=total * 120,
                             ordinary_stages=stage, no_thesis_fraction=absent / total)
    assert len(s["indices"]["NIFTY"]["dates"]) == 76
    fully_rebuilt = sum(row["exact_p21"] for row in s["indices"]["NIFTY"]["dates"].values())
    assert fully_rebuilt == 23
    books = v["benchmark_books"] + v["sleeve_shared_books"] + v["native_m"]["counts"]["m_day_books"]
    orders = v["benchmark_orders"] + v["sleeve_shared_orders"] + v["native_m"]["counts"]["m_native_orders"]
    assert (books, orders) == (4256, 1896)
    assert (1 - Fraction(7, 10)) / 2 == Fraction(3, 20)
    hashes = {}
    for name in ("REPORT.md", "EN584-results.json", "EN585-results.json", "EN586-results.json",
                 "source-counts.json", "verification.json", "DISPOSITIONS.md", "forward-freeze.json"):
        path = OLD / name
        hashes[path.relative_to(ROOT).as_posix()] = sha256(path.read_bytes()).hexdigest()
    out = dict(
        scope="PLAN_METADATA_AND_SAVED_RECEIPTS_ONLY_NOT_MARKET_OR_STRATEGY_VALIDATION",
        families=ids, local_links=links, prior_receipt_hashes=hashes,
        facts=dict(e03_net_paise=e03["net_paise"], p21_net_paise=p21["net_paise"],
                   extra_e03_net_paise=e03["net_paise"]-p21["net_paise"], matched=pair,
                   funnel=funnel, exact_p21_rebuilt=fully_rebuilt,
                   archived_early_only=76-fully_rebuilt, prior_books=books, prior_orders=orders),
        proposal_sha256=sha256((HERE / "PROPOSAL.md").read_bytes()).hexdigest(),
        packet_sha256=sha256((HERE / "families.json").read_bytes()).hexdigest(),
    )
    output = HERE / "plan-check.json"
    if "--write" in sys.argv:
        with output.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(out, handle, indent=2)
            handle.write("\n")
    else:
        assert read(output) == out, "Files changed; preserve and explicitly revise this receipt."
    print(json.dumps(dict(status="PASS", scope=out["scope"], families=len(ids),
                          links=links, proposal_sha256=out["proposal_sha256"])))


if __name__ == "__main__":
    main()
