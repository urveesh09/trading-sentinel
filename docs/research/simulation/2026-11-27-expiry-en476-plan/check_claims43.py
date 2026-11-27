"""Check selected reported amounts and numerical limits, without rescoring."""
from hashlib import sha256
from pathlib import Path
import json
import math

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name("2026-11-27-expiry-en461")


def load(name):
    return json.loads((OLD/name).read_text(encoding="utf-8"))


def main():
    target=HERE/"claims43.json"
    assert not target.exists()
    r=load("EN461-index.json")["SENSEX|EN461:0003"]
    old=r["legacy_intents"]["PRIMARY"]
    repaired=r["fixed_intents"]["PRIMARY"]
    assert (old["sale_delay"]["net"],old["sale_delay"]["unresolved"])==(-341501,1)
    assert (repaired["sale_delay"]["net"],repaired["sale_delay"]["unresolved"])==(1039606,0)
    assert repaired["ordinary"]["net"]-old["ordinary"]["net"]==-8784
    assert repaired["writeoff"]["unresolved"]==1
    i=load("EN462-index.json")
    cal={}
    for n,pair in enumerate(((158303,120204),(-49189,-91817),(110735,172873),(-151215,-148107)),1):
        row=i[f"SENSEX|EN462:{n:04d}"]
        metrics=row["paths"]["ADMITTED"]["PRIMARY"]
        actual=tuple(metrics[a]["net"] for a in ("ordinary","adverse"))
        assert actual==pair,(n,actual,pair)
        if n in (1,3):
            assert all(metrics[a]["without_top"]["2"]<0 for a in ("ordinary","adverse"))
        cal[f"EN462:{n:04d}"]={a:{k:metrics[a][k] for k in ("net","funded_dates","campaigns")} for a in ("ordinary","adverse")}
    p=sum(math.comb(10,k)*.1**k*.9**(10-k) for k in range(5,11))
    out=dict(deadline_old_sale_delay_paise=-341501,deadline_repaired_sale_delay_paise=1039606,
             ordinary_repair_delta_paise=-8784,persistent_missing_exit_unresolved=1,
             calibration=cal,
             illustrative_independent_p01_at_least5_of10=p,
             scope="Exact reported metric assertions and illustrative binomial arithmetic; no independent source/model reconstruction",
             inputs={n:sha256((OLD/n).read_bytes()).hexdigest() for n in ("EN461-index.json","EN462-index.json")})
    target.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps(out,sort_keys=True))


if __name__=="__main__":
    main()
