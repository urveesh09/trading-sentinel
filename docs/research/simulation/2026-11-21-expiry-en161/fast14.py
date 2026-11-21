"""Pure memoization for frozen offline tapes; never a live signal cache."""
import json,sys
import run14 as R

def activate():
    old_rule=R.F.rule;old_signal=R.P.signal;rules={}
    def signature(c):return json.dumps([c.family,c.base,c.settings],sort_keys=True,separators=(',',':'))
    def rule(c):
        k=signature(c)
        if k not in rules:rules[k]=old_rule(c)
        return rules[k]
    def signal(t,c):
        k=signature(c);cache=t.__dict__.setdefault('_frozen_signals_fast14',{})
        if k not in cache:
            a=old_signal(t,c).copy();a.flags.writeable=False;cache[k]=a
        return cache[k]
    R.F.rule=rule;R.P.signal=signal
    def restore():R.F.rule=old_rule;R.P.signal=old_signal
    return restore

def verify_source():
    R.verify_freeze();f=R.read(R.HERE/'freeze-fast14.json')
    for n,h in f['files'].items():assert R.source_sha(R.HERE/n)==h,n

def main():
    verify_source();assert not R.git('status','--porcelain','--',str(R.HERE/'fast14.py'),str(R.HERE/'freeze-fast14.json')),'commit accelerator first'
    activate();command=sys.argv[1]
    if command=='score':__import__('guard14').main()
    elif command=='verify':__import__('verify14').main()
    elif command=='marks':__import__('verify_marks14').main()
    elif command=='aux':__import__('verify_aux14').main()
    elif command=='activity':__import__('activity14').main()
    elif command=='verify-activity':__import__('verify_activity14').main()
    else:raise ValueError(command)

if __name__=='__main__':main()
