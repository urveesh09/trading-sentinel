"""Registered same-day received snapshots, in local exchange seconds."""
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache
from math import isfinite
from pathlib import Path

import numpy as np

from common46 import HERE, ROUND44, read, sha

DATE="2026-11-17"
OPEN=13*3600
END=15*3600
FLAT=15*3600+13*60
LAST=FLAT+60
LOT=65
TICK=5
ROOT_META=Path.home()/"sentinel-operations"/"tr01-export-20261118"/DATE
RECORD=next(x for x in read(HERE.with_name("2026-11-27-expiry-en476")/"received43.json")["received"]
            if x["date"]==DATE)
PACKET=HERE.with_name("2026-11-18-expiry-en41")/"_local"/RECORD["path"]

@dataclass(frozen=True)
class Quote:
    token:int
    packet:int
    recv:float
    exch:int
    bid:tuple
    ask:tuple
    trade:float

def receipt():
    digest=sha(PACKET)
    assert digest==RECORD["sha256"]
    return dict(packet=digest, instruments=sha(ROOT_META/"instruments.jsonl"),
                exported_manifest=sha(ROOT_META/"manifest.json"))

def levels(prices,sizes,reverse):
    by_price={}
    for price,size in zip(prices,sizes,strict=True):
        if not isfinite(price) or price<=0 or size<=0:
            continue
        paise=round(float(price)*100)
        if paise%TICK or abs(paise/100-price)>max(1e-5,abs(price)*1e-7) or int(size)!=size:
            raise ValueError("Invalid dated tick or depth")
        by_price[paise]=by_price.get(paise,0)+int(size)
    return tuple(sorted(by_price.items(),reverse=reverse))

class Tape:
    def __init__(self):
        import json
        selected={}
        for line in (ROOT_META/"instruments.jsonl").read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            m=json.loads(line)
            kind=m["type"]
            if m["underlying"]=="NIFTY" and (kind in ("CE","PE") and m["expiry"]==DATE or kind=="FUT"):
                selected[int(m["token"])]=m
            elif kind=="INDEX" and m["underlying"]=="NIFTY 50":
                selected[int(m["token"])]=m
        self.raw={}
        with np.load(PACKET,allow_pickle=False) as tape:
            self.meta={token:m for token,m in selected.items() if f"{token}_recv" in tape}
            for token,m in self.meta.items():
                prefix=f"{token}_"
                fields=("recv","exch","ltp") if m["type"] in ("INDEX","FUT") else ("recv","exch","ltp","bp","bq","ap","aq")
                q={k:tape[prefix+k] for k in fields}
                q["recv"]=((q["recv"]+19_800_000_000_000)%86_400_000_000_000)/1e9
                valid_exch=q["exch"]>0
                q["exch"]=(q["exch"]+19800)%86400
                ts=datetime.fromisoformat(m["added_at"])
                assert ts.date().isoformat()==DATE and ts.utcoffset().total_seconds()==19800
                q["registered"]=ts.hour*3600+ts.minute*60+ts.second+ts.microsecond/1e6
                assert np.all(np.diff(q["recv"])>=0)
                age=q["recv"]-q["exch"]
                q["valid"]=valid_exch & (age>=0) & (age<=2) & (q["recv"]>=q["registered"])
                self.raw[token]=q
        self.spot,= [t for t,m in self.meta.items() if m["type"]=="INDEX"]
        self.future,= [t for t,m in self.meta.items() if m["type"]=="FUT"]
        self.options={t:m for t,m in self.meta.items() if m["type"] in ("CE","PE")}
        assert self.options and all(m["lot_size"]==LOT and m["tick_size"]==TICK/100 for m in self.options.values())

    @lru_cache(maxsize=120_000)
    def row(self,token,k):
        q=self.raw[token]
        if k<0 or not q["valid"][k]:
            return None
        bid=levels(q["bp"][k],q["bq"][k],True) if token in self.options else ()
        ask=levels(q["ap"][k],q["aq"][k],False) if token in self.options else ()
        if bid and ask and bid[0][0]>ask[0][0]:
            return None
        return Quote(token,k,float(q["recv"][k]),int(q["exch"][k]),bid,ask,float(q["ltp"][k]))

    def at(self,token,now,strict=False):
        k=int(np.searchsorted(self.raw[token]["recv"],now,side="left" if strict else "right"))-1
        row=self.row(token,k)
        return row if row is not None and now-row.exch<=2 else None

    def events(self,token,first,last):
        recv=self.raw[token]["recv"]
        lo,hi=np.searchsorted(recv,[first,last],side="left")
        for k in range(lo,hi):
            if (row:=self.row(token,k)) is not None:
                yield row

    def choose(self,side,now,spot,room,tariff,route="OTM"):
        atm=round(spot/50)*50
        matches=[]
        right="CE" if side==1 else "PE"
        for token,m in self.options.items():
            strike=float(m["strike"])
            offset=(strike-atm)*side
            accepted=(0<offset<=200 if route=="OTM" else offset==0 if route=="ATM" else -200<=offset<0)
            if m["type"]!=right or not accepted:
                continue
            q=self.at(token,now)
            if q is None or not q.bid or not q.ask:
                continue
            limit=ceiling(q)
            if sum(n for p,n in q.ask if p<=limit)<LOT or tariff.reserve(limit)>room:
                continue
            matches.append((abs(offset),token,q))
        return min(matches)[2] if matches else None

    @lru_cache(maxsize=2)
    def completed_bars(self,token):
        q=self.raw[token]
        out={}
        for minute in range(556,901):
            cut=minute*60
            lo,hi=np.searchsorted(q["recv"],[cut-60,cut],side="left")
            mask=q["valid"][lo:hi]&np.isfinite(q["ltp"][lo:hi])&(q["ltp"][lo:hi]>0)
            stamps=q["recv"][lo:hi][mask]
            prices=q["ltp"][lo:hi][mask]
            # Received samples from both edges, with no gap longer than five seconds.
            if len(stamps)>=2 and max(np.diff(np.r_[cut-60,stamps,cut]))<=5:
                out[minute]=[float(prices[0]),float(max(prices)),float(min(prices)),float(prices[-1])]
        return out

def ceiling(q):
    return (q.ask[0][0]*101//100)//TICK*TICK
