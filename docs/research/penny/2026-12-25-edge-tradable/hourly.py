import urllib.request,urllib.parse,json,pickle,os,time
from concurrent.futures import ThreadPoolExecutor
os.makedirs('hr',exist_ok=True); T=[t for t in open('fetch.txt').read().split('\n') if t and not os.path.exists('hr/'+t+'.pkl')]; t0=time.time(); bad=[]
def g(s):
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}.NS?interval=1h&range=730d'
    for k in range(3):
        try:
            x=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=25))['chart']['result'][0]; q=x['indicators']['quote'][0]
            pickle.dump((x.get('timestamp') or [],q.get('open'),q.get('high'),q.get('low'),q.get('close'),q.get('volume')),open('hr/'+s+'.pkl','wb')); return
        except Exception as e:
            c=getattr(e,'code',None)
            if c in (404,400,422): break
            time.sleep(3*(k+1) if c==429 else 1)
    bad.append((s,str(c or 'x')))
with ThreadPoolExecutor(5) as p: list(p.map(g,T))
print('asked',len(T),'failed',len(bad),bad[:12],'seconds',round(time.time()-t0),'have',len(os.listdir('hr')))
