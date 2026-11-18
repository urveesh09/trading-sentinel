"""Check the proposed family inventory and local handover links; not a score freeze."""
from pathlib import Path
from itertools import product
import hashlib
import json
import re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
FAMILIES={
 'EN126':dict(base=['B0','B1','B2'],contract=['LEGACY','NEAREST_SAME_ROOM'],target=[1.,1.5],hold=[8,12]),
 'EN127':dict(base=['B0','B2'],net_peak_keep=[.5,.7,.85],target=[1.,1.5],runner_age_cap=[4,8]),
 'EN128':dict(base=['B0','B2'],checkpoint=[8,12],progress=['FUTURES','OWN_OPTION'],margin=[0,1]),
 'EN129':dict(calls=['NONE','VETO_STRONG_OPPOSITION','REQUIRE_AGREEMENT'],puts=['NONE','VETO_STRONG_OPPOSITION'],end=[870,900]),
 'EN130':dict(score=['NET_PER_RESERVE','NET_PER_RESERVE_AND_SCENARIO_LOSS','NET_PER_FRICTION'],horizon=[3,6],allocation=['ONE_LOT','MAX_THREE_WITHIN_ROOM']),
 'EN131':dict(deadline_seconds=[2,5,10],ask_cap=[1.02,1.04],revalidation=['UNDERLYING','UNDERLYING_AND_OPTION']),
 'EN132':dict(lookback=[3,5],friction_hurdle=[2,3],target=[.5,1.]),
 'EN133':dict(tolerance_atr=[0.,.5],confirmation_bars=[1,2],second_target=[.5,1.]),
 'EN134':dict(early_fraction=[.25,.5,.75],release=[825,840],early=['B0','EN132_LITERAL']),
 'EN135':dict(shrinkage=[0.,.5,1.],history=[60,'ALL_PRIOR'],instability_penalty=[0,1]),
}
EXPECTED=[24,24,16,12,12,12,8,8,12,12]


def main():
    spec=ROOT/'docs/EXPIRY_RESEARCH_EN126_EN135.md'
    text=spec.read_text(encoding='utf-8')
    out=[]
    for (slot,axes),count in zip(FAMILIES.items(),EXPECTED):
        cells=[dict(id=f'{slot}:{n:04d}',settings=dict(zip(axes,v)))
            for n,v in enumerate(product(*axes.values()),1)]
        assert len(cells)==count
        assert re.search(r'^## '+slot+r' ',text,re.M), slot
        out.append(dict(slot=slot,axes=axes,cells=cells,
            evidence='PACKET_GATED' if slot=='EN131' else 'BAR_RESEARCH'))
    ids=[c['id'] for f in out for c in f['cells']]
    assert len(ids)==len(set(ids))==140
    links=[]
    for name in ('PLAN11.md','REVIEW11.md','SOURCES11.md','README.md','STATUS11.md'):
        assert (HERE/name).is_file(),name
        links.append(name)
    receipt=dict(status='PASS',families=10,cells=140,bar=128,packet_gated=12,
        controls_not_included=True,proposal_only_not_implementation_freeze=True,
        spec_sha256=hashlib.sha256(text.replace('\r\n','\n').encode('utf-8')).hexdigest(),
        spec_hash_encoding='UTF-8, normalized LF',handover_files=links)
    (HERE/'families11-proposed.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    (HERE/'proposal-verification11.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':
    main()
