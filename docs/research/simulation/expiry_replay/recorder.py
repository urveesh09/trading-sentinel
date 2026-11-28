"""Pure reader for a sealed Sentinel TR01 kite-full-v1 export."""
from array import array
from hashlib import sha256
from pathlib import Path
import json
import lzma
import struct

import numpy as np

RECORD = struct.Struct(">qH")
U32 = struct.Struct(">I")
LEVEL = struct.Struct(">IIH")


def chunks(file, *, allow_partial=False):
    manifest = json.loads(file.path.read_text(encoding="utf-8"))
    if manifest.get("format", "kite-full-v1") != "kite-full-v1":
        raise ValueError("Recorder format is not kite-full-v1")
    if not manifest.get("complete") and not allow_partial:
        raise ValueError("Partial recording needs explicit allowance")
    rows = manifest["chunks"]
    if not isinstance(rows, dict):
        names = [r.get("name") or r.get("file") for r in rows]
        if len(names) != len(set(names)):
            raise ValueError("Duplicate recorder chunks")
        rows = dict(zip(names, rows, strict=True))
    if not rows:
        raise ValueError("No recorder chunks")
    for name, row in sorted(rows.items()):
        if not name or Path(name).name != name or not name.endswith(".bin.xz"):
            raise ValueError("Invalid recorder chunk filename")
        path = file.path.parent / name
        if path.resolve().parent != file.path.parent.resolve():
            raise ValueError("Recorder chunk escapes sealed export")
        yield path, row


def decode(file, selected, *, allow_partial=False):
    store = {}
    for path, meta in chunks(file, allow_partial=allow_partial):
        packed = path.read_bytes()
        if sha256(packed).hexdigest() != meta["sha256"]:
            raise ValueError(f"Recorder manifest hash mismatch: {path.name}")
        raw = lzma.decompress(packed)
        pos = n = 0
        while pos < len(raw):
            recv, length = RECORD.unpack_from(raw, pos)
            pos += RECORD.size
            end = pos + length
            if length < 8 or end > len(raw):
                raise ValueError("Truncated recorder packet")
            token = U32.unpack_from(raw, pos)[0]
            if token in selected:
                kind = selected[token]["type"]
                minimum = 32 if kind == "INDEX" else 184
                if length >= minimum:
                    _append(store, token, kind, recv, raw, pos)
            pos = end
            n += 1
        if n != meta["records"]:
            raise ValueError(f"Recorder chunk record count mismatch: {path.name}")
    output = {}
    for token, data in store.items():
        for field, values in data.items():
            a = np.asarray(values)
            output[f"{token}_{field}"] = a.reshape(-1, 5) if field in ("bp", "bq", "ap", "aq") else a
    return output


def _append(store, token, kind, recv, raw, start):
    data = store.get(token)
    option = kind in ("CE", "PE")
    if data is None:
        data = dict(recv=array("q"), exch=array("q"), ltp=array("d"))
        if option:
            data.update(bp=array("d"), bq=array("q"), ap=array("d"), aq=array("q"))
        store[token] = data
    seg = token & 0xff
    divisor = 10**7 if seg == 3 else 10**4 if seg == 6 else 100
    data["recv"].append(recv)
    data["exch"].append(U32.unpack_from(raw, start + (28 if kind == "INDEX" else 60))[0])
    data["ltp"].append(U32.unpack_from(raw, start + 4)[0] / divisor)
    if option:
        for side, offset in (("b", 64), ("a", 124)):
            for i in range(5):
                qty, price, _ = LEVEL.unpack_from(raw, start + offset + i * 12)
                data[side + "p"].append(price / divisor)
                data[side + "q"].append(qty)
