"""A synthetic TR01 recorder day for EN648's tests (invented prices, no real date, no real export).

The index climbs steadily into 13:40 with one short pullback, so E03.2's signal() fires once, at 13:40:00 on the bar
that ended then. Options expire that day; their depth is designed so each picker rule can be tested.
"""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import lzma
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent.parent.parent / "python-engine"))
import tick_recorder as TR  # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
DAY = "2026-12-08"
BASE = 24000.0
INDEX_TOKEN = TR.INDEX_TOKENS["NIFTY 50"][0]
FUT_TOKEN = 7000 * 256 + 2
CUE = 13 * 3600 + 40 * 60                                  # the bar that ends 13:40:00 completes the pattern
LOT = 65
H = [0, 10, 20, 30, 40, 50, 60, 70, 80, 66, 76]


def tok(n):
    return n * 256 + 2


def ns(sec, day=DAY):
    d = datetime.fromisoformat(day).replace(tzinfo=IST)
    return int((d + timedelta(seconds=sec)).timestamp() * 1e9)


def index_packet(token, ltp):
    p = bytearray(32)
    struct.pack_into(">IIIIIIII", p, 0, token, round(ltp * 100), 0, 0, 0, 0, 0, 0)
    return bytes(p)


def full_packet(token, ltp, volume, bids, asks):
    p = bytearray(184)
    struct.pack_into(">II", p, 0, token, round(ltp * 100))
    struct.pack_into(">I", p, 16, volume)
    for i, (price, qty) in enumerate(bids[:5]):
        struct.pack_into(">IIH", p, 64 + 12 * i, qty, round(price * 100), 1)
    for i, (price, qty) in enumerate(asks[:5]):
        struct.pack_into(">IIH", p, 64 + 60 + 12 * i, qty, round(price * 100), 1)
    return bytes(p)


def closes_by_minute():
    """Index close of every minute that starts at `sec`: flat chop until 13:28, then the designed climb, then drift."""
    out = {}
    start = 12 * 3600 + 47 * 60
    price = BASE - 10
    for sec in range(start, 15 * 3600 + 31 * 60, 60):
        if sec < CUE - 12 * 60:
            price = BASE - 10 + (1.0 if ((sec - start) // 60) % 2 else -1.0)
        elif sec == CUE - 12 * 60:
            price = BASE - 10
        elif sec < CUE:
            price = BASE + H[(sec - (CUE - 11 * 60)) // 60]
        else:
            price = BASE + H[-1] + 4.0 * ((sec - CUE) // 60 + 1)              # keeps climbing after the cue
        out[sec] = price
    return out


def build_day(root, *, wide_spread_first=False, ask_above_band_first=False, gap=False, fut_offset=3.0, ask_path=None, day=DAY):
    folder = Path(root) / day
    folder.mkdir(parents=True, exist_ok=True)
    closes = closes_by_minute()
    metas = [dict(token=INDEX_TOKEN, exchange="NSE", tradingsymbol="NIFTY 50", underlying="NIFTY 50", type="INDEX", expiry=None,
                  strike=0.0, lot_size=0, tick_size=0.05),
             dict(token=FUT_TOKEN, exchange="NFO", tradingsymbol="NIFTYFUT", underlying="NIFTY", type="FUT", expiry="2026-12-29",
                  strike=0.0, lot_size=LOT, tick_size=0.05)]
    strikes = [24100, 24150, 24200, 24250]
    asks = {24100: 12.0, 24150: 7.0, 24200: 4.0, 24250: 2.0}
    if ask_above_band_first:
        asks[24100] = 25.0
    packets = []
    for i, k in enumerate(strikes):
        for kind in ("CE", "PE"):
            metas.append(dict(token=tok(1000 + i * 2 + (kind == "PE")), exchange="NFO", tradingsymbol=f"NIFTY{day}{k}{kind}", underlying="NIFTY",
                              type=kind, expiry=day, strike=float(k), lot_size=LOT, tick_size=0.05))
    start = 12 * 3600 + 47 * 60
    prev = BASE - 10
    for sec in range(start, 15 * 3600 + 31 * 60, 60):
        c = closes[sec]
        o, h, l = prev, max(prev, c) + 2, min(prev, c) - 2
        for off, px in ((5, o), (20, h), (35, l), (55, c)):
            packets.append((ns(sec + off), index_packet(INDEX_TOKEN, px)))
        for off, px in ((5, o + fut_offset), (20, h + fut_offset), (35, l + fut_offset), (55, c + fut_offset)):
            packets.append((ns(sec + off), full_packet(FUT_TOKEN, px, 1000, [(px - 0.5, 100)], [(px + 0.5, 100)])))
        prev = c
        for i, k in enumerate(strikes):
            ask = asks[k]
            bid = ask - 0.5
            if wide_spread_first and k == 24100:
                bid = ask - 3.0                                                # a 25% spread: the picker must skip it
            for kind in ("CE", "PE"):
                token = tok(1000 + i * 2 + (kind == "PE"))
                a = ask if kind == "CE" else ask + 0.5
                packets.append((ns(sec + 1), full_packet(token, a, 500, [(a - (ask - bid), 650)], [(a, 650), (a + 0.05, 650)])))
    if ask_path:                                                              # designed asks around the cue for the 24100 call
        for off, a in ask_path:
            token = tok(1000)
            packets.append((ns(CUE + off), full_packet(token, a, 600, [(a - 0.5, 650)], [(a, 650), (a + 0.05, 650)])))
    packets.sort(key=lambda r: r[0])
    raw = b"".join(TR.REC.pack(t, len(p)) + p for t, p in packets)
    (folder / "chunk-130000-0.bin.xz").write_bytes(lzma.compress(raw))
    (folder / "instruments.jsonl").write_text("".join(json.dumps(m, sort_keys=True) + "\n" for m in metas), encoding="utf-8")
    events = [dict(at=f"{day}T09:00:00+05:30", event="connected")]
    if gap:
        events += [dict(at=f"{day}T13:30:00+05:30", event="down", code="x"), dict(at=f"{day}T13:32:00+05:30", event="connected")]
    events.append(dict(at=f"{day}T15:41:00+05:30", event="session_end"))
    (folder / "events.jsonl").write_text("".join(json.dumps(e, sort_keys=True) + "\n" for e in events), encoding="utf-8")
    return folder
