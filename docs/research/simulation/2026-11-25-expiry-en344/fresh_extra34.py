"""Cover the intermediate canonical EC2 LEGACY cells beyond first/last sampling."""
import subprocess,sys
import run34 as Q

Q.verify_freeze();ix=Q.R.read(Q.HERE/'ledger-index34.json');rows=[]
for u in ('NIFTY','SENSEX'):
    cid='EN344:0004';key='|'.join((cid,'MINUTE',u,'LEGACY'))
    z=Q.R.read(Q.CACHE/ix[key]['file']);d=next((d for d in z['days']['adverse'] if d['groups']),z['days']['adverse'][0])
    subprocess.run([sys.executable,'-B',str(Q.HERE/'verify34b.py'),'one',cid,'MINUTE',u,'LEGACY',d['day']],
        check=True,capture_output=True,text=True)
    rows.append(dict(config=cid,lane='MINUTE',index=u,controller='LEGACY',day=d['day']))
Q.R.atomic(Q.HERE/'fresh-extra34.json',dict(status='PASS',rows=rows,scope='Canonical middle-cell LEGACY coverage;no parameter tuning'))
print('FRESH EXTRA34 PASS',len(rows))
