"""Small exact null counterexample for the scope of the old sign-flip gate."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
OLD=HERE.with_name("2026-11-27-expiry-en476")
sys.path.insert(0,str(OLD))
import common43
import numpy as np
from gates43 import p_pair


def main():
    # Both fill columns are deliberately identical; dependence is allowed.
    # This is a null-control calculation, not a market or synthetic trading score.
    p=p_pair(np.full((5,2),10000,dtype=np.int64))
    assert p==1/32
    mean=.9*100+.1*(-900)
    assert abs(mean)<1e-12
    result=dict(scope="Local sign-flip mean-null counterexample, not a rerun of the full EN477 selection pipeline",
        observations=5,local_p_all_positive=p,alpha=.05,
        example_distribution_rupees=[dict(value=100,probability=.9),dict(value=-900,probability=.1)],
        null_expected_rupees=mean,probability_of_all_positive=.9**5,
        lower_bound_on_false_rejection_if_used_as_general_mean_test=.9**5,
        interpretation="Sign-flip exactness requires symmetry/invariance. Mean zero alone is insufficient. No historical money changed.")
    target=HERE/"skew-null44.json"
    if target.exists(): assert json.loads(target.read_text())==result
    else: target.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps(result))


if __name__=="__main__": main()
