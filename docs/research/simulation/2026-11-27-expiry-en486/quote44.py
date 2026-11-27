"""Recompute orders at received depth for fixed November intentions."""
from collections import Counter
from copy import copy, deepcopy
from dataclasses import replace
from pathlib import Path
import math
import sys
from unittest.mock import patch

from common44 import ARMS, HERE, OLD, freeze, guard, read, write
from economic44 import BASE_SPEC, config_rows, isolated_tape, source_map
from recorded44 import metadata, data24, PACKETS, locked_inputs
from economics43 import ENGINE, bridge, old_risk, oracle
from evidence43 import P

import numpy as np
import packet31

DATE = "2026-11-17"
MODES = ("SOURCE_LIMIT", "FIRST_FRESH_ASK_LIMIT", "ONE_REFRESH_SOURCE_CEILING")
DELAYS = dict(ordinary=.25, adverse=3.)
CUTOFF = 15*3600 + 14*60
SETUP = dict(date=DATE, modes=MODES, delays=DELAYS, stale_seconds=2,
             source_lag_seconds=1, first_packet_window_seconds=2,
             refresh="one later fresh packet at least one second after the first nonmarketable arrival",
             expiration="no clock restart; max original arrival + 3 seconds, bounded by original cutoff",
             passive="conservative nonfill; no queue inference",
             quantity="one initial lot; adds disabled uniformly to isolate order policy",
             management="native source-specific policy, only at completed-minute decision cadence",
             sell_deadline="15:14:00 IST absolute packet receipt and recognition deadline",
             opening_paise=3_000_000, loss_bound_paise=800_000,
             charges="legacy normalized proxy; retained snapshots are not broker fills",
             clock_scope="one already examined date; no fresh market confirmation")


def inputs():
    archived = next(d for d in read(OLD/"received43.json")["received"] if d["date"] == DATE)
    native = data24.load_native("NIFTY", DATE)
    ins = {(float(a["strike"]), a["type"]):a for a in metadata(DATE) if a["underlying"] == "NIFTY"
           and a["expiry"] == DATE and a["type"] in ("CE","PE")}
    lookup, quotes = {}, {}
    with np.load(PACKETS/archived["path"], allow_pickle=False) as npz:
        for j,(strike, side) in enumerate(zip(native.strikes, native.kinds, strict=True)):
            instrument = ins[float(strike), "CE" if side == 1 else "PE"]
            token = int(instrument["token"])
            prefix = f"{token}_"
            if prefix+"recv" not in npz:
                continue
            assert instrument["lot_size"] == 65 and instrument["tick_size"] == .05
            lookup[j] = token
            q = {field: npz[prefix+field] for field in ("recv","exch","bp","bq","ap","aq")}
            q["recv"] = (((q["recv"] + 19_800_000_000_000) % 86_400_000_000_000)/1e9)
            q["exch"] = (q["exch"] + 19800) % 86400
            from datetime import datetime
            dt = datetime.fromisoformat(instrument["added_at"])
            assert dt.date().isoformat() == DATE and dt.utcoffset().total_seconds() == 19800
            q["registered"] = dt.hour*3600 + dt.minute*60 + dt.second + dt.microsecond/1e6
            q["token"] = token
            quotes[token] = q
    return native, quotes, lookup


class ReceivedAdapter(packet31.Adapter):
    def __init__(self, native, quotes, mapping, delay, mode):
        super().__init__(native, quotes, mapping, delay, .01)
        self.mode = mode

    def segment(self, j, first, last):
        token = self.mapping.get(j)
        if token is None:
            return
        arr = self.arrays[token]
        timestamps = arr["recv"]
        lo = np.searchsorted(timestamps, max(first,arr["registered"]), side="left")
        hi = np.searchsorted(timestamps, last, side="right")
        for k in range(lo, hi):
            age = timestamps[k]-arr["exch"][k]
            if arr["exch"][k] > 0 and 0 <= age <= 2:
                yield token,k

    def first(self, j, arrival, now):
        return next(self.segment(j, arrival, min(now,arrival+2,CUTOFF)), None)

    def marketable(self,q,limit):
        token,k = q
        return self.walk(self.arrays[token],k,"BUY",1,limit,{})[0] == 1

    def buy_ready(self,i,o):
        if self.mode != "ONE_REFRESH_SOURCE_CEILING":
            return super().buy_ready(i,o)
        j = o["plan"]["j"]
        arrival = self.now(o["decided"])+self.delay
        now = self.now(i)
        first = self.first(j,arrival,now)
        if first and self.marketable(first, o["plan"]["limit"]):
            self.current=(o,arrival,first)
            return "READY"
        if first:
            token,k=first
            refreshed_at=self.arrays[token]["recv"][k]+1
            refresh = next(self.segment(j,refreshed_at,min(now,arrival+3)),None)
            if refresh is not None:
                if self.marketable(refresh,o["plan"]["limit"]):
                    self.current=(o,refreshed_at,refresh)
                    return "READY"
                return "DROP"
        return "DROP" if now > arrival+3 else "WAIT"


def minute_intents(native, source):
    config,settings = config_rows()[source]
    spec=BASE_SPEC(native)
    tape=isolated_tape(native.minute_tape24)
    plans=source_map(tape,config,settings,spec)
    out,refused=[],[]
    with P.scope(tape,settings,config):
        for i,raw in sorted(plans.items()):
            g = ENGINE.G
            if "j" not in raw:
                expression=g.pick(tape,i,raw,"ORIGINAL",settings["initial_cap"],30_000)
                if expression is None:
                    refused.append(dict(clock=int(tape.minute[i])*60,reason="ORIGINAL_CONTRACT_REFUSED"))
                    continue
                raw=dict(raw,**expression)
            plan=ENGINE.H29.entry(tape,i,raw,settings,ENGINE.entry_plan)
            if plan is not None:
                out.append((int(tape.minute[i])*60+1,plan))
            else:
                refused.append(dict(clock=int(tape.minute[i])*60,reason="LEGACY_ENTRY_HOOK_REFUSED"))
    return config,settings,out,refused


def adapted_plans(adapter, unresolved, original):
    plans = {}
    for start, raw in original:
        j,ceiling=raw["j"],raw["limit"]
        clock=start
        limit=ceiling
        if j not in adapter.mapping:
            unresolved.append(dict(clock=clock, reason="CONTRACT_HAS_NO_RECEIVED_PACKETS"))
            continue
        if adapter.mode == "FIRST_FRESH_ASK_LIMIT":
            anchor=next(adapter.segment(j,start+1e-8,start+2),None)
            if anchor is None:
                unresolved.append(dict(clock=clock,reason="NO_FRESH_ASK_WITHIN_WINDOW"))
                continue
            token,k=anchor
            q=adapter.arrays[token]
            ask=next((float(p) for p,n in zip(q["ap"][k],q["aq"][k],strict=True) if p>0 and n>0),math.inf)
            if not math.isfinite(ask) or ask > ceiling:
                unresolved.append(dict(clock=clock,reason="ANCHOR_EXCEEDS_ORIGINAL_CEILING"))
                continue
            clock=math.ceil(q["recv"][k])
            limit=min(ceiling,ask)
        i=int(np.searchsorted(adapter.t.seconds24,clock))
        if i>=adapter.t.n or clock >= raw["r"].end*60:
            unresolved.append(dict(clock=clock,reason="EXPIRED_SOURCE_CLOCK"))
            continue
        plans[i]=dict(raw,i=i,raw22=False,limit=limit,r=replace(raw["r"],flat=min(913,raw["r"].flat)),
                      source_clock44=start,original_ceiling44=ceiling)
    return plans


def binding(native, quotes, lookup, source, mode, delay):
    adapter=copy(quotes)
    adapter.delay=delay
    adapter.mode=mode
    config,settings,original,unavailable=minute_intents(native,source)
    s=deepcopy(settings)
    s.update(initial_lots20="ONE",add=False,r31=dict(quote=True))
    s.pop("r25",None)
    s.get("r29",{}).pop("add29",None)
    plans=adapted_plans(adapter,unavailable,original)
    return adapter,config,s,plans,unavailable


def score_one(native,quotes,lookup,source,mode,arm,counts_only=False):
    delay=DELAYS[arm]
    a,config,s,plans,unavailable=binding(native,quotes,lookup,source,mode,delay)
    if counts_only:
        return dict(plans=len(plans), unavailable=unavailable,
                    clocks=[dict(minute=int(a.now(i)//60),token=lookup[plan["j"]]) for i,plan in plans.items()])
    hooks=ENGINE.H29
    spec=BASE_SPEC(a.t)
    with (P.scope(a.t,s,config),a.scope(),bridge(a.t,"FIFO_LOT",1),
          patch.object(hooks,"policy_due",lambda t,i,st,_: i in plans or int(a.now(i))%60 == 1),
          patch.object(hooks,"sell_ready",lambda t,i,st: a.now(i)<=CUTOFF)):
        z=ENGINE.run(a.t,s,P.F.signature(s),config.id,"QUOTE",
                     SETUP["opening_paise"]/100,SETUP["loss_bound_paise"]/100,planmap=plans)
    bank=z["bank"]
    snapshot=bank["ledger39"].snapshot()
    if snapshot["journal"]:
        assert oracle(snapshot["config"],snapshot["journal"])[0]==bank["cash"]
    packet_fills=a.st.get("quote31_fills",[]) if a.st else []
    orders=bank["events"]
    assert len(orders)==len(packet_fills),(source,mode,arm,len(orders),len(packet_fills))
    seen=set()
    for order,q in zip(orders,packet_fills,strict=True):
        assert order["side"]==q["side"] and order["lots"]==q["lots"] and order["i"]==q["i"]
        assert q["recv"]>=q["arrival"] and q["recv"]<=q["recognized"] and 0<=q["recv"]-q["exch"]<=2
        key=(q["token"],q["packet"],q["side"])
        assert key not in seen
        seen.add(key)
        if order["side"]=="BUY":
            assert order["price"]<=plans[order["decision_i"]]["limit"]
        else:
            assert q["recv"]<=CUTOFF
    return dict(plans=len(plans), unavailable=unavailable, campaigns=len(z["groups"]), unresolved=z["unresolved"],
        net_paise=bank["cash"]-bank["opening"], cash_paise=bank["cash"], risk_peak_paise=bank["max_committed"],
        orders=orders, packet_fills=packet_fills, trace=dict(Counter(e["event"] for e in z["trace"])),
        fees_paise=sum(o["fees"] for o in orders),
        observation="fixed original contracts and amounts, one lot, displayed-depth model")


def prepare():
    locked=locked_inputs()
    native,arrays,lookup=inputs()
    quotes=ReceivedAdapter(native,arrays,lookup,DELAYS['ordinary'],MODES[0])
    counts={f"{source}|{mode}|{arm}":score_one(native,quotes,lookup,source,mode,arm,True)
            for source in ("B","L","P21") for mode in MODES for arm in ARMS}
    write(HERE/"quote-counts44.json",counts)
    freeze("quote",[Path(__file__),Path(packet31.__file__),HERE/"recorded44.json",
                    HERE/"recorded-v2-freeze.json",HERE/"quote-counts44.json"],SETUP|dict(inputs=locked))


def run():
    seal=guard("quote")
    assert seal["inputs"]==locked_inputs()
    native,arrays,lookup=inputs()
    quotes=ReceivedAdapter(native,arrays,lookup,DELAYS['ordinary'],MODES[0])
    rows={f"{source}|{mode}|{arm}":score_one(native,quotes,lookup,source,mode,arm)
          for source in ("B","L","P21") for mode in MODES for arm in ARMS}
    write(HERE/"quote44.json",dict(setup=SETUP, results=rows))
    print({k:(q["campaigns"],q["unresolved"],q["net_paise"]) for k,q in rows.items()},flush=True)


if __name__=="__main__":
    {"freeze":prepare,"score":run}[sys.argv[1]]()
