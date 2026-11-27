"""Bounded fine-clock feasibility and same-ceiling received-order diagnostics."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

from common45 import HERE, ROUND44, freeze, guard, read, write
from feasibility44 import coverage
from quote44 import DATE, DELAYS, ReceivedAdapter, inputs, minute_intents, score_one
from recorded44 import data24, locked_inputs

SETUP = dict(index="NIFTY", dated_received_session=DATE,
             profiles=["SOURCE_LIMIT","IMMEDIATE_FRESH_CROSS"],
             lookback="Freeze preceding minute setup. Candidate early update requires complete ten-second index, futures and entire observed P21 picker menu.",
             no_value_timed_fit="Earlier independent paid received outcomes are absent.",
             source="P21 locked intent and original limit; one lot, no adds in both received profiles.",
             flat="Adopt parent absolute latest received sale and retain unresolved risk.",
             model_scope="Mechanics on exposed November evidence only.")


def complete_blocks(values):
    present = np.isfinite(values[..., :4]).all(axis=-1)
    return present.reshape((-1,10)+present.shape[1:]).all(axis=1)


def fine_clock(native):
    x = complete_blocks(native.index_obs24)
    f = complete_blocks(native.future_obs24)
    opt = complete_blocks(native.option_obs24)
    end = 33300 + (1+np.arange(len(x)))*10
    valid_period = (end>=13*3600) & (end<15*3600)
    prior = native.minute_tape24
    pre = 400
    side_counts = {}
    for i in np.where(x & f & valid_period)[0]:
        k = np.searchsorted(prior.minute*60, end[i], side="left")-1
        if k < 21 or not np.isfinite(prior.x[k-21:k+1,:4]).all() or not np.isfinite(prior.f[k-21:k+1,:4]).all():
            continue
        close = native.index_obs24[10*i+9,3]
        atm = round(close/50)*50
        required = {(atm+offset*50,side) for offset in range(-pre//50,pre//50+1) for side in (-1,1)}
        available = {(float(a),int(b)) for a,b,p in zip(native.strikes,native.kinds,opt[i],strict=True) if p}
        if required <= available:
            side_counts[int(end[i])] = len(required)
    return dict(entry_intervals=int(valid_period.sum()), complete_index=int(np.count_nonzero(x & valid_period)),
        complete_futures=int(np.count_nonzero(f & valid_period)),
        complete_market=int(np.count_nonzero(x & f & valid_period)),
        complete_option_intervals=int(np.count_nonzero(opt[valid_period])),
        complete_market_prior_warmup_menu_clocks=side_counts)


class ImmediateCross(ReceivedAdapter):
    """Single fresh ask check at the same original ceiling and arrival clock."""
    def buy_ready(self,i,order):
        arrivals = self.now(order["decided"])+self.delay
        now = self.now(i)
        current = self.first(order["plan"]["j"],arrivals,now)
        if current is None:
            return "DROP" if now > arrivals+2 else "WAIT"
        if not self.marketable(current,order["plan"]["limit"]):
            return "DROP"
        self.current = (order,arrivals,current)
        return "READY"


def inventory():
    coverage0 = coverage()
    native, _, _ = inputs()
    _, _, source, refused = minute_intents(native,"P21")
    prereg = read(data24.META)
    unresolved = [s["identity"] for s in prereg["sessions"]
                  if s["identity"]["date"] != DATE]
    return dict(
        received=coverage0,
        fine_nov17=fine_clock(native),
        p21_clock=[dict(clock=s,contract=native.symbols[p["j"]],ceiling=p["limit"]) for s,p in source],
        p21_expression_refusals=refused,
        other_seconds_archive=[dict(index=z["name"],date=z["date"],expiry=z["option_expiry"],
           declared_complete=z["request_windows_complete"],
           reserved=(z["name"],z["date"]) in data24.RESERVED) for z in unresolved],
        retained_ten_second_older="ATM contract traces and prior-action matches do not establish complete chooser/futures warmup.",
        latest_received_probability_model="No multi-expiry joined paid labels.",
        release_or_basket_proof="Zero official receipt/surprise or dated synchronous basket joins in the retained inventory.")


def checks(run_money):
    native, arrays, lookup = inputs()
    out = {}
    for arm,delay in DELAYS.items():
        adapters = (ReceivedAdapter(native,arrays,lookup,delay,"SOURCE_LIMIT"),
                    ImmediateCross(native,arrays,lookup,delay,"IMMEDIATE_FRESH_CROSS"))
        rows = {label:score_one(native,a,lookup,"P21",label,arm,counts_only=not run_money)
                for label,a in zip(SETUP["profiles"],adapters,strict=True)}
        a,b = rows.values()
        if run_money:
            for key in ("plans","orders","packet_fills","risk_peak_paise","net_paise","unresolved"):
                assert a[key] == b[key], (arm,key)
            ref = read(ROUND44/"quote44.json")["results"][f"P21|SOURCE_LIMIT|{arm}"]
            for key in ("net_paise","orders","packet_fills","unresolved"):
                assert a[key] == ref[key], (arm,key)
        else:
            assert a == b
        out[arm] = rows
    return out


def main(command):
    if command == "freeze":
        inv = inventory()
        write(HERE/"feasibility45.json",inv)
        write(HERE/"mechanism-counts.json",checks(False))
        freeze("mechanism",[Path(__file__),HERE/"test_mechanism45.py",HERE/"feasibility45.json",
                    HERE/"mechanism-counts.json",ROUND44/"quote44.py",ROUND44/"quote44.json",Path(data24.__file__)],
               SETUP | dict(inputs=locked_inputs()))
        return
    assert guard("mechanism") == SETUP | dict(inputs=locked_inputs())
    write(HERE/"same-ceiling45.json",checks(True))


if __name__ == "__main__":
    main(sys.argv[1])
