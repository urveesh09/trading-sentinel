"""Seal/check proposal identity and local references; not a strategy approval."""
from hashlib import sha256
from pathlib import Path
import json
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PRIOR = HERE.with_name("2026-11-28-expiry-en516")
FAMILIES = ["EN553", "EN522", "EN524", "EN525", "EN527", "EN529",
            "EN536", "EN538", "EN541", "EN542"]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def validate():
    text = (HERE / "FAMILIES48.md").read_text(encoding="utf-8")
    found = re.findall(r"^## \d+\. (EN\d+)", text, flags=re.M)
    assert found == FAMILIES
    old = json.loads((PRIOR / "dispositions46.json").read_text())
    expected = {"UNOPENED_PRIORITY": 7, "PARTIAL_CONTROL_ONLY": 2}
    actual = {key: sum(old[f]["status"] == key for f in FAMILIES if f != "EN553")
              for key in expected}
    assert actual == expected
    links = 0
    for path in HERE.glob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if "://" not in target and not target.startswith("#"):
                assert (path.parent / target.split("#")[0]).exists(), (path.name, target)
                links += 1
    diagnostic = json.loads((HERE / "review48.json").read_text())
    assert diagnostic["registered_options"] == 82 and diagnostic["fixed_reactive_watch_count"] == 2
    assert sum(diagnostic["dispositions"].values()) == 37
    files = {p.name: digest(p) for p in sorted(HERE.iterdir())
             if p.is_file() and p.name != "PROPOSAL48-v2.json"}
    return dict(kind="UNSCORED_PROPOSAL_IDENTITY_NOT_GREEN_LIGHT",
                base_delivery="0e3cd1fb", proposal_revision=2,
                supersedes="PROPOSAL48.json: Windows working-tree newline identity only",
                families=FAMILIES,
                new_ids=["EN553"], resumed_status_counts=actual,
                wallet_rupees=30000, session_loss_rupees=10000,
                risk_scope="shared_session", candidate_fixed_ticket_cap_rupees=None,
                files_sha256=files, local_links_checked=links,
                accepted_delivery_sha256=digest(PRIOR / "delivery46.json"),
                independent_custom_agent_review="PENDING", reserved_outcomes_opened=False,
                pushed=False, deployed=False, production_edit=False)


if __name__ == "__main__":
    manifest = HERE / "PROPOSAL48-v2.json"
    current = validate()
    if "--seal" in sys.argv:
        assert not manifest.exists(), "Preserve proposal identity; revise explicitly"
        manifest.write_text(json.dumps(current, indent=2) + "\n", encoding="utf-8", newline="\n")
    else:
        assert json.loads(manifest.read_text()) == current
    print(f"10 proposed work families; 1 new / 9 resumed; {len(current['files_sha256'])} payloads; no market score")
