"""Read only admitted rows from content-bound prior receipts."""
from pathlib import Path
import json
import re

from docs.research.simulation.expiry_replay.protection import protected
from docs.research.simulation.expiry_replay.workflow import digest, read

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
PRE44 = SIM / "2026-11-27-expiry-en486"
PRE45 = SIM / "2026-11-27-expiry-en501"
PRE46 = SIM / "2026-11-28-expiry-en516"


def verified(path, expected):
    if digest(path) != expected:
        raise ValueError(f"Changed archived receipt: {path.name}")
    return path.read_text(encoding="utf-8")


def section(text, keys):
    """Confine selection to an exact, uniquely named ancestor writer section."""
    for depth, key in enumerate(keys, start=1):
        pad = "  " * depth
        start = re.compile(r"^" + pad + re.escape(json.dumps(key)) + r": ([{\[])\n", re.M)
        matches = list(start.finditer(text))
        if len(matches) != 1:
            raise ValueError(f"Missing or ambiguous archived section: {key}")
        marker = matches[0]
        close = "}" if marker[1] == "{" else "]"
        end = re.search(r"^" + pad + re.escape(close) + r",?$", text[marker.end():], re.M)
        if end is None:
            raise ValueError(f"Unterminated archived section: {key}")
        text = text[marker.end():marker.end() + end.start()]
    return text


def day_map(text, dates, depth):
    pad = "  " * depth
    # Include nonempty objects and compact empty ones. The writer indents one
    # level per object, so an inner brace cannot close a date's outer record.
    key = re.compile(r'^' + pad + r'"(\d{4}-\d{2}-\d{2})": (\{|\{\}),?$', re.M)
    rows = {}
    for match in key.finditer(text):
        day, body = match.groups()
        if day not in dates:
            continue
        if body == "{}":
            rows[day] = {}
            continue
        close = re.search(r"^" + pad + r"},?$", text[match.end():], re.M)
        if close is None:
            raise ValueError(f"Unterminated archived date: {day}")
        rows[day] = json.loads("{" + text[match.end():match.end() + close.start()] + "}")
    if rows.keys() != set(dates):
        raise ValueError("Missing archived date rows")
    return rows


def day_list(text, dates, depth):
    pad = "  " * depth
    items = re.compile(r"^" + pad + r"\{\n(.*?)^" + pad + r"},?$", re.M | re.S)
    day_pattern = re.compile(r'^' + pad + r'  "day": "(\d{4}-\d{2}-\d{2})",?$', re.M)
    rows = {}
    for match in items.finditer(text):
        field = day_pattern.search(match[1])
        if field is None:
            raise ValueError("Archived day row is missing identity")
        day = field[1]
        if day in dates:
            rows[day] = json.loads("{" + match[1] + "}")
    if rows.keys() != set(dates):
        raise ValueError("Missing archived day records")
    return rows


def legacy_orders(index, dates):
    if any(protected(index, day) for day in dates):
        raise PermissionError("Protected legacy order row")
    name = f"economic-orders-{index}-P21.json"
    receipt = read(PRE44 / "verification44.json")["raw_members"][name]
    text = verified(PRE44 / "_local" / name, receipt)
    return {arm: day_list(section(text, ("lanes", "RAW_UNITS|BASE", arm, "PRIMARY", "rows")), dates, 6)
            for arm in ("ordinary", "adverse")}


def archived_theses(index, dates):
    if any(protected(index, day) for day in dates):
        raise PermissionError("Protected source row")
    name = f"intent-orders-{index}-P21.json"
    receipt = read(PRE44 / f"intent-{index}-P21.json")["raw_sha256"]
    text = verified(PRE44 / "_local" / name, receipt)
    return day_map(section(text, ("intent_detail",)), dates, 2)


def owner_orders(index, dates, profile="full_remaining"):
    if any(protected(index, day) for day in dates):
        raise PermissionError("Protected owner-budget order row")
    receipt = read(PRE46 / f"budget-{index}-summary.json")["raw_sha256"]
    text = verified(PRE46 / "_local" / f"budget-{index}.json", receipt)
    return {arm: day_list(section(text, (arm, profile, "rows")), dates, 4)
            for arm in ("ordinary", "adverse")}


def reachable(index, dates):
    if any(protected(index, day) for day in dates):
        raise PermissionError("Protected reachability row")
    name = f"opportunity-{index}.json"
    receipt = read(PRE45 / name)["sha256"]
    text = verified(PRE45 / "_local" / name, receipt)
    rows = {}
    for arm in ("ordinary", "adverse"):
        data = day_map(section(text, (arm,)), dates, 2)
        rows[arm] = {day: {
            level: row["0"]["thresholds"][level]["miss_categories"]
            for level in ("20", "50", "100")
        } for day, row in data.items()}
    return rows
