"""Independently reconstruct the futures transition state and decompose paid lead books."""
from collections import Counter, defaultdict

import numpy as np

from action41 import C, value_episodes
from common41 import ARMS, HERE, OUT, R, sha, tapes
from deterministic41 import volumes

LEADS = ("NIFTY|EN448:0001", "NIFTY|EN448:0005", "SENSEX|EN450:0004", "SENSEX|EN450:0006",
         "SENSEX|CTL450_DIRECT_40")


def independent_episodes(t, v, life):
    f = t.f[:, :4]
    available = np.isfinite(f[:, 1:4]).all(axis=1) & np.isfinite(v) & (v > 0)
    qty = np.where(available, v, 0.)
    won = np.cumsum(qty)
    paid = np.cumsum(np.where(available, qty*np.sum(f[:, 1:4], axis=1)/3., 0.))
    atr = [max(hi-lo, abs(old-hi), abs(old-lo)) if np.isfinite([hi, lo, old]).all() else np.nan
           for hi, lo, old in zip(f[1:, 1], f[1:, 2], f[:-1, 3], strict=True)]
    episodes = []
    k = 21
    while k < t.n:
        if not (780 <= t.minute[k] <= 885 and available[k] and t.minute[k]-t.minute[k-21] == 21 and
                won[k] > 0 and np.isfinite(atr[k-21:k-1]).all()):
            k += 1
            continue
        center, width = paid[k]/won[k], np.mean(atr[k-21:k-1])
        displacement = f[k, 3]-center
        if width <= 0 or abs(displacement) <= width:
            k += 1
            continue
        direction = 1 if displacement > 0 else -1
        edge = center+direction*width
        con = None
        fail = None
        outside = 0
        end = k+1
        while end < t.n and t.minute[end] <= 885 and int(t.minute[end])-int(t.minute[k]) <= life:
            if not available[end] or t.minute[end]-t.minute[end-1] != 1:
                end += 1
                break
            if direction*(f[end, 3]-edge) > 0:
                outside += 1
                if outside == 2 and con is None:
                    con = end
            else:
                outside = 0
                if direction*(f[end, 3]-f[end-1, 3]) < 0 and fail is None:
                    fail = end
            end += 1
        episodes.append((k, direction, con, fail, center, width))
        k = end
    return episodes


def check_events(panel):
    stats = Counter()
    vlo = volumes()[0]
    for key, t in panel.items():
        v = vlo[key][0]
        for lifetime in (5, 10, 20):
            expected = independent_episodes(t, v, lifetime)
            current = value_episodes(t, lifetime, v)
            assert len(expected) == len(current), (key, lifetime, len(expected), len(current))
            for a, b in zip(expected, current, strict=True):
                assert a[:4] == tuple(b[k] for k in ("origin", "side", "ACCEPTANCE", "REJECTION")), (key, a, b)
                np.testing.assert_allclose(a[4:], [b["anchor"], b["atr"]], atol=8e-9, rtol=0)
                stats["origins"] += 1
                stats["acceptances"] += a[2] is not None
                stats["rejections"] += a[3] is not None
            stats["lifetime_by_index_date"] += 1
    return stats


def financial_cause(book, u, panel):
    total = Counter()
    by_side = defaultdict(Counter)
    dates = {}
    for row in book["days"]:
        if not row["campaigns"]:
            continue
        t = panel[u, row["day"]]
        dates[t.day] = row["net"]
        by = {x[0]: x[3] for x in row["decisions"] if x[2] == "BUY_INTENT"}
        buy = {o["key"]: o for o in row["orders"] if o["kind"] == "BUY"}
        total["funded_campaigns"] += len(buy)
        for out in row["orders"]:
            if out["kind"] != "SELL":
                continue
            a, start = by[out["key"]], buy[out["key"]]
            d = a["side"]*(t.x[out["bar"], 0]-t.x[start["bar"], 0])
            gross = out["gross"]-start["gross"]
            charges = out["fee"]+start["fee"]
            net = gross-charges
            total.update({"closed": 1, "gross_open_to_open_after_spread": gross,
                          "actual_charges": charges, "closed_net": net,
                          "direction_positive_and_net_nonpositive": d > 0 and net <= 0,
                          "gross_positive_and_net_nonpositive": gross > 0 >= net})
            by_side["call" if a["side"] == 1 else "put"].update({"campaigns": 1, "net": net})
    return dict(attribution=total, by_side=by_side, funded_day_net=dates)


def main():
    p = HERE / "anatomy.json"
    assert not p.exists()
    index = R.read(HERE / "learn-index.json")
    tape = tapes()
    events = check_events(tape)
    terms, records = {}, {}
    for key in LEADS:
        item = index[key]
        path = OUT / item["file"]
        assert item["sha256"] == sha(path)
        data = R.read(path)["paths"]["ADMITTED|PRIMARY"]["arms"]
        records[key] = data
        terms[key] = {arm: financial_cause(z, key.split("|")[0], tape) for arm, z in zip(ARMS, data, strict=True)}
    decomp = records["SENSEX|EN450:0006"]
    direct = records["SENSEX|CTL450_DIRECT_40"]
    for a, b in zip(decomp, direct, strict=True):
        assert a == b
    R.atomic(p, dict(independent_value_transitions=events, lead_attribution=terms,
                     sensex_40m_decomposition_and_direct_wallet_exact_equality=True))
    print(dict(events), flush=True)


if __name__ == "__main__":
    main()
