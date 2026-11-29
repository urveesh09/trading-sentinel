"""Check planning facts and local links without reading a market tape or sealed date."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SIM = HERE.parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    packet = read(HERE / "families.json")
    ids = [f["id"] for f in packet["families"]]
    assert ids == [f"EN{n}" for n in range(584, 594)]
    assert all(f["money_now"] is False for f in packet["families"])
    assert packet["status"] == "PROPOSED_NOT_IMPLEMENTED_NOT_SCORED"
    assert packet["external_review"] == "WAIVED_BY_OWNER_THIS_TURN"
    proposal = (HERE / "PROPOSAL.md").read_text(encoding="utf-8")
    assert re.findall(r"^### (EN\d+) —", proposal, re.M) == ids
    assert packet["capital"]["new_ticket_clamp"] is None
    assert packet["capital"]["session_all_in_loss_ceiling_rupees"] == 10000

    checked_links = 0
    for file in HERE.glob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+://", target):
                continue
            # BANNER is pasted into docs/*.md, so links originate at docs/.
            origin = ROOT / "docs" if file.name == "BANNER.md" else file.parent
            path = target.split("#", 1)[0]
            assert not path or (origin / path).resolve().is_file(), (file.name, path)
            checked_links += 1

    inputs = {}
    facts = {}
    for index in ("NIFTY", "SENSEX"):
        p = SIM / "2026-11-27-expiry-en501" / f"economics-{index}.json"
        q = SIM / "2026-11-28-expiry-en516" / f"budget-{index}-summary.json"
        inputs[str(p.relative_to(ROOT))] = sha256(p.read_bytes()).hexdigest()
        inputs[str(q.relative_to(ROOT))] = sha256(q.read_bytes()).hexdigest()
        a, b = read(p), read(q)
        facts[index] = {}
        for arm in ("ordinary", "adverse"):
            old = a["proxy"]["common"][arm]["summary"]
            full = b["results"][arm]["full_remaining"]
            facts[index][arm] = {
                "legacy_net_paise": old["net"],
                "legacy_without_best_paise": old["without_top"]["1"],
                "legacy_without_best_two_paise": old["without_top"]["2"],
                "legacy_funded_dates": old["filled_dates"],
                "dates": old["dates"],
                "full_net_paise": full["net"],
                "full_2026_net_paise": full["per_year"]["2026"],
                "full_without_best_two_paise": full["without_top"]["2"],
                "max_reserved_paise": full["peak"],
            }
            assert full["peak"] <= 1000000
    assert [facts["NIFTY"][a]["legacy_net_paise"] for a in ("ordinary", "adverse")] == [485848, 468689]
    assert [facts["NIFTY"][a]["full_2026_net_paise"] for a in ("ordinary", "adverse")] == [-2235921, -2328250]
    assert [facts["SENSEX"][a]["full_without_best_two_paise"] for a in ("ordinary", "adverse")] == [1242857, 1326530]
    sx_path = SIM / "2026-11-29-expiry-en582" / "EN582-results.json"
    sx = read(sx_path)
    assert sx["verdict"] == "SIGN_ONLY" and sx["sensex_pass"] is False
    inputs[str(sx_path.relative_to(ROOT))] = sha256(sx_path.read_bytes()).hexdigest()
    n_rate = facts["NIFTY"]["ordinary"]["legacy_funded_dates"] / 109
    s_rate = facts["SENSEX"]["ordinary"]["legacy_funded_dates"] / 63
    out = dict(
        scope="PLAN_METADATA_AND_SAVED_RECEIPT_CHECK_ONLY_NOT_RAW_MARKET_VALIDATION",
        families=ids, local_links=checked_links, receipt_hashes=inputs,
        saved_proxy_facts=facts,
        years_at_52_expiries_per_index=dict(pooled=20/(52*(n_rate+s_rate)),
                                          nifty=20/(52*n_rate), sensex=20/(52*s_rate)),
        proposal_sha256=sha256((HERE / "PROPOSAL.md").read_bytes()).hexdigest(),
    )
    output = HERE / "plan-check.json"
    if "--write" in sys.argv:
        with output.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(out, handle, indent=2)
            handle.write("\n")
    else:
        assert read(output) == out, "Planning files/receipts changed; preserve the old check before revising."
    print(json.dumps(dict(status="PASS", scope=out["scope"], families=len(ids),
                          local_links=checked_links, proposal_sha256=out["proposal_sha256"])))


if __name__ == "__main__":
    main()
