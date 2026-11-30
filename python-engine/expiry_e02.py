"""E02 R3 and E03 research shadows: trend pullbacks, disabled by default.

Joint-fitted on already-seen 2024/2025, NOT qualified by an untouched test.
Reads the existing expiry quote archive only: no provider, broker, order or
notification client. Separate cash/state DB, never the operational ledger.
Live bars are sampled from ten-second observations, a distinct forward data
basis from historical exchange minute OHLC. Gaps refuse signals.

E03 (docs/EXPIRY_RESEARCH_E03.md) takes E02's signal, strike rule and stops and
changes only what a winner does: up to three lots inside the same Rs 1,250, strikes
within four steps, and at E02's 2x sale all but half the lots are sold; the rest
run on a floor at the ticket's cost, keep half the peak and are sold at 10x. Each
variant has its own cash, state DB and flag; E02's own behaviour is unchanged.

E03.1 (docs/EXPIRY_RESEARCH_E031.md) is a disabled defensive experiment: E03
with a 35% initial stop and a 1.1x trigger floor after a 50% peak gain. The
small fitted improvement is not financial qualification; stops can gap.

E03.2 (docs/EXPIRY_RESEARCH_E032_PUTS.md) is E03.1 with three changes: a put ticket gets twice
the reserve (Rs 2,500, up to six lots; calls unchanged, day reserve up to Rs 5,000), the buy limit
is 8% above the decision ask instead of 10%, and every leg is sold from 15:14, before the closing
auction freezes the index. Fitted on seen 2024/2025, not qualified.

Since expiry-v5 (owner order, 2026-11-03) E03.2 is the expiry book's MAIN paper ticket when
``EXPIRY_MAIN_STRATEGY`` is "E032": it runs on NIFTY and, untested there, on SENSEX (lot 20,
100-point strikes, the same rupee band per lot), its buys and sells become owner notices through
the expiry outbox (queued by the scheduler; this module still sends nothing), and the expiry day
summary and owner rule read its book. NIFTY figures only; SENSEX is a forward paper test.

EN651 (2026-11-30, owner-agreed after EN647): E03.2 opens new tickets on NIFTY only unless ``EXPIRY_E032_SENSEX_ENABLED`` is
set (``entry_underlyings``). ``E032.underlyings`` stays the whole set E03.2 can manage, so a SENSEX ticket that is already open is
still read from SENSEX's own source, exited, settled and told (``held_underlying``); on a SENSEX day with nothing open the tick
returns ``NOT_BUYING_SENSEX`` and the day summary says plainly that E03.2 is not buying SENSEX. E02, E03 and E03.1 are NIFTY only
as before and nothing else changes.

EN01 (2026-11-17 audit, docs/EXPIRY_RESEARCH_EN.md): one exit attempt per quote snapshot (a latched exit
and the flat sale never share one displayed bid), a notice for every sale, and a leg still open after its
session is settled (``settle``: SETTLED_ASSUMED at our sampled post-auction intrinsic before NSE CAS 2.0,
otherwise UNRESOLVED at its worst case, both in ``assumed_pnl``, never a fill) by the next tick or the
hourly ``reconcile`` instead of blocking every later expiry. EN02: the recorder starts at 12:47, so the
twelve-bar signal can decide from 13:00 as in the lab.

EN06 (auditor's brief): the depth a paper sale took is saved with the fill (``state['consumed']``), so neither a
repeated callback on the same archived packet nor a newer packet repeating the same bids sells it again
(``usable`` / ``consume``); the day line shows filled sales, the assumed residual and open tickets apart; the
main ticket's notices are stored with the fill in ``e02_notices`` and drained to the outbox idempotently.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime,time,timedelta
from pathlib import Path
from contextlib import closing
import json,math,sqlite3
from typing import Optional

import expiry_paper as EP

VERSION='expiry-e02-r3-v1'
QUALIFICATION='RESEARCH_ONLY_JOINT_FIT'
START_CASH=25000.0
DAY_CEILING=2500.0
MAX_TRADES=2
LOT=65
# Per underlying: lot, exchange, Rs band per unit (E02's Rs 5-20 on NIFTY = Rs 325-1,300 a lot; SENSEX keeps the
# same rupees a lot) and the strike-distance scale (four steps: NIFTY 50 points, SENSEX 100).
UNDERLYINGS={'NIFTY':dict(lot=65,exchange='NFO',band=(5.,20.),scale=1.),
             'SENSEX':dict(lot=20,exchange='BFO',band=(16.25,65.),scale=2.)}


@dataclass(frozen=True)
class Reading:
    direction:int
    spot:float
    atr:float
    minute:int
    efficiency:float


@dataclass(frozen=True)
class Variant:
    """One separately funded shadow on E02's signal."""
    version:str
    play:str
    suffix:str
    max_lots:int=1
    max_distance:float=400.
    split:bool=False
    name:str='e02'
    initial_stop:float=.4
    lock_arm:float=0.
    lock_floor:float=1.
    put_mult:float=1.          # a put ticket's reserve and lot cap, as a multiple of the call's
    chase:float=.10            # most paid above the decision ask
    flat:time=time(15,28)      # every open leg is sold from this time
    underlyings:tuple=('NIFTY',)


E02=Variant(VERSION,'E02R3','.expiry-e02.db')
E03=Variant('expiry-e03-v1','E03','.expiry-e03.db',max_lots=3,max_distance=200.,split=True,name='e03')
E031=Variant('expiry-e031-v1','E031','.expiry-e031.db',max_lots=3,max_distance=200.,split=True,name='e031',initial_stop=.35,lock_arm=.5,lock_floor=1.1)
E032=Variant('expiry-e032-v1','E032','.expiry-e032.db',max_lots=3,max_distance=200.,split=True,name='e032',initial_stop=.35,lock_arm=.5,lock_floor=1.1,
             put_mult=2.,chase=.08,flat=time(15,14),underlyings=('NIFTY','SENSEX'))
VARIANTS=(E02,E03,E031,E032)


def ticket_scale(variant,direction):
    """A put ticket (direction -1) is ``put_mult`` times a call's Rs 1,250 reserve and lot cap."""
    return variant.put_mult if direction<0 else 1.


def day_scale(variant):return max(1.,variant.put_mult)


def flat_time(position):
    """The sell-everything time frozen on the position at entry (15:28 for E02, E03 and E03.1)."""
    frozen=position.get('e02_policy') or {}
    return time.fromisoformat(frozen['flat']) if frozen.get('flat') else time(15,28)


def policy_for(variant):
    """Frozen on each position at entry, so a later code change never alters an open ticket's exits."""
    frozen=dict(stop=variant.initial_stop,arm=.4,keep=.6,target=1.,hold=480)
    if variant.split:frozen.update(split=True,runner_floor=1.,runner_keep=.5,hero_target=9.)
    if variant.lock_arm:frozen.update(lock_arm=variant.lock_arm,lock_floor=variant.lock_floor)
    if variant.flat!=time(15,28):frozen.update(flat=variant.flat.strftime('%H:%M'))
    return frozen


def path_for(db_path,variant=E02):return str(db_path)+variant.suffix


def _count(diagnostics: Optional[dict], stage: str, reason: str) -> None:
    if diagnostics is not None:
        counts = diagnostics.setdefault(stage, {})
        counts[reason] = counts.get(reason, 0) + 1


def signal(bars: list[dict], diagnostics: Optional[dict] = None) -> Optional[Reading]:
    """Twelve completed consecutive bars, with optional refusal counts."""
    def refuse(reason):
        _count(diagnostics, "signal", reason)
        return None

    if len(bars)<12:return refuse("warmup")
    b=bars[-12:]
    stamps=[datetime.fromisoformat(x['end']) for x in b]
    if any(y-x!=timedelta(minutes=1) for x,y in zip(stamps,stamps[1:])):return refuse("bar_gap")
    if len({x.date() for x in stamps})!=1:return refuse("session_boundary")
    if any(len(x.get('s',[]))!=4 or len(x.get('f',[]))!=4 for x in b):return refuse("invalid_bar")
    values=[v for x in b for k in ('s','f') for v in x[k]]
    if not all(isinstance(v,(int,float)) and math.isfinite(v) and v>0 for v in values):return refuse("invalid_bar")
    for x in b:
        for k in ('s','f'):
            o,h,l,c=x[k]
            if not l<=min(o,c)<=max(o,c)<=h:return refuse("invalid_bar")
    now=stamps[-1];minute=now.hour*60+now.minute
    if not 780<=minute<900:return refuse("outside_window")
    closes=[x['s'][3] for x in b]
    history=closes[-11:]
    distance=sum(abs(y-x) for x,y in zip(history,history[1:]))
    if distance<=0:return refuse("no_move")
    er=(history[-1]-history[0])/distance
    sign=1 if er>0 else -1
    if sign*er<.7:return refuse("low_efficiency")
    tr=[max(x['s'][1]-x['s'][2],abs(x['s'][1]-prev),abs(x['s'][2]-prev)) for x,prev in zip(b[-11:-1],closes[-12:-2])]
    atr=sum(tr)/10.
    if atr<=0 or abs(closes[-1]-sum(closes[-11:-1])/10.)>4*atr:return refuse("stretched")
    if sign*(closes[-2]-closes[-4])>=0:return refuse("no_pullback")
    if sign*(closes[-1]-closes[-2])<=0:return refuse("no_resume")
    if sign*(b[-1]['f'][3]-b[-2]['f'][3])<=0:return refuse("future_disagrees")
    _count(diagnostics, "signal", "passed")
    return Reading(sign,closes[-1],atr,minute,er)


def policy():
    return EP.ExitPolicy(hard_stop=.4,bank_at=None,bank_stop=None,trails=((.4,.6),),late=None,time_stop=None,flat_at=time(15,28))


def action(pos,bid,spot,now):
    frozen=pos.get('e02_policy',dict(stop=.4,arm=.4,keep=.6,target=1.,hold=480))
    if frozen.get('split') and pos.get('runner'):
        # E03's free runner: no idle or index stop; a floor at cost, half the peak kept, sold at 10x.
        pos['peak']=max(pos['peak'],bid)
        pos['stop']=round(max(pos['stop'],pos['entry_price']*frozen['runner_floor'],pos['peak']*frozen['runner_keep']),2)
        if bid<=pos['stop']:return pos['lots_open'],'RUNNER_TRAIL'
        if bid>=pos['entry_price']*(1+frozen['hero_target']):return pos['lots_open'],'HERO_TARGET'
        return None
    broken=spot is not None and pos['direction']*(spot-pos['underlying_stop'])<0
    if frozen.get('lock_arm') and max(pos['peak'],bid)>=pos['entry_price']*(1+frozen['lock_arm']):
        pos['stop']=max(pos['stop'],round(pos['entry_price']*frozen['lock_floor'],2))
    exits=EP.ExitPolicy(hard_stop=frozen['stop'],bank_at=None,bank_stop=None,trails=((frozen['arm'],frozen['keep']),),late=None,time_stop=None,flat_at=flat_time(pos))
    native=EP.manage_position(pos,exits,bid,now,structure_broken=broken)
    if native:
        lots,reason=native
        return lots,'STRUCTURE' if reason=='FAILED_BREAK' else reason
    if bid>=pos['entry_price']*(1+frozen['target']):
        if frozen.get('split') and pos['lots_open']>=2:return pos['lots_open']-pos['lots_open']//2,'TARGET_BASE'
        return pos['lots_open'],'TARGET'
    if (now-datetime.fromisoformat(pos['entry_ts'])).total_seconds()>=frozen['hold']:return pos['lots_open'],'TIME'
    return None


def logged_quote(raw):
    if not isinstance(raw,dict):return None
    try:
        def levels(key):
            out=[]
            for p,q in raw.get(key,[]):
                p=float(p);q=int(q)
                if not math.isfinite(p) or p<=0 or q<=0:return ()
                out.append((p,q))
            return tuple(out)
        stamp=datetime.fromisoformat(raw['ts']) if raw.get('ts') else None
        if stamp is not None and stamp.tzinfo is None:stamp=stamp.replace(tzinfo=EP.IST)
        return EP.Quote(levels('b'),levels('a'),EP._positive(raw.get('ltp')),stamp)
    except (TypeError,ValueError,KeyError):return None


def _book(raw_bids):return [[float(p),int(q)] for p,q in raw_bids]


def usable(q,consumed,packet,diagnostics=None):
    """[EN06] The bids an exit may use now. A paper sale is not in the market, so a later read of the same
    displayed book still shows the depth we 'sold'. When this packet is the one already sold into, or a newer
    packet repeats the same bids, the depth our own sales took is removed first; a changed book is taken as a
    fresh market. Counted apart: SAME_PACKET (no new archive row) and UNCHANGED_DEPTH (new row, same bids)."""
    if q is None or not consumed:return q
    if consumed.get('packet')!=packet and consumed.get('bids')!=_book(q.bids):return q
    _count(diagnostics,'exit','same_packet' if consumed.get('packet')==packet else 'unchanged_depth')
    left=[]
    taken={round(p,4):n for p,n in consumed.get('taken',[])}
    for price,qty in q.bids:
        rest=qty-taken.get(round(price,4),0)
        if rest>0:left.append((price,rest))
    return EP.Quote(tuple(left),q.asks,q.ltp,q.ts,q.oi)


def consume(consumed,q,packet,units):
    """[EN06] Record the depth a paper sale took from this displayed book (best levels first)."""
    if q is None:return consumed
    record=consumed if consumed and (consumed.get('packet')==packet or consumed.get('bids')==_book(q.bids)) else dict(bids=_book(q.bids),taken=[])
    record['packet']=packet
    taken={round(p,4):n for p,n in record['taken']}
    left=units
    for price,qty in q.bids:
        if left<=0:break
        free=qty-taken.get(round(price,4),0)
        take=min(max(free,0),left)
        if take:taken[round(price,4)]=taken.get(round(price,4),0)+take;left-=take
    record['taken']=[[p,n] for p,n in sorted(taken.items(),reverse=True)]
    return record


def sell_base(pos,quote,lots,now):
    """E03's one-shot partial sale at 2x: what the fresh bids fill now, nothing latched; the rest runs."""
    if quote is None or not quote.fresh(now) or not EP.can_fill(now):return None
    filled,price=EP.walk(quote.bids,lots,pos['lot_size'])
    if not filled:return None
    event=EP._sell(pos,filled,price,'TARGET_BASE',now)
    frozen=pos['e02_policy']
    pos['runner']=True
    pos['stop']=round(max(pos['entry_price']*frozen['runner_floor'],pos['peak']*frozen['runner_keep']),2)
    return event


def _lots(q,room,most,schedule,chase=.10,lot=LOT):
    """The most lots (up to ``most``) the visible asks fill whole, with a fee-inclusive limit inside ``room``."""
    order=EP.order_fee(schedule);rate=(EP.buy_charges(100,1,schedule)-order)/100
    for lots in range(most,0,-1):
        filled,ask=EP.walk(q.asks,lots,lot)
        if filled!=lots:continue
        # No future-based sizing: this cap is fixed before any later quote.
        cap=min(ask*(1+chase),(room-(1+lots)*order)/(lots*lot*(1+rate)))
        limit=math.floor(round(cap/.05,6))*.05
        if limit>=ask and EP.worst_case_loss(limit,lots,lot,schedule)<=room+.001:return lots,round(limit,2)
    return 0,None


def plan(reading,legs,book,now,budget,cash,variant=E02,underlying='NIFTY', *, diagnostics=None):
    """Nearest observed OTM strike within a causal move allowance; E02 one lot, E03 up to three."""
    expected=reading.atr*math.sqrt(max(1,930-reading.minute))
    spec=UNDERLYINGS[underlying];lo,hi=spec['band']
    candidates=[];schedule=EP.fee_schedule(spec['exchange'])
    for symbol,raw in legs.items():
        contract=book.by_symbol.get(symbol)
        if contract is None or contract.name != underlying or contract.expiry != now.date() or contract.lot_size != spec['lot']:
            _count(diagnostics, "contract", "contract_identity")
            continue
        if contract.instrument_type!=('CE' if reading.direction==1 else 'PE'):continue
        distance=reading.direction*(contract.strike-reading.spot)
        if not 0<distance<=min(variant.max_distance*spec['scale'],expected):
            _count(diagnostics, "contract", "strike_distance")
            continue
        q=logged_quote(raw)
        if q is None or not q.fresh(now):
            _count(diagnostics, "contract", "quote_missing_or_stale")
            continue
        if not q.spread_ok(.10):
            _count(diagnostics, "contract", "spread")
            continue
        if not lo<=q.ask<=hi:
            _count(diagnostics, "contract", "premium_band")
            continue
        lots,limit=_lots(q,min(budget,cash),int(round(variant.max_lots*ticket_scale(variant,reading.direction))),schedule,variant.chase,spec['lot'])
        if not lots:
            if diagnostics is not None:
                has_depth = sum(size for _price, size in q.asks) >= spec['lot']
                _count(diagnostics, "contract", "budget" if has_depth else "depth")
            continue
        candidates.append((distance,symbol,limit,lots))
    if not candidates:
        _count(diagnostics, "plan", "no_eligible_contract")
        return None
    _count(diagnostics, "plan", "created")
    _,symbol,limit,lots=min(candidates)
    return dict(symbol=symbol,limit=limit,lots=lots,at=now.isoformat(),expires=(now+timedelta(minutes=1)).isoformat(),
                direction=reading.direction,underlying_stop=reading.spot-reading.direction*2*reading.atr)


SETTLED=('CLOSED','SETTLED_ASSUMED','UNRESOLVED')     # terminal statuses; the last two carry assumed_pnl


def booked(p):
    """A terminal ticket's whole result: its fills (net_pnl) plus any assumed settlement value."""
    return round(p['net_pnl']+(p.get('assumed_pnl') or 0.),2)


def settle(position,spot,now):
    """[EN01] Value a leg still open after its expiry session instead of blocking the book.

    With our sampled post-auction index (expiry_paper._settlement_spot) on a day before NSE CAS 2.0
    (2026-12-07) the open lots are valued at intrinsic less exercise STT (SETTLED_ASSUMED); otherwise at
    their remaining worst case, the premium plus one order charge per lot (UNRESOLVED). Never a fill: the
    value sits in ``assumed_pnl`` and the fills stay as they were. Returns the settlement event."""
    from market_calendar import cas2_in_force
    qty=position['lots_open']*position['lot_size'];day=datetime.fromisoformat(position['entry_ts']).date()
    if spot is not None and not cas2_in_force(day):
        intrinsic=max(0.,spot-position['strike']) if position['opt_type']=='CE' else max(0.,position['strike']-spot)
        position['status']='SETTLED_ASSUMED';value=(intrinsic*(1-EP.EXERCISE_STT_PCT)-position['entry_price'])*qty
    else:
        intrinsic=None;position['status']='UNRESOLVED'
        value=-(position['entry_price']*qty+position['lots_open']*EP.order_fee(EP._position_schedule(position)))
    position['assumed_pnl']=round(value,2);position['exit_pending']=None
    event=dict(ts=now.isoformat(),action=position['status'],lots=position['lots_open'],settlement_spot=spot,
               settlement_source='SAMPLED_INDEX_QUOTE' if intrinsic is not None else None,assumed_pnl=position['assumed_pnl'])
    if intrinsic is not None:event['intrinsic']=round(intrinsic,2)
    position.setdefault('_events',[]).append(event)
    return event


def _new_state(now,variant=E02):
    return dict(version=variant.version,qualification=QUALIFICATION,basis='SAMPLED_10S_FORWARD',cash=START_CASH,peak=START_CASH,
                activation=now.isoformat(),watermark=None,bars=[],building=None,day=None,position=None,pending=None,last_close=None,last_decided=None)


def _store(c,state):
    c.execute('INSERT OR REPLACE INTO e02_state VALUES(1,?)',(json.dumps(state,allow_nan=False),))


def _save_position(c,p):
    if p['id'] is None:
        p['id']=c.execute('INSERT INTO e02_positions(day,status,payload) VALUES(?,?,?)',(p['day'],p['status'],'{}')).lastrowid
    c.execute('UPDATE e02_positions SET status=?,payload=? WHERE id=?',(p['status'],json.dumps(p,allow_nan=False),p['id']))


def _sample(state,row):
    stamp=datetime.fromisoformat(row['ts']);minute=stamp.replace(second=0,microsecond=0)
    payload=json.loads(row['quotes']);fresh=row['spot'] is not None and row['fut'] is not None
    if not all(EP._positive(row[k]) is not None for k in ('spot','fut')):fresh=False
    current=state.get('building');completed=None
    if current and current['minute']!=minute.isoformat():
        times=[datetime.fromisoformat(t) for t in current['times']]
        if len(times)>=4 and (times[-1]-times[0]).total_seconds()>=30 and all(0<(b-a).total_seconds()<=25 for a,b in zip(times,times[1:])):
            def ohlc(x):return [x[0],max(x),min(x),x[-1]]
            completed=dict(end=(datetime.fromisoformat(current['minute'])+timedelta(minutes=1)).isoformat(),s=ohlc(current['s']),f=ohlc(current['f']))
            state['bars']=(state['bars']+[completed])[-20:]
            state['last_bar_legs']=current['legs']
        current=None
    if current is None:current=dict(minute=minute.isoformat(),s=[],f=[],times=[],legs={})
    if fresh:
        current['s'].append(float(row['spot']));current['f'].append(float(row['fut']));current['times'].append(stamp.isoformat());current['legs']=payload.get('legs',{})
    state['building']=current
    return completed


def entry_underlyings(variant):
    """[EN651] The indexes this variant may open NEW tickets on. E03.2 buys SENSEX only when the owner turns it on; every other
    variant buys what its ``underlyings`` says. Open tickets are managed whatever this says."""
    if variant.play=='E032' and 'SENSEX' in variant.underlyings and not getattr(_settings(),'EXPIRY_E032_SENSEX_ENABLED',False):
        return tuple(n for n in variant.underlyings if n!='SENSEX')
    return variant.underlyings


def _settings():
    from config import settings
    return settings


def held_underlying(path):
    """[EN651] The underlying of the ticket a variant's state DB holds open (read-only), or None."""
    path=Path(path)
    if not path.exists():return None
    try:
        with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True,timeout=1)) as c:
            r=c.execute('SELECT payload FROM e02_state WHERE id=1').fetchone()
    except sqlite3.OperationalError:return None
    p=json.loads(r[0]).get('position') if r else None
    return (p.get('underlying') or 'NIFTY') if p else None


def has_open_book(db_path,variant=E02):
    path=Path(path_for(db_path,variant))
    if not path.exists():return False
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True,timeout=1)) as c:
        r=c.execute('SELECT payload FROM e02_state WHERE id=1').fetchone()
        return bool(r and json.loads(r[0]).get('position'))


def held_contracts(db_path,book):
    """Keep each variant's one open research leg in the primary's existing quote batch."""
    held=[]
    for variant in VARIANTS:
        path=Path(path_for(db_path,variant))
        if not path.exists():continue
        with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True,timeout=1)) as c:
            row=c.execute('SELECT payload FROM e02_state WHERE id=1').fetchone()
        p=json.loads(row[0]).get('position') if row else None
        if not p or p.get('status')!='OPEN':continue
        contract=book.by_symbol.get(p['symbol'])
        if contract is not None and contract not in held:held.append(contract)
    return held


def label(variant):return {'E032':'E03.2'}.get(variant.play,variant.play)


def _lots_text(n):return f"{n} lot{'s' if n!=1 else ''}"


def entry_text(variant,p,risk):
    """The owner notice for a paper buy (text only; the scheduler queues it in the expiry outbox)."""
    frozen=p.get('e02_policy') or {}
    after='half the lots are sold and the rest run on a floor at cost' if p['lots']>=2 else 'it is sold'
    return (f"Expiry paper {p['underlying']} {label(variant)} (main): bought {_lots_text(p['lots'])} {p['symbol']} at Rs {p['entry_price']:.2f} "
            f"({'put' if p['direction']<0 else 'call'} ticket, Rs {risk:,.2f} reserved with fees). Stop Rs {p['stop']:.2f}, index stop "
            f"{p['underlying_stop']:,.2f}; at 2x (Rs {2*p['entry_price']:.2f}) {after}; everything is sold from {frozen.get('flat','15:28')}. "
            "Paper only; a stop is a trigger, not a guaranteed price.")


def settle_text(variant,p,event):
    how=(f"valued at intrinsic Rs {event['intrinsic']:.2f} from our sampled index {event['settlement_spot']:,.2f}" if event['action']=='SETTLED_ASSUMED'
         else "no settlement price recorded, so valued at its worst case (premium lost)")
    return (f"Expiry paper {p.get('underlying','NIFTY')} {label(variant)}: {_lots_text(event['lots'])} {p['symbol']} could not be sold before the close; "
            f"{how}: assumed Rs {event['assumed_pnl']:+,.2f}, ticket Rs {booked(p):+,.2f} after fees. An assumed value, not a fill. Paper only.")


def exit_text(variant,p,event):
    text=(f"Expiry paper {p['underlying']} {label(variant)} (main): sold {_lots_text(event['lots'])} {p['symbol']} at Rs {event['price']:.2f} "
          f"({event['action']})")
    text+=f"; ticket closed, net Rs {p['net_pnl']:+,.2f} after fees" if p['status']=='CLOSED' else f"; {_lots_text(p['lots_open'])} still running"
    return text+". Paper only."


def positions(db_path,variant=None):
    """Every saved position of a variant's own book (read-only), oldest first."""
    path=Path(path_for(db_path,variant or E032))
    if not path.exists():return []
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True,timeout=1)) as c:
        try:return [json.loads(r[0]) for r in c.execute('SELECT payload FROM e02_positions ORDER BY id')]
        except sqlite3.OperationalError:return []


def day_results(db_path,variant=None):
    """{(day, underlying): net after fees} of the closed tickets, for the expiry book's owner rule."""
    out={}
    for p in positions(db_path,variant):
        if p.get('status') in SETTLED:
            key=(p['day'],p.get('underlying','NIFTY'));out[key]=round(out.get(key,0.)+booked(p),2)
    return out


def summary_lines(db_path,day,underlying,variant=None):
    """The main ticket's part of the expiry day summary: today's tickets and this underlying's record."""
    variant=variant or E032;name=label(variant);mine=[p for p in positions(db_path,variant) if p.get('underlying','NIFTY')==underlying]
    not_buying=variant.play=='E032' and underlying not in entry_underlyings(variant)
    lines=[f"  MAIN {name} (expiry-v5): E03.1's afternoon trend pullback, a put ticket at twice the reserve (Rs 2,500), an 8% buy limit, "
           f"everything sold from 15:14; own Rs 25,000 paper book, fitted on seen NIFTY 2024/2025"
           +((", not buying SENSEX since EN651 (its SENSEX paper book lost Rs 2,957 on 15 trades, EN647): a decision, not an error; NIFTY only, "
              "EXPIRY_E032_SENSEX_ENABLED turns it back on" if not_buying else ", untested on SENSEX until now") if underlying=='SENSEX' else "")]
    today=[p for p in mine if p['day']==day]
    if not today:
        lines.append(f"  {name}: no trade"+(" (not buying SENSEX today, by choice)" if not_buying else ""))
        path = Path(path_for(db_path, variant))
        if variant == E032 and path.exists():
            try:
                with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro', uri=True, timeout=1)) as db:
                    row = db.execute("SELECT payload FROM e02_state WHERE id=1").fetchone()
            except sqlite3.OperationalError:
                row = None
            state = json.loads(row[0]) if row else {}
            if (state.get("day") or {}).get("date") == day:
                counts = state.get("decision_counts", {})
                signal_counts = counts.get("signal", {})
                plans = counts.get("plan", {}).get("created", 0)
                if signal_counts:
                    lines.append(f"  Entry checks: {signal_counts.get('passed', 0)} signals passed, {plans} paper entry plans.")
    for p in today:
        sold=', '.join(f"{e['action']} {e['lots']} at {e['price']:.2f}" for e in p.get('_events',[])[1:] if e.get('price') is not None)
        lines.append(f"  {name}: {_lots_text(p['lots'])} {p['symbol']} bought {p['entry_price']:.2f}, {p['status']}"
                     +(f", net Rs {p['net_pnl']:+,.2f} after fees Rs {p['costs']:,.2f}" if p['status']=='CLOSED' else '')
                     +(f", fills Rs {p['net_pnl']:+,.2f} + assumed Rs {p['assumed_pnl']:+,.2f} (not a fill)" if p['status'] in SETTLED[1:] else '')+(f" ({sold})" if sold else ''))
    closed=[p for p in mine if p.get('status') in SETTLED]
    # [EN06] Filled net is every booked sale (a settled ticket's partial sales included); the assumed residual
    # is only the settlement value of lots that could not be sold; open tickets are counted, never valued here.
    done=[p for p in today if p.get('status') in SETTLED]
    filled=round(sum(p['net_pnl'] for p in done),2);assumed=round(sum(p.get('assumed_pnl') or 0. for p in done),2)
    still=sum(1 for p in today if p.get('status')=='OPEN')
    lines.append(f"  main day: {name} filled net Rs {filled:+,.2f}"+(f" + assumed residual Rs {assumed:+,.2f} (not a fill) = Rs {filled+assumed:+,.2f}" if any(p['status']!='CLOSED' for p in done) else '')
                 +(f"; {still} ticket{'s' if still!=1 else ''} still open" if still else '')
                 +f"; {underlying} to date {len(closed)} tickets, Rs {sum(booked(p) for p in closed):+,.2f}")
    return lines


def reconcile(db_path,variant,now=None,keep_notices=False):
    """[EN01] Settle this variant's leg if it is still open after its expiry session (the hourly expiry
    reconcile calls this, so a stuck leg is valued the same evening, not at the next expiry's first tick).
    Returns the owner notices; nothing when the book is flat or the session is still trading."""
    now=now or datetime.now(EP.IST)
    destination=Path(path_for(db_path,variant));source=Path(str(db_path)+'.expiry-paper.db')
    if not destination.exists():return []
    with closing(sqlite3.connect(destination,timeout=1)) as dst:
        with dst:
            dst.execute('BEGIN IMMEDIATE')
            saved=dst.execute('SELECT payload FROM e02_state WHERE id=1').fetchone()
            state=json.loads(saved[0]) if saved else None
            position=state and state.get('position')
            if not position:return []
            if state['version']!=variant.version:raise ValueError('Unknown E02 state version')
            today=now.date().isoformat()
            if not (position['day']<today or (position['day']==today and now.time()>=EP.SESSION_END)):return []
            spot=None
            if source.exists():
                with closing(sqlite3.connect(source.resolve().as_uri()+'?mode=ro',uri=True,timeout=1)) as src:
                    src.row_factory=sqlite3.Row
                    spot=EP._settlement_spot(src,position['day'],position.get('underlying','NIFTY'))
            event=settle(position,spot,now)
            _save_position(dst,position)
            state['cash']=round(state['cash']+booked(position),2);state['peak']=max(state['peak'],state['cash'])
            state['position']=None;state['pending']=None;state['last_close']=now.isoformat();state['consumed']={}
            notes=[(f"{position['day']}:{position.get('underlying','NIFTY')}:{variant.play}:{position['id']}:{event['action']}",settle_text(variant,position,event))]
            if keep_notices:_keep_notices(dst,notes,now)
            _store(dst,state)
            return notes


NOTICE_TABLE='CREATE TABLE IF NOT EXISTS e02_notices(key TEXT PRIMARY KEY,message TEXT NOT NULL,created_at TEXT NOT NULL,queued_at TEXT)'


def _keep_notices(dst,notes,now):
    """[EN06] Owner notices live in the variant's own DB, written in the same transaction as the fill or the
    settlement they describe, and are queued to the expiry outbox afterwards (drain_notices; idempotent by key)."""
    dst.execute(NOTICE_TABLE)
    dst.executemany('INSERT OR IGNORE INTO e02_notices(key,message,created_at) VALUES(?,?,?)',[(k,m,now.isoformat()) for k,m in notes])


def drain_notices(db_path,variant,queue,now=None):
    """Hand unqueued notices to ``queue`` (a list of (key, text)), then mark them queued. A crash between the two
    re-sends the same keys, which the outbox ignores. Returns how many were handed over."""
    path=Path(path_for(db_path,variant))
    if not path.exists():return 0
    now=now or datetime.now(EP.IST)
    with closing(sqlite3.connect(path,timeout=1)) as c:
        c.execute(NOTICE_TABLE)
        rows=c.execute('SELECT key,message FROM e02_notices WHERE queued_at IS NULL ORDER BY created_at,key').fetchall()
        if not rows:return 0
        queue([(k,m) for k,m in rows])
        with c:
            c.executemany('UPDATE e02_notices SET queued_at=? WHERE key=?',[(now.isoformat(),k) for k,_ in rows])
    return len(rows)


def run_tick(db_path,*,enabled=False,now=None,book=None,variant=E02,keep_notices=False):
    """Incremental read-only source, separate transactional paper state, no network."""
    now=now or datetime.now(EP.IST)
    if now.tzinfo is None:raise ValueError('Timezone-aware E02 clock required')
    destination=Path(path_for(db_path,variant));source=Path(str(db_path)+'.expiry-paper.db')
    if not enabled and not destination.exists():return {'status':'DISABLED'}
    if not source.exists():return {'status':'NO_SOURCE'}
    with closing(sqlite3.connect(source.resolve().as_uri()+'?mode=ro',uri=True,timeout=1)) as src:
        src.row_factory=sqlite3.Row
        latest=underlying=None
        allowed=entry_underlyings(variant);held=held_underlying(destination)
        for name in variant.underlyings:        # NIFTY expires on Tuesdays, SENSEX on Thursdays
            row=src.execute("SELECT * FROM expiry_paper_ticks WHERE day=? AND underlying=? ORDER BY ts DESC LIMIT 1",(now.date().isoformat(),name)).fetchone()
            if row is not None and (latest is None or row['ts']>latest['ts']):latest,underlying=row,name
        if held in variant.underlyings and held!=underlying:
            # [EN651] A ticket that is open is read from its own index, whichever index ticked last.
            row=src.execute("SELECT * FROM expiry_paper_ticks WHERE day=? AND underlying=? ORDER BY ts DESC LIMIT 1",(now.date().isoformat(),held)).fetchone()
            if row is not None:latest,underlying=row,held
        if latest is None:return {'status':'NO_NIFTY_SOURCE' if variant.underlyings==('NIFTY',) else 'NO_EXPIRY_SOURCE'}
        if underlying not in allowed and held is None:
            # [EN651] A choice, not an error: nothing is open and no new ticket is wanted on this index.
            return {'status':f'NOT_BUYING_{underlying}','underlying':underlying,'variant':variant.play,'notices':[]}
        spec=UNDERLYINGS[underlying];notes=[]
        observed=datetime.fromisoformat(latest['ts'])
        if not -5<=(now-observed).total_seconds()<=20:return {'status':'STALE_SOURCE'}
        with closing(sqlite3.connect(destination,timeout=1)) as dst:
            dst.execute('CREATE TABLE IF NOT EXISTS e02_state(id INTEGER PRIMARY KEY,payload TEXT NOT NULL)')
            dst.execute('CREATE TABLE IF NOT EXISTS e02_positions(id INTEGER PRIMARY KEY,day TEXT,status TEXT,payload TEXT NOT NULL)')
            with dst:
                dst.execute('BEGIN IMMEDIATE')
                saved=dst.execute('SELECT payload FROM e02_state WHERE id=1').fetchone()
                state=json.loads(saved[0]) if saved else _new_state(now,variant)
                if state['version']!=variant.version:raise ValueError('Unknown E02 state version')
                stale=state['position'] if state['position'] and state['position']['day']!=now.date().isoformat() else None
                if stale:
                    # [EN01] Valued at settlement, recorded and told; it no longer blocks this expiry.
                    event=settle(stale,EP._settlement_spot(src,stale['day'],stale.get('underlying','NIFTY')),now)
                    _save_position(dst,stale)
                    notes.append((f"{stale['day']}:{stale.get('underlying','NIFTY')}:{variant.play}:{stale['id']}:{event['action']}",settle_text(variant,stale,event)))
                    state['cash']=round(state['cash']+booked(stale),2);state['peak']=max(state['peak'],state['cash']);state['position']=None
                if not state.get('day') or state['day']['date']!=now.date().isoformat():
                    dd=state['peak']-state['cash'];scale=0 if dd>=4000 else .25 if dd>=3000 else .5 if dd>=1500 else 1
                    state.update(day=dict(date=now.date().isoformat(),budget=min(DAY_CEILING*day_scale(variant)*scale,state['cash']),spent=0.,trades=0),bars=[],building=None,pending=None,last_decided=None,consumed={})
                    state.pop("decision_counts", None)
                diagnostics = state.setdefault("decision_counts", {}) if variant == E032 else None
                # Reconcile realized cash from immutable closed records before risk admission.
                closed=[json.loads(r[0]) for r in dst.execute("SELECT payload FROM e02_positions WHERE status IN (?,?,?) ORDER BY id",SETTLED)]
                expected=peak=START_CASH
                for p in closed:
                    if not all(math.isfinite(p[k]) for k in ('net_pnl','gross','costs')) or abs(p['gross']-p['costs']-p['net_pnl'])>.02:raise ValueError('E02 malformed close')
                    expected=round(expected+booked(p),2);peak=max(peak,expected)
                if not all(math.isfinite(state[k]) for k in ('cash','peak')) or abs(state['cash']-expected)>.01 or abs(state['peak']-peak)>.01 or state['cash']<0:raise ValueError('E02 cash journal mismatch')
                rows=src.execute("SELECT * FROM expiry_paper_ticks WHERE day=? AND underlying=? AND ts>? ORDER BY ts",(now.date().isoformat(),underlying,state['watermark'] or '')).fetchall()
                completed=None
                for row in rows:
                    bar=_sample(state,row)
                    if bar:completed=bar
                if completed and not timedelta(0)<=(now-datetime.fromisoformat(completed['end']))<timedelta(minutes=1):completed=None
                state['watermark']=latest['ts']
                legs=json.loads(latest['quotes']).get('legs',{});position=state['position'];event=None;events=[]
                if position:
                    packet=latest['ts'];consumed=(state.get('consumed') or {}).get(position['symbol'])
                    raw_q=logged_quote(legs.get(position['symbol']))
                    q=usable(raw_q,consumed,packet,diagnostics)
                    if position['exit_pending']:
                        event=EP._try_exit(position,q,position['lots_open'],position['exit_pending'],now)
                    elif completed:
                        close_q=logged_quote(state.get('last_bar_legs',{}).get(position['symbol']))
                        decision_time=datetime.fromisoformat(completed['end'])
                        if close_q and close_q.bid and close_q.fresh(decision_time):
                            sell=action(position,close_q.bid,completed['s'][3],decision_time)
                            if sell and sell[1]=='TARGET_BASE':event=sell_base(position,q,sell[0],now)
                            elif sell:event=EP._try_exit(position,q,*sell,now)
                    if event:events.append(event)
                    # [EN01] One exit per quote snapshot: a sale (or a latched exit, which already offers every open
                    # lot) has used this tick's bids, so the flat sale waits for the next snapshot.
                    if now.time()>=EP.last_flat(now.date(),flat_time(position)) and position['status']=='OPEN' and not events and not position['exit_pending']:
                        event=EP._try_exit(position,q,position['lots_open'],'FLAT_TIME',now)
                        if event:events.append(event)
                    for ev in events:
                        consumed=consume(consumed,raw_q,packet,ev['lots']*position['lot_size'])
                    state['consumed']={position['symbol']:consumed} if consumed and position['status']=='OPEN' else {}
                    _save_position(dst,position)
                    for ev in events:notes.append((f"{position['day']}:{position['underlying']}:{variant.play}:{position['id']}:{ev['ts']}:{ev['action']}",exit_text(variant,position,ev)))
                    if position['status']=='CLOSED':
                        state['cash']=round(state['cash']+position['net_pnl'],2);state['peak']=max(state['peak'],state['cash']);state['last_close']=now.isoformat();state['position']=None
                if enabled and not state['position'] and underlying in allowed:
                    day=state['day']
                    cool=not state['last_close'] or now-datetime.fromisoformat(state['last_close'])>=timedelta(minutes=5)
                    if completed and completed['end']!=state['last_decided']:
                        state['last_decided']=completed['end']
                        reading=signal(state['bars'], diagnostics)
                        if reading and datetime.fromisoformat(completed['end'])>datetime.fromisoformat(state['activation']) and cool and day['trades']<MAX_TRADES:
                            if book is None:
                                from fno_underlyings import get_instruments_for
                                book=get_instruments_for(underlying)
                            state['pending']=plan(reading,state.get('last_bar_legs',{}),book,datetime.fromisoformat(completed['end']),min(1250.*ticket_scale(variant,reading.direction),day['budget']-day['spent']),state['cash'],variant,underlying,diagnostics=diagnostics)
                    pending=state['pending']
                    if pending:
                        if now>datetime.fromisoformat(pending['expires']) or now.time()>=time(15,0) or day['trades']>=MAX_TRADES:
                            _count(diagnostics, "pending", "expired_or_cutoff")
                            state['pending']=None
                        else:
                            if book is None:
                                from fno_underlyings import get_instruments_for
                                book=get_instruments_for(underlying)
                            q=logged_quote(legs.get(pending['symbol']))
                            con=book.by_symbol.get(pending['symbol']) if book else None
                            if not con or con.name!=underlying or con.expiry!=now.date() or con.lot_size!=spec['lot']:
                                _count(diagnostics, "pending", "contract_identity")
                            elif not q or not q.fresh(now):
                                _count(diagnostics, "pending", "quote_missing_or_stale")
                            elif not q.spread_ok(.10):
                                _count(diagnostics, "pending", "spread")
                            else:
                                lots,price=EP.walk(q.asks,pending.get('lots',1),spec['lot'])
                                schedule=EP.fee_schedule(spec['exchange'])
                                risk=EP.worst_case_loss(price,lots,spec['lot'],schedule) if lots else math.inf
                                if lots and price<=pending['limit'] and risk<=min(1250.*ticket_scale(variant,pending['direction']),day['budget']-day['spent'],state['cash']):
                                    p=EP._new_position(now.date().isoformat(),underlying,variant.play,spec['exchange'],con,price,lots,now,schedule)
                                    p.update(stop=round(price*(1-variant.initial_stop),2),direction=pending['direction'],underlying_stop=pending['underlying_stop'],e02_version=variant.version,data_basis='SAMPLED_10S_FORWARD',e02_policy=policy_for(variant))
                                    _save_position(dst,p);state['position']=p;day['spent']=round(day['spent']+risk,2);day['trades']+=1;state['pending']=None
                                    notes.append((f"{p['day']}:{underlying}:{variant.play}:{p['id']}:BUY",entry_text(variant,p,risk)))
                                    _count(diagnostics, "pending", "filled")
                                else:
                                    reason = "depth" if not lots else "price_chase" if price > pending['limit'] else "budget"
                                    _count(diagnostics, "pending", reason)
                if not enabled:state['pending']=None
                if state['day']['spent']>state['day']['budget']+.01:raise ValueError('E02 daily reserve exceeded')
                if keep_notices and notes:_keep_notices(dst,notes,now)
                _store(dst,state)
                return dict(status='OPEN' if state['position'] else 'OBSERVING',version=variant.version,qualification=QUALIFICATION,cash=state['cash'],day=state['day'],event=event,
                            underlying=underlying,notices=notes,
                            **({"decision_counts": diagnostics} if diagnostics is not None else {}))
