"""Local configuration/install and packet identity checks; no model or market run."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import tomllib

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
MODELS = {"family-planner": "gpt-6.1-sol", "family-verifier": "gpt-6.2-astra", "family-tester": "gpt-6.2-sol"}
VERDICTS = {
    "PROCEED_RESEARCH", "PROCEED_PILOT", "REVISE", "ALIAS_REUSE",
    "DATA_BLOCKED", "SUPPORT_BLOCKED", "RETIRE",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value, name):
    require(isinstance(value, str) and bool(value.strip()), f"Missing {name}")


def string_list(value, name):
    require(isinstance(value, list) and bool(value), f"Missing {name}")
    for item in value:
        nonempty(item, name)


def validate_packets(proposal_path: Path, review_path: Path | None = None):
    proposal = json.loads(proposal_path.read_text(encoding="utf-8"))
    nonempty(proposal.get("document"), "document")
    doc = proposal_path.parent / proposal["document"]
    digest = sha256(doc.read_bytes()).hexdigest()
    require(proposal.get("document_sha256") == digest, "Stale proposal document hash")
    require(proposal.get("wallet_rupees") == 30000, "Revise owner wallet contract explicitly")
    require(proposal.get("session_loss_rupees") == 10000, "Revise session loss contract explicitly")
    require(proposal.get("risk_scope") == "shared_session", "Risk must be shared across session")
    require("candidate_fixed_ticket_cap_rupees" in proposal and
            proposal["candidate_fixed_ticket_cap_rupees"] is None,
            "Candidate must not inherit fixed ticket cap")
    families = proposal.get("families")
    require(isinstance(families, list) and bool(families), "Missing families")
    ids = set()
    for family in families:
        identity = family.get("id")
        nonempty(identity, "family id")
        require(identity not in ids, f"Duplicate family {identity}")
        ids.add(identity)
        for field in ("question", "mechanism", "difference", "data_support", "falsification"):
            nonempty(family.get(field), field)
        for field in ("nearest_prior", "contrasts", "evidence"):
            string_list(family.get(field), field)
    if review_path is not None:
        review = json.loads(review_path.read_text(encoding="utf-8"))
        require(review.get("proposal_document_sha256") == digest, "Review binds different proposal")
        require(review.get("qualified_profit") is False, "Review is not profit qualification")
        records = review.get("families")
        require(isinstance(records, list) and bool(records), "Missing review families")
        reviewed = set()
        for family in records:
            identity = family.get("id")
            require(isinstance(identity, str) and identity in ids, "Unknown review family")
            require(identity not in reviewed, "Duplicate review family")
            reviewed.add(identity)
            require(family.get("verdict") in VERDICTS, "Unknown verdict")
            for field in ("reason", "next_action"):
                nonempty(family.get(field), field)
            for field in ("checked_evidence", "unchecked"):
                string_list(family.get(field), field)
        require(reviewed == ids, "Review omits proposal families")
    return {"families": len(ids), "proposal_sha256": digest,
            "review_checked": review_path is not None, "semantic_review": False}


def check_configuration(personal: Path, model_cache: Path, install=False):
    catalog = json.loads(model_cache.read_text(encoding="utf-8"))
    available = {m["slug"]: m for m in catalog["models"]}
    sources = []
    for name, model in MODELS.items():
        source = ROOT / ".codex" / "agents" / (name + ".toml")
        payload = source.read_bytes()
        definition = tomllib.loads(payload.decode("utf-8"))
        require(set(definition) == {"name", "description", "model",
                                  "model_reasoning_effort", "developer_instructions"},
                f"Unexpected agent configuration keys: {name}")
        require(definition["name"] == name and definition["model"] == model,
                f"Unexpected role/model: {name}")
        require(definition["model_reasoning_effort"] == "high", "Wrong effort")
        for field in ("description", "developer_instructions"):
            nonempty(definition[field], field)
        require(model in available, f"Model not in installed catalog: {model}")
        require("high" in {level["effort"] for level in
                           available[model]["supported_reasoning_levels"]},
                f"High effort unsupported: {model}")
        target = personal / source.name
        require(not target.exists() or target.read_bytes() == payload,
                f"Refusing to overwrite different installed role: {target}")
        sources.append((source, target, payload))
    # Validate documentation links and all definitions before creating any file.
    for path in HERE.glob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if "://" not in link and not link.startswith("#"):
                require((path.parent / link.split("#")[0]).exists(),
                        f"Broken knowledge link in {path.name}: {link}")
    if install:
        personal.mkdir(parents=True, exist_ok=True)
        for source, target, payload in sources:
            if not target.exists():
                with target.open("xb") as handle:
                    handle.write(payload)
    return [{"name": source.stem, "model": MODELS[source.stem], "effort": "high",
             "sha256": sha256(payload).hexdigest(),
             "personal_installed_exact": target.exists() and target.read_bytes() == payload}
            for source, target, payload in sources]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--personal-dir", type=Path, default=Path.home() / ".codex/agents")
    parser.add_argument("--model-cache", type=Path, default=Path.home() / ".codex/models_cache.json")
    parser.add_argument("--proposal", type=Path)
    parser.add_argument("--review", type=Path)
    args = parser.parse_args()
    require(args.review is None or args.proposal is not None, "Review requires proposal")
    if args.proposal:
        require(not args.install, "Keep packet checks separate from installation")
        print(json.dumps(validate_packets(args.proposal, args.review), indent=2))
    else:
        print(json.dumps(check_configuration(args.personal_dir, args.model_cache,
                                             args.install), indent=2))


if __name__ == "__main__":
    main()
