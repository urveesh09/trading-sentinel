"""Build EN_REGISTRY.md / en-registry.json: one line per expiry EN slot.

Sources (read-only, no network): docs/EXPIRY_RESEARCH_*.md, every Markdown file
in the Dev expiry research folders (excluding _local evidence), and git commit
subjects. For each slot it keeps the headings, table rows, list items and
sentences that *lead* with that EN id. "What" prefers a "## ENn — title"
heading, then plan/proposal lines; "result" prefers a single-family commit
subject, then report/disposition/lessons lines with outcome words. The tag is
a keyword hint. en-overrides.json pins rows whose disposition a delivered
report settles (any of tag, what, what_source, result, result_source). This is an index for finding the nearest prior work fast, not a
verdict: open the cited source before relying on a line.

Usage (from Dev root): python docs/agents/family-research/build_en_registry.py
"""
from __future__ import annotations

import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIM = ROOT / "docs" / "research" / "simulation"
OUT_MD = HERE / "EN_REGISTRY.md"
OUT_JSON = HERE / "en-registry.json"
OVERRIDES = HERE / "en-overrides.json"

ID = re.compile(r"\bEN[-_ ]?0*(\d{1,3})\b")
LEAD = re.compile(r"^\s*(?:[|#*>\-+]|\d+\.)*\s*(?:\*\*|`|\[)?\s*EN[-_ ]?0*(\d{1,3})\b")
VARIANT = re.compile(r"^EN\d+\s*[:.,/]\s*\d{1,}|^EN\d+-[A-Z0-9]+\b")
TITLE = re.compile(r"^EN\d+\s*(?:[—–:·-]+|\s)\s*[A-Za-z]")
LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
DEF_FILES = re.compile(r"PLAN|PROPOSAL|AMENDMENT-|ISSUES_|REGISTRATION|RULES|BRIEF|FAMILIES|EXPIRY_RESEARCH|README", re.I)
RES_FILES = re.compile(r"REPORT|STATUS|DISPOSITION|LESSON|ANATOMY|COMPONENT|CHECKPOINT|RESULT|YEAR|AUDIT|DELIVERY", re.I)
OUTCOME = re.compile(r"₹|\bnet\b|loss|\blost\b|loses|gain|profit|DATA_|BLOCKED|ALIAS|RETIRE|PROCEED|REVISE|"
                     r"unavailable|negative|positive|helped|hurt|lagged|trail|beat|reduc|improv|failed|"
                     r"selected zero|no (?:paid|supported)|SCORED|INVALID|inactive|did not", re.I)

TAGS = [  # first match wins
    ("DATA_BLOCKED", r"DATA[_ ](?:BLOCKED|UNAVAILABLE)|SOURCE_GATED|data[- ]blocked|no (?:usable )?data\b"),
    ("SUPPORT_BLOCKED", r"SUPPORT[_ ]BLOCKED|support[- ]blocked"),
    ("ALIAS", r"\bALIAS|\balias(?:es|ed)?\b|duplicate of|identical (?:orders|trades|economics)|same orders"),
    ("RETIRED", r"\bRETIRE|retired|stop (?:this|that) branch|exhausted"),
    ("NOT_TESTED", r"not tested|unopened|deferred|parked|not run|unscored|registration only|count[- ]only|"
                   r"unallocated|conditional slot|selected zero|no (?:paid|supported) (?:entry|action)"),
]
POS = re.compile(r"\b(gain(?:ed|s)?|improv(?:ed|es)|helped|positive|beat|better|earned|lead|stays positive)\b|\+₹?\d", re.I)
NEG = re.compile(r"\b(los(?:t|es|ing)|loss|negative|hurt|worse|lagged|trail(?:s|ed)?|failed|defeat(?:ed)?|"
                 r"weak(?:er|ness)?|reversed)\b|[−-]₹\d", re.I)


def clean(text: str, limit: int = 230) -> str:
    text = LINK.sub(r"\1", text)
    text = re.sub(r"[*`]|<[^>]+>", "", text)
    text = re.sub(r"^\s*(?:[#>\-+|]|\d+\.)+\s*", "", text)
    text = re.sub(r"\s*\|\s*", " | ", text).strip(" |")
    text = re.sub(r"\s+", " ", text)
    return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0] + "…"


def units(text: str):
    """Yield (unit, is_heading). Rows, headings and list items stay whole."""
    para = []
    for line in text.splitlines() + [""]:
        s = line.strip()
        block = s.startswith(("|", "#", "- ", "* ", "+ ")) or re.match(r"\d+\.\s", s)
        if block or not s:
            if para:
                for sentence in re.split(r"(?<=[.;])\s+(?=[A-Z*`\[])", " ".join(para)):
                    yield sentence, False
                para = []
            if s and not re.fullmatch(r"\|?[\s:|-]+\|?", s):
                yield s, s.startswith("#")
        else:
            para.append(s)


def sources():
    files = sorted((ROOT / "docs").glob("EXPIRY_RESEARCH_*.md"))
    files += sorted(p for p in SIM.glob("*expiry*/**/*.md") if "_local" not in p.parts)
    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if RES_FILES.search(path.name):
            kind = "res"
        elif DEF_FILES.search(path.name) or path.parent.name.endswith(("-plan", "-proposal")):
            kind = "def"
        else:
            kind = "res"
        if re.search(r"REVIEW", path.name, re.I):
            kind = "rev"
        for unit, heading in units(text):
            yield rel, kind, unit, heading
    log = subprocess.run(["git", "log", "--all", "--date=short", "--format=%h%x1f%ad%x1f%s"],
                         cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    for line in reversed(log.splitlines()):  # oldest first
        parts = line.split("\x1f")
        if len(parts) == 3:
            sha, day, subject = parts
            yield f"commit {sha} ({day})", "commit", re.sub(r"^[\w-]+:\s*", "", subject), False


def tag(texts):
    joined = " ".join(texts)
    for name, pattern in TAGS:
        if re.search(pattern, joined, re.I):
            return name
    pos, neg = len(POS.findall(joined)), len(NEG.findall(joined))
    if pos and neg:
        return "MIXED" if min(pos, neg) * 2 >= max(pos, neg) else ("POSITIVE_LEAD" if pos > neg else "NEGATIVE")
    return "POSITIVE_LEAD" if pos else "NEGATIVE" if neg else "UNCLEAR"


def main():
    slots = defaultdict(lambda: defaultdict(list))
    mentions = defaultdict(set)
    for src, kind, unit, heading in sources():
        ids = {int(n) for n in ID.findall(unit)}
        if not ids:
            continue
        for n in ids:
            mentions[n].add(src.split(" (")[0])
        if not LEAD.match(unit):
            continue
        text = clean(unit)
        for n in {int(x) for x in ID.findall(unit[:40])}:
            slots[n][kind].append((src, text, heading))

    rows = []
    for n in sorted(set(slots) | set(mentions)):
        s = slots[n]
        good = lambda x: len(x[1]) > 25 and not VARIANT.match(x[1])
        commits = [x for x in s["commit"] if len(set(ID.findall(x[1]))) == 1] or s["commit"]
        titles = [x for x in s["def"] + s["res"] + s["rev"] if x[2] and TITLE.match(x[1])]
        defs = [x for x in s["def"] if good(x) and not x[2]]
        res = [x for x in s["res"] if good(x) and not x[2]]
        outcome = [x for x in res if OUTCOME.search(x[1])]
        what = (titles or defs or res or s["rev"] or [None])[0]
        result = (commits[-1:] or outcome[-1:] or res[-1:] or [None])[0]
        if result and what and result[1] == what[1]:
            result = None
        folders = sorted({m.split("/")[3] for m in mentions[n] if m.startswith("docs/research/simulation/")})
        rows.append(dict(
            id=f"EN{n}", number=n, tag=tag([result[1]]) if result else "NO_RESULT_LINE",
            what=what[1] if what else "", what_source=what[0] if what else "",
            result=result[1] if result else "", result_source=result[0] if result else "",
            first_folder=folders[0] if folders else "", mention_files=len(mentions[n]),
        ))

    pinned = json.loads(OVERRIDES.read_text(encoding="utf-8")) if OVERRIDES.exists() else {}
    unknown = set(pinned) - {r["id"] for r in rows}
    if unknown:
        raise ValueError(f"Override for an unknown slot: {sorted(unknown)}")
    for r in rows:
        r.update(pinned.get(r["id"], {}))

    OUT_JSON.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    counts = Counter(r["tag"] for r in rows)
    short = lambda p: p.replace("docs/research/simulation/", "").replace("docs/", "")
    cell = lambda t: (t or "—").replace("|", "/")
    lines = [
        "# EN slot registry (generated)",
        "",
        f"Generated by `build_en_registry.py` from {len(rows)} EN ids in Dev expiry research Markdown and",
        "git commit subjects. **Regenerate after every round; do not hand-edit.** Pin settled rows in",
        "[en-overrides.json](en-overrides.json). Judgment and lessons live",
        "in [EN_LESSONS.md](EN_LESSONS.md). Lines are picked by heuristics and tags are keyword hints:",
        "open the source before citing a line. The tag is read from the result line only; UNCLEAR means",
        "that line has no outcome words, not that the slot was untested. Money signs inside tables are",
        "not parsed: a scored row with negative totals can still be tagged by its words.",
        "",
        "Tags: " + ", ".join(f"{k} {v}" for k, v in counts.most_common()) + ".",
        "Search: `grep -i \"retest\\|stall\" docs/agents/family-research/EN_REGISTRY.md`.",
        "",
        "| EN | Tag | What it was | Result / disposition | Result source |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| {r['id']} | {r['tag']} | {cell(r['what'])} | {cell(r['result'])} | "
                     f"{cell(short(r['result_source'] or r['what_source']))} |")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    numbers = {r["number"] for r in rows}
    print(json.dumps({"slots": len(rows), "tags": counts, "max": max(numbers),
                      "missing": [n for n in range(1, max(numbers) + 1) if n not in numbers],
                      "no_what": sum(not r["what"] for r in rows),
                      "no_result": sum(not r["result"] for r in rows)}))


if __name__ == "__main__":
    main()
