"""Ensure infeasible learned support is never presented as an active forecast."""
import run14 as R

def main():
    f=R.read(R.HERE/'freeze-fast14.json');assert R.source_sha(__file__)==f['files']['verify_model_support14.py']
    pre=R.read(R.HERE/'preflight14.json')['cells']['EN168:0001'];raw=R.Records(R.read(R.HERE/'ledger-index14.json'));rows=[]
    for c in R.F.registry():
        if c.family!='EN168' or c.kind!='CELL':continue
        for u in pre:
            k=c.id+'|'+u;r=raw[k]
            for sc,s in r['model_stats'].items():
                assert s.get('qualified',0)==0 and s.get('continues',0)==0,(k,sc,s)
                rows.append(dict(key=k,scenario=sc,decisions=s.get('decisions',0),max_prior_states=s.get('max_prior_states',0),trained=False))
    R.atomic(R.HERE/'verification-model-support14.json',dict(status='PASS',candidate_scenarios=rows,transport_scope='underlying cache shares old SENSEX context; both below100, no qualified action; see MODEL_SCOPE14.md',source_sha=R.source_sha(__file__)))
    print('MODEL SUPPORT PASS',len(rows),'all genuinely untrained')

if __name__=='__main__':main()
