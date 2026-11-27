"""Offline bridge from the archived minute dispatcher into EN421's confirmation journal."""
from contextlib import contextmanager
from pathlib import Path
import sys
from types import ModuleType
from unittest.mock import patch

from capital39 import Ledger

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.with_name("2026-11-26-expiry-en381")))
import replay37 as base

R, P, E = base.R, base.P, base.E
B = P.REG["REF34:B"]
old_risk = E.R


def engine():
    path = Path(E.__file__)
    source = path.read_text(encoding="utf-8")
    rules = (
        ("if st['buys'] >= 6 or cap <= 0:", "if st['buys'] >= 12 or cap <= 0:", 1),
        ("if st['buys'] >= 6 else", "if st['buys'] >= 12 else", 1),
        ("R.pending(b, reservation); st['buys'] += 1", "st['buys'] += 1", 1),
        ("    H25.submitted(t, i, st, o)",
         "    o['order39'] = 'B' + str(st['buys'])\n    if not R.pending(b, o):\n        st['buys'] -= 1\n        return False\n    H25.submitted(t, i, st, o)", 1),
        ("R.release(b, o['reservation']); plan", "R.ready(b, o); plan", 1),
        ("R.release(b, o['reservation'])", "R.release(b, o)", 2),
        ("R.release(st['bank'], o['reservation'])", "R.release(st['bank'], o)", 3),
        ("R.pending(b, o['reservation']); left.append(o)", "R.requeue(b, o); left.append(o)", 1),
        ("        if not valid or not n:\n", "        if not valid or not n:\n", 1),
        ("            st['trace'].append(dict(i=i, event='BUY_REJECT', gid=o['gid']))\n",
         "            R.release(b, o)\n            st['trace'].append(dict(i=i, event='BUY_REJECT', gid=o['gid']))\n", 1),
        ("                    g['adds'] -= 1; g['reprice20']",
         "                    R.release(b, o)\n                    g['adds'] -= 1; g['reprice20']", 1),
        ("j=p['j'], cid=g['cid']))", "j=p['j'], cid=g['cid']), o)", 1),
        ("st['campaigns'] >= settings.get('campaign_limit24', 2)", "len(st['groups']) >= settings.get('campaign_limit24', 2)", 1),
    )
    for old, new, count in rules:
        if source.count(old) != count:
            raise RuntimeError(f"Archived dispatcher seam changed: {old}")
        source = source.replace(old, new)
    module = ModuleType("archived_engine39")
    exec(compile(source, str(path), "exec"), module.__dict__)
    return module


ENGINE = engine()


class Bank:
    """Keep legacy event/mark shapes while the new journal decides risk and spend."""
    def __init__(self, t, mode, slots):
        self.spec = R.L4.spec_of(t)
        self.segment = {"NIFTY": "NFO", "SENSEX": "BFO"}[t.und]
        self.mode, self.slots = mode, slots
        self.fixed = old_risk.paise(self.spec.order)

    def __getattr__(self, name):
        return getattr(old_risk, name)

    def create(self, opening, budget):
        state = old_risk.create(opening, budget)
        state["ledger39"] = Ledger(opening, budget, self.mode, self.slots, self.fixed,
                                   "INHERITED_NORMALIZED_FIXED_VARIABLE", self.segment)
        state["ready39"] = None
        state["peak_open39"] = 0
        state["exits39"] = 0
        return state

    def available(self, b, key):
        ledger = b["ledger39"]
        value = ledger.amounts()[key]
        return value

    def room(self, b):
        return b["budget"] - self.available(b, "used") + (b["ready39"] or 0)

    def free(self, b):
        return self.available(b, "free") + (b["ready39"] or 0)

    def reserve(self, sp, price, count):
        if not count:
            return 0
        # Preserve one fixed buy fee of headroom per pending lot, so any subset
        # can fill and pay the full order fee before the remainder is cancelled.
        return old_risk.reserve(sp, price, 1) * count

    def fit(self, sp, price, room, cash, cap=100000):
        return 0 if price <= 0 else max(0, min(cap, min(room, cash) // self.reserve(sp, price, 1)))

    def check(self, b):
        z = b["ledger39"].amounts()
        assert b["cash"] == b["ledger39"].cash
        assert b["pending"] == z["pending"] + z["pending_exit"] - (b["ready39"] or 0)
        assert b["escrow"] == z["exit_reserve"]
        assert z["used"] <= b["budget"] and z["free"] >= 0
        b["max_committed"] = max(b["max_committed"], z["used"])
        b["min_cash"] = min(b["min_cash"], b["cash"])
        b["peak_open39"] = max(b["peak_open39"], z["open_cost"])

    def pending(self, b, order):
        ledger = b["ledger39"]
        each = order["reservation"] // order["qty"] - self.fixed
        if not ledger.can_buy(order["gid"], order["qty"], each):
            return False
        ledger.record("buy_intent", order["order39"], order["gid"], int(order["qty"]), each)
        b["pending"] += order["reservation"]
        self.check(b)
        return True

    def ready(self, b, order):
        assert b["ready39"] is None
        b["ready39"] = order["reservation"]
        b["pending"] -= order["reservation"]
        self.check(b)

    def requeue(self, b, order):
        assert b["ready39"] == order["reservation"]
        b["ready39"] = None
        b["pending"] += order["reservation"]
        self.check(b)

    def release(self, b, order):
        if b["ready39"] is None:
            b["pending"] -= order["reservation"]
        else:
            assert b["ready39"] == order["reservation"]
            b["ready39"] = None
        b["ledger39"].record("cancel", order["order39"])
        self.check(b)

    def buy(self, b, sp, price, count, metadata, order):
        assert b["ready39"] == order["reservation"]
        b["ready39"] = None
        gross = self.paise(price * count * sp.lot)
        fee = self.fee(sp, price, count, True)
        ledger = b["ledger39"]
        ledger.record("buy_fill", order["order39"], int(count), gross, fee)
        if count < order["qty"]:
            ledger.record("cancel", order["order39"])
        b["cash"] = ledger.cash
        b["premium"] += gross
        b["buy_fees"] += fee
        b["escrow"] += count * self.fixed
        b["events"].append(dict(**metadata, side="BUY", price=price, lots=count, premium=gross, fees=fee,
                                fixed_fee=self.fixed, cash=b["cash"], risk39=ledger.amounts()["used"]))
        self.check(b)

    def sell(self, b, sp, price, count, metadata):
        gross = self.paise(price * count * sp.lot)
        fee = self.fee(sp, price, count, False)
        ledger = b["ledger39"]
        b["exits39"] += 1
        # Under the minute contract each positive later-bar slice is a charged
        # order. Unfilled retries carry the original open exposure and escrow.
        key = f"S{b['exits39']}"
        ledger.record("sell_intent", key, metadata["gid"], int(count))
        ledger.record("sell_fill", key, int(count), gross, fee - self.fixed, self.fixed)
        b["cash"] = ledger.cash
        b["sell_fixed"] += self.fixed
        b["sell_variable"] += fee - self.fixed
        b["escrow"] -= count * self.fixed
        b["events"].append(dict(**metadata, side="SELL", price=price, lots=count, premium=gross, fees=fee,
                                fixed_fee=self.fixed, cash=b["cash"], risk39=ledger.amounts()["used"]))
        self.check(b)


@contextmanager
def bridge(t, mode, slots):
    bank = Bank(t, mode, slots)
    with (patch.object(ENGINE, "R", bank), patch.object(E.I.OLD, "R", bank),
          patch.object(old_risk, "room", bank.room), patch.object(old_risk, "free", bank.free)):
        yield
