"""check615 with the horizon sale's stated 100% stop (added after the run).

    python -B check615_v2.py <results615.json> <new-receipt.json>

METHOD615 says the horizon sale keeps a stop at a 100% fee-net loss. The frozen
check615.py left that stop out of its rebuilt horizon sale, so it stopped at the
first option that became worthless (SENSEX 2025-07-29, opposite side). Only that
function is replaced here. No stored figure or frozen file changed.
"""
import sys

import check615 as C

R = C.R


def horizon(data, contract, entry, premium, ticks, seconds):
    strike, right = contract.split("-")
    bars = data["series"][(float(strike), right)]
    paid_fee = R.charge(premium, data["buy"])
    end = min(entry + seconds, R.FLAT)
    decided = end
    for now in range(entry + 60, end, 60):
        mark = bars.get(now - 60)
        if mark is None or now - 60 < entry:
            continue
        gross = R.sell_price(mark[1], data["tick"], ticks) * data["lot"]
        if gross - R.charge(gross, data["sell"]) - premium - paid_fee <= -premium:
            decided = now
            break
    for _, bar in R.from_decision(bars, decided, R.LAST_SALE, True):
        price = R.sell_price(bar[0], data["tick"], ticks)
        if price > 0:
            gross = price * data["lot"]
            return gross - R.charge(gross, data["sell"]) - premium - paid_fee
    return -premium - paid_fee


if __name__ == "__main__":
    C.horizon = horizon
    C.main(sys.argv[1], sys.argv[2])
