"""Save a Claude or Codex family-verifier relay result verbatim next to its proposal packet.

Extracts the REVIEW_MD / REVIEW_JSON blocks from claude-delegate's or codex-delegate's result.json,
writes them unchanged, records relay metadata, updates the local persistent
verifier session file and validates the packets with check_agents.py.
No model call, no network.
"""
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SESSION_FILES = {"claude": ROOT / ".codex" / "claude-verifier-session.json",
                 "codex": ROOT / ".claude" / "codex-verifier-session.json"}
sys.path.insert(0, str(HERE))
from check_agents import validate_packets  # noqa: E402

BLOCK = r"<<<{0}\r?\n(.*?)\r?\n{0}>>>"


def extract(text: str, name: str) -> str:
    found = re.findall(BLOCK.format(name), text, flags=re.S)
    if len(found) != 1:
        raise SystemExit(f"Expected exactly one {name} block, found {len(found)}; review pending")
    return found[0].strip() + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--result", type=Path, required=True, help="relay result.json")
    parser.add_argument("--proposal", type=Path, required=True, help="proposal packet .json")
    parser.add_argument("--round", type=int, required=True)
    parser.add_argument("--reviewer", choices=sorted(SESSION_FILES), default="claude")
    args = parser.parse_args()

    result = json.loads(args.result.read_text(encoding="utf-8"))
    if result.get("status") != "completed":
        raise SystemExit(f"Relay status {result.get('status')!r}; review pending")
    final = result.get("finalMessage") or ""
    review_md = extract(final, "REVIEW_MD")
    review_json = json.loads(extract(final, "REVIEW_JSON"))

    out = args.proposal.resolve().parent
    tag = args.reviewer
    md_path = out / f"{tag.upper()}_REVIEW_R{args.round}.md"
    json_path = out / f"{tag}-review-r{args.round}.json"
    meta_path = out / f"{tag}-verifier-run-r{args.round}.json"
    for path in (md_path, json_path, meta_path):
        if path.exists():
            raise SystemExit(f"Refusing to overwrite {path}; use a new round")

    md_path.write_text(review_md, encoding="utf-8", newline="\n")
    json_path.write_text(json.dumps(review_json, indent=2) + "\n", encoding="utf-8", newline="\n")
    keep = {k: result.get(k) for k in ("status", "sessionId", "resultSubtype", "readOnly",
                                       "readOnlyViolation", "permissionMode", "claudeVersion",
                                       "codexVersion", "threadId", "sandbox", "session",
                                       "model", "effort", "resumed", "totalCostUsd", "numTurns",
                                       "usage")}
    keep["relay_result"] = str(args.result.resolve())
    meta_path.write_text(json.dumps(keep, indent=2) + "\n", encoding="utf-8", newline="\n")

    check = validate_packets(args.proposal, json_path)

    session_id = result.get("sessionId") or result.get("threadId")
    SESSION_FILE = SESSION_FILES[args.reviewer]
    session = {}
    if SESSION_FILE.exists():
        session = json.loads(SESSION_FILE.read_text(encoding="utf-8"))
    if session_id:
        if session.get("sessionId") != session_id:
            session = {"sessionId": session_id, "started": date.today().isoformat(),
                       "reviews": []}
        session["reviews"].append(check["proposal_sha256"])
        SESSION_FILE.parent.mkdir(parents=True, exist_ok=True)
        SESSION_FILE.write_text(json.dumps(session, indent=2) + "\n", encoding="utf-8")

    verdicts = {f["id"]: f["verdict"] for f in review_json["families"]}
    print(json.dumps({"saved": [str(md_path), str(json_path), str(meta_path)],
                      "verdicts": verdicts, "sessionId": session_id,
                      "readOnlyViolation": result.get("readOnlyViolation"),
                      "packet_check": check}, indent=2))


if __name__ == "__main__":
    main()
