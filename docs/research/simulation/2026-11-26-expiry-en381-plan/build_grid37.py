"""Finite proposal writer/validator only. Does not import trading code or read prices."""
from itertools import product
from pathlib import Path
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent


def cross(**kw):
    return [dict(zip(kw, v)) for v in product(*kw.values())]


def families():
    out = []

    def add(n, title, data, params, priority, novelty):
        out.append(dict(id=f'EN{n}', title=title, evidence=data, priority=priority,
                        novelty=novelty, specification='FAMILIES37.md',
                        cells=[dict(id=f'EN{n}:{i:04}', parameters=p) for i, p in enumerate(params, 1)]))

    add(381, 'Multi-scale trend origin', ['M'], cross(slow_minutes=[20, 40], horizon_minutes=[12, 20, 30]), 'P1', 'Longer physical trajectory, not another 2-minute velocity selector')
    add(382, 'Sequential directional change', ['M'], cross(cusum_threshold=[3., 5.], horizon_minutes=[12, 24]), 'P1', 'Causal run detection rather than a one-bar shock continuation head')
    add(383, 'Expansion with persistence', ['M'], cross(rv_ratio=[1.25, 1.75], horizon_minutes=[12, 24]), 'P1', 'Variance transition and persistence jointly, not raw high volume')
    add(384, 'Distributed accumulation', ['M'], cross(max_increment_share=[.25, .40], horizon_minutes=[12, 24]), 'P1', 'Distinguish many aligned small increments from a single already-priced burst')
    add(385, 'Failed break then durable reclaim', ['M'], cross(reclaim_sigma=[.25, .50], acceptance_minutes=[2, 3]), 'P2', 'Full causal break-rejection-reclaim episode; explicitly challenges failed EN14/30')
    add(386, 'Liquidation exhaustion reversal', ['M'], cross(shock_sigma=[2., 3.], failed_extreme_minutes=[2, 3]), 'P2', 'Rare joint price-volume shock, not broad choppy-market fading')
    add(387, 'Opposite-push failure in a trend', ['M'], cross(pullback_fraction=[.25, .50], reclaim_sigma=[.25, .50]), 'P2', 'Failure of a meaningful opposing move, not time-delay confirmation')
    add(388, 'Range acceptance state machine', ['M'], cross(range_minutes=[20, 40], outside_closes=[2, 3]), 'P2', 'Hold outside observed value rather than fading toward a midpoint')
    add(389, 'Participation-adjusted futures move', ['M'], cross(volume_multiple=[1.5, 2.5], displacement_sigma=[1., 2.]), 'P2', 'Persistent signed progress per participation burst; defeats raw-volume placebo')
    add(390, 'Asymmetric realized path', ['M'], cross(path_minutes=[10, 20], semivariance_share=[.65, .80]), 'P2', 'Directional path asymmetry with a longer holding target; no direction from volatility alone')
    add(391, 'Marginal basket contributors', ['M', 'BASKET'], cross(incremental_weight_share=[.15, .25], clock_minutes=[1, 3]), 'DATA', 'New weighted contributors beyond the current dominant names; not 80% unanimity')
    add(392, 'Sector-to-basket propagation', ['M', 'BASKET'], cross(sector_count=[2, 3], propagation_minutes=[2, 4]), 'DATA', 'Independent sector propagation rather than a correlated second breadth veto')
    add(393, 'Official-event repricing', ['M', 'NEWS'], cross(wait_minutes=[1, 3], horizon_minutes=[12, 24]), 'DATA', 'Receipt-bound event episodes with observed repricing, not hindsight news sentiment')
    add(394, 'Dynamic futures order-flow imbalance', ['Q'], cross(window_seconds=[5, 15, 30], pressure_quantile=[.75, .90]), 'DATA', 'Observed changes at quotes, not static displayed imbalance or imaginary queue events')
    add(395, 'Option bid replenishment', ['Q'], cross(window_seconds=[10, 30], replenishment_quantile=[.75, .90]), 'DATA', 'Sustained executable bid recovery after an observed depletion')
    add(396, 'Cross-market underreaction', ['Q', 'BASKET'], cross(consensus_seconds=[5, 15], catchup_fraction=[.25, .50]), 'DATA', 'Joint current pressure and lagged option repricing, not extrapolated one-minute basis lead')
    add(397, 'OI distribution migration', ['M', 'DATED_OI'], cross(aggregation=['CENTROID', 'NEAR_ATM_SHARE'], window_minutes=[5, 10]), 'P2', 'Distribution changes with known OI publication age; never infer who is short')
    add(398, 'Option-led persistent repricing', ['M'], cross(window_minutes=[5, 10], horizon_minutes=[12, 24]), 'P2', 'Own-contract persistent change beyond shared premium response, not one-bar residual')
    add(399, 'Physical variance versus convexity cost', ['M'], cross(variance_model=['MULTISCALE', 'EWMA'], horizon_minutes=[20, 30]), 'P2', 'Predict physical variance separately; require independent signed drift and full-cost payoff')
    add(400, 'Morning failed-drive recovery', ['M', 'FULL'], cross(opening_range_minutes=[15, 30], wait_minutes=[2, 4]), 'DATA', 'Full-session failed drive and recovery, not a replay of the rejected opening breakout')
    add(401, 'Small nonlinear net-payoff ranker', ['M'], cross(max_depth=[2, 3], payoff_loss=['HUBER', 'SQUARED']), 'P3', 'Bounded interactions in new source-state blocks, not a larger old-eight-feature model')
    add(402, 'Trajectory analog payoff distribution', ['M'], cross(lookback_minutes=[15, 30], distinct_date_neighbors=[10, 20]), 'P3', 'Prior-date trajectory analogs and observed policy payoffs; no best-future-path matching')
    add(403, 'First-passage timing head', ['M'], cross(horizon_minutes=[20, 30], profit_R=[.5, 1.]), 'P3', 'Competing time-to-profit and time-to-damage, beyond the old coarse short-horizon label')
    add(404, 'Policy-matched continuation exit', ['M'], cross(continuation_minutes=[5, 10, 'LEASE_REMAINDER'], value_rule=['MEAN', 'DOWNSIDE_ADJUSTED']), 'P3', 'Learn on actual B-held states and its actual remaining policy, not transferred V0 states')
    add(405, 'Winner stall with economic giveback', ['M'], cross(arm_R=[.5, 1.], stale_extreme_minutes=[3, 5]), 'P3', 'Protect progressed winners while explicitly preserving the large-tail control')
    add(406, 'Structural paid addition', ['M'], cross(add_contract=['SAME', 'ONE_NEARER'], confirmed_gain_R=[.125, .25]), 'P3', 'One new structural opportunity plus marginal payoff at the add price, not averaging down')
    add(407, 'Quantity and fixed-cost amortization', ['M'], cross(max_lots=[1, 3, 'AFFORDABLE_CAP'], initial_cap=[2500, 5000]), 'P4', 'Exact action-specific quantity economics with equal-risk larger-initial controls; no hidden three-lot ceiling')
    add(408, 'Evidence-based allocation', ['M'], cross(allocation=['FIXED', 'SHRUNK_EDGE'], campaign_cap=[2500, 5000]), 'P4', 'Calibrated incremental net and stress loss, not ungrounded confidence or bigger Kelly')
    add(409, 'Non-cannibalizing account scheduler', ['M'], cross(parent_reserve_fraction=[.50, .75], release_minute=[870, 885]), 'P4', 'Keep B capital available and measure blocked opportunity cost in one real account')
    add(410, 'Integrated successor challenge', ['M'], cross(source_count=[1, 2], controller=['FIXED_PROFILE', 'PRIOR_ONLY_SELECTOR']), 'P5', 'Closed policy stack and prior-only selection; no retrospective best-parts cocktail')
    return out


def main():
    fs = families()
    grid = dict(status='PROPOSAL_NOT_EXECUTABLE_FREEZE', families=fs,
                reserved_families=[f'EN{i}' for i in range(411, 421)],
                reservation='Open only after EN381-410 lessons; no returns or nomination promised',
                wallet=30000, max_session_consumed_risk=10000,
                controls_contexts_and_stresses_are_additional=True)
    assert [f['id'] for f in fs] == [f'EN{i}' for i in range(381, 411)]
    cells = [c for f in fs for c in f['cells']]
    assert len({c['id'] for c in cells}) == len(cells)
    for f in fs:
        assert len({json.dumps(c['parameters'], sort_keys=True) for c in f['cells']}) == len(f['cells'])
    for required in ('PLAN37.md', 'README.md', 'REVIEW37.md', 'CONTRACT37.md', 'FAMILIES37.md',
                     'PROTOCOL37.md', 'RESERVE37.md', 'SOURCES37.md', 'audit37.json'):
        assert (HERE / required).is_file(), required
    narrative = (HERE / 'FAMILIES37.md').read_text(encoding='utf-8')
    assert all(f"## {f['id']} " in narrative for f in fs)
    (HERE / 'grid37.json').write_text(json.dumps(grid, indent=2) + '\n', encoding='utf-8', newline='\n')
    log = (HERE / 'mechanics36-review.log').read_text(encoding='utf-8', errors='replace')
    assert 'Ran 18 tests' in log and log.rstrip().endswith('OK')
    audit = json.loads((HERE / 'audit37.json').read_text())
    assert audit['status'] == 'PASS_BOUNDED_REVIEW'
    files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.iterdir()
             if p.is_file() and (p.suffix in ('.py', '.md', '.json', '.log') or p.name == '.gitattributes') and p.name != 'validation37.json'}
    receipt = dict(status='PASS_PROPOSAL_STRUCTURE_AND_BOUNDED_PRIOR_REVIEW_ONLY',
                   families=len(fs), variations=len(cells),
                   family_counts={f['id']: len(f['cells']) for f in fs},
                   reserved_not_implemented=10, mechanics_rerun={'tests': 18, 'status': 'PASS'},
                   prior_review='audit37.json', files=files,
                   source_head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=HERE, text=True).strip(),
                   new_strategy_score=False, profitable_successor_found=False)
    (HERE / 'validation37.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: v for k, v in receipt.items() if k != 'files'}, indent=2))


if __name__ == '__main__':
    main()
