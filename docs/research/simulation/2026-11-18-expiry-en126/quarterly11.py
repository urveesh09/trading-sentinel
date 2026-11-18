"""Post-score streaming quarterly/cashflow reporting; no strategy execution or selection."""
from collections import defaultdict,Counter
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent


def objects(path):
    """Stream a top-level JSON object, retaining at most a few records in memory."""
    decoder=json.JSONDecoder()
    with path.open(encoding='utf8') as f:
        buf=''; pos=0; eof=False
        def more():
            nonlocal buf,pos,eof
            buf=buf[pos:]; pos=0
            s=f.read(1024*1024); eof=not s; buf+=s
        def space():
            nonlocal pos
            while True:
                while pos<len(buf) and buf[pos].isspace(): pos+=1
                if pos<len(buf) or eof: return
                more()
        def value():
            nonlocal pos
            space()
            while True:
                try:
                    v,end=decoder.raw_decode(buf,pos); pos=end; return v
                except json.JSONDecodeError:
                    if eof: raise
                    more()
        more(); space(); assert buf[pos]=='{'; pos+=1
        while True:
            space()
            if buf[pos]=='}': return
            key=value(); space(); assert buf[pos]==':'; pos+=1
            v=value(); yield key,v
            space()
            if buf[pos]=='}': return
            assert buf[pos]==','; pos+=1


def quarter(day): return day[:4]+'Q'+str((int(day[5:7])-1)//3+1)


def main():
    out={}; selected={}
    for key,row in objects(HERE/'anatomy11.json'):
        q={}; split={}
        for sc,days in row['days'].items():
            buckets=defaultdict(lambda:dict(net=0.,fees=0.,trades=0,unresolved=0))
            filled=writeoff=0.; known=True
            for d in days:
                b=buckets[quarter(d['day'])]
                for field in ('net','fees','trades','unresolved'): b[field]+=d[field]
                if d['filled_realized_net'] is None: known=False
                else: filled+=d['filled_realized_net']
                writeoff+=d['assumed_writeoff'] or 0.
            for b in buckets.values():
                for field in ('net','fees'): b[field]=round(b[field],2)
            q[sc]=dict(buckets)
            total=round(sum(d['net'] for d in days),2)
            if known: assert abs(total-round(filled-writeoff,2))<.05,(key,sc)
            split[sc]=dict(modeled_executed_realized_net=round(filled,2) if known else None,
                assumed_writeoff=round(writeoff,2),total_modeled_net=total)
        wallet={}
        for sc,w in row['wallet'].items():
            buckets=defaultdict(lambda:dict(net=0.,trades=0,days=0))
            for d in w['days']:
                b=buckets[quarter(d['day'])]; b['net']+=d['net']; b['trades']+=d['trades']; b['days']+=1
            for b in buckets.values(): b['net']=round(b['net'],2)
            wallet[sc]=dict(buckets)
        out[key]=dict(independent=q,wallet=wallet,pnl_components=split)
        if key in ('EN132:0006|NIFTY','EN130:0011|NIFTY'):
            w=row['wallet']['adverse']; ds=w['days']
            selected[key]=dict(continuous_trades=sum(d['trades'] for d in ds),zero_trade_days=sum(d['trades']==0 for d in ds),
                scale_days=dict(Counter(str(d['scale']) for d in ds)),
                quarter_size_trade_days=sum(d['trades']>0 and d['scale']==.25 for d in ds),
                independent_trades=row['metrics']['adverse']['trades'])
    receipt=dict(status='POST_SCORE_REPORT',ledgers=len(out),quarterly=out,selected_wallet_diagnostics=selected)
    (HERE/'quarterly11.json').write_text(json.dumps(receipt,indent=1)+'\n',encoding='utf8')
    print(json.dumps(dict(status=receipt['status'],ledgers=len(out),selected=selected)))


if __name__=='__main__': main()
