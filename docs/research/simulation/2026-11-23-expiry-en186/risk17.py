"""Paise cash and irreversible purchase commitment; no stop/mark credit."""
import math
from round17 import L4

def paise(v):return int(round(float(v)*100))
def rupees(v):return round(v/100,2)
def sweep(total,current,fraction=.5):return max(current,math.floor(max(total,0)*fraction))

def fee(sp,price,lots,buy):return paise(L4.fee(sp,price,int(lots)*sp.lot,buy))

def reserve(sp,price,lots):
    if lots<=0:return 0
    return paise(price*lots*sp.lot)+fee(sp,price,lots,True)+lots*(paise(sp.order)+1)

def fit(sp,price,room,cash,cap=100000):
    if price<=0 or room<=0 or cash<=0:return 0
    top=min(cap,int(min(room,cash)/max(1,paise(price*sp.lot))))
    for n in range(top,0,-1):
        if reserve(sp,price,n)<=min(room,cash):return n
    return 0

def scale(dd,mode='LEGACY_ABSOLUTE'):
    k=4 if mode=='PROPORTIONAL_4X' else 1
    return 0. if dd>=4000*k else .25 if dd>=3000*k else .5 if dd>=1500*k else 1.

def allowance(settings,cash,drawdown):
    mode=settings.get('controller','LEGACY_ABSOLUTE');s=1. if mode=='LIQUID_FLOOR20000' else scale(drawdown,mode)
    ceiling=paise(settings.get('day_ceiling',10000)*s)
    if settings.get('cash_ceiling','ONE_THIRD_FREE')=='ONE_THIRD_FREE':ceiling=min(ceiling,cash//3)
    ceiling=min(ceiling,cash)
    if mode=='LIQUID_FLOOR20000':ceiling=min(ceiling,max(0,cash-2000000))
    return max(0,ceiling),s

def create(cash,budget):
    return dict(cash=int(cash),opening=int(cash),budget=int(budget),premium=0,buy_fees=0,sell_fixed=0,
                sell_variable=0,escrow=0,pending=0,events=[],max_committed=0,min_cash=int(cash))

def committed(b):return b['premium']+b['buy_fees']+b['sell_fixed']+b['escrow']+b['pending']
def room(b):return max(0,b['budget']-committed(b))
def free(b):return max(0,b['cash']-b['pending']-b['escrow'])

def check(b):
    n=committed(b);b['max_committed']=max(b['max_committed'],n);b['min_cash']=min(b['min_cash'],b['cash'])
    assert n<=b['budget'] and b['cash']>=0 and b['pending']>=0 and b['escrow']>=0,(b['budget'],n,b['cash'])

def pending(b,amount):b['pending']+=int(amount);check(b)
def release(b,amount):b['pending']-=int(amount);check(b)

def buy(b,sp,price,n,event):
    premium=paise(price*n*sp.lot);cost=fee(sp,price,n,True);escrow=n*(paise(sp.order)+1)
    assert premium+cost+escrow<=min(room(b),free(b))
    b['cash']-=premium+cost;b['premium']+=premium;b['buy_fees']+=cost;b['escrow']+=escrow
    b['events'].append(dict(**event,side='BUY',price=price,lots=n,premium=premium,fees=cost,fixed_fee=paise(sp.order),cash=b['cash']))
    check(b)

def sell(b,sp,price,n,event):
    gross=paise(price*n*sp.lot);cost=fee(sp,price,n,False);fixed=paise(sp.order);variable=cost-fixed
    assert variable>=0 and variable<=gross,(price,n,gross,cost)
    b['cash']+=gross-cost;b['sell_fixed']+=fixed;b['sell_variable']+=variable;b['escrow']-=n*(fixed+1)
    b['events'].append(dict(**event,side='SELL',price=price,lots=n,premium=gross,fees=cost,fixed_fee=fixed,cash=b['cash']))
    check(b)

def liquidation(b,sp,positions,prices):
    v=b['cash']
    for p in positions:
        if p['open']:
            bid=prices.get(p['j'])
            if bid is not None:v+=paise(bid*p['open']*sp.lot)-fee(sp,bid,p['open'],False)
    return v
