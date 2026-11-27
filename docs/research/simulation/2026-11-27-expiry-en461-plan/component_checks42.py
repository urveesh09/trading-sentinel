"""Isolated target-unit check and exact funded-path aliases, without new scores."""
import ast
from hashlib import sha256
import gzip
import json
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name("2026-11-27-expiry-en446")


def main():
    target = HERE / "component-checks42.json"
    assert not target.exists()
    index = json.loads((OLD/"learn-index.json").read_text())
    receipt = json.loads((OLD/"verification.json").read_text())
    aliases = {}
    with ZipFile(OLD/"_local"/receipt["archive"]) as z:
        for horizon, suffix in ((20, "0004"), (40, "0006")):
            objects = []
            for key in (f"SENSEX|EN450:{suffix}", f"SENSEX|CTL450_DIRECT_{horizon}"):
                rec = index[key]
                raw = z.read(rec["sha256"]+".json.gz")
                assert sha256(raw).hexdigest() == rec["sha256"]
                objects.append(json.loads(gzip.decompress(raw)))
            equality = {key: objects[0]["paths"][key] == objects[1]["paths"][key] for key in objects[0]["paths"]}
            assert equality["ADMITTED|PRIMARY"] and equality["ADMITTED|FLOOR20000"]
            aliases[str(horizon)] = equality
    tree = ast.parse((OLD/"learn41.py").read_text())
    fn = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "component")
    env = {"np": np}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "archived-component", "exec"), env)
    t = SimpleNamespace(x=np.array([[10000., 0, 0, 0], [10002., 0, 0, 0]]))
    # Paise. Fill prices already contain execution spread. Actual two-order fees=2000.
    a = SimpleNamespace(lot=50, beta=.5, side=1, cost=3000)
    o = SimpleNamespace(filled=0, sold=1, buy=100.2, sell=101., net=2000)
    values = env["component"](t, a, o)
    assert abs(sum(values[:2])-4000) < 1e-8
    assert abs(values[2]-2000) < 1e-8
    subtract_full_C = sum(values[:2])-a.cost
    subtract_actual_fee = sum(values[:2])-values[2]
    assert abs(subtract_actual_fee-o.net) < 1e-8
    assert abs((subtract_actual_fee-subtract_full_C)-1000) < 1e-8
    result = dict(scope="exact path aliases plus forecast-target bookkeeping fixture, not a new historical model fit",
                  aliases=aliases,
                  fixture_paise=dict(post_spread_fill_gain=sum(values[:2]), actual_fees=values[2], actual_net=o.net,
                                     known_full_friction_C=a.cost, full_C_subtraction=subtract_full_C,
                                     fee_only_subtraction=subtract_actual_fee,
                                     excess_cost_before_calibration=1000),
                  interpretation="EN450 component sums are fill-to-fill gains already net of modeled spread. Subtracting a full spread-plus-fee C adds a spread cushion before calibration. Do not call it an unbiased net forecast. Calibration offsets may absorb an average; no cash ledger error or rescued candidate is claimed.")
    target.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
