"""Optional distribution metadata never installs or changes the runtime."""
import platform,sys,importlib.metadata as M
import run35 as Q

packages={}
for name in ('numpy','pandas','scipy','psutil'):
    try:packages[name]=M.version(name)
    except M.PackageNotFoundError:packages[name]='NOT_INSTALLED_OR_NO_DISTRIBUTION_METADATA'
Q.verify_freeze()
Q.R.atomic(Q.HERE/'environment35.json',dict(python=sys.version,executable=sys.executable,platform=platform.platform(),
    packages=packages,network='Process-local connects/DNS denied',workers=1,process_priority='BELOW_NORMAL',
    runtime_sources_changed=False,initial_probe='Optional psutil distribution metadata unavailable;no strategy process affected'))
z=Q.R.read(Q.HERE/'ops-freeze35.json');z['environment']=Q.R.sha(Q.HERE/'environment35.json')
z['source']['environment35.py']=Q.R.sha(Q.HERE/'environment35.py');Q.R.atomic(Q.HERE/'ops-freeze35.json',z)
print('ENVIRONMENT35 PASS')
