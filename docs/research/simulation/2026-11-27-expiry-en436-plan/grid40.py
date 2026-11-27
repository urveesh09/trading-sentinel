"""Finite proposal grid; builds no models, reads no market data and computes no P&L."""
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFINITIONS = (
    (436, 'Economically sized moderate-move engine', {
        'target_friction_multiple': (3, 6, 12), 'invalidation': ('INDEX_NOISE', 'EPISODE_DAMAGE')}),
    (437, 'Intrinsic-event entry states', {
        'noise_multiple': (1, 2, 3), 'event': ('CONFIRMED_CHANGE', 'OVERSHOOT_RESUMPTION')}),
    (438, 'Option-demand recovery', {
        'residual_minutes': (10, 30), 'expression': ('ALIGNED_SINGLE_ITM', 'JOINT_ATM_PAIR')}),
    (439, 'Conditional rupee value and direction quality', {
        'model': ('DIRECT_NET_RIDGE', 'CONDITIONAL_CLASS_VALUE'),
        'features': ('TIME_COST', 'INDEX_PATH', 'INDEX_OPTION_RESPONSE')}),
    (440, 'Payoff-aware contract routing', {
        'source': ('B_EVENTS', 'ACTIVE'),
        'picker': ('MINIMUM_FRICTION_PER_SENSITIVITY', 'CONDITIONAL_NET', 'DOWNSIDE_ADJUSTED_NET')}),
    (441, 'Marginal hold value', {
        'estimator': ('SHRUNK_STATE_MEAN', 'CONDITIONAL_NET_RIDGE', 'CONDITIONAL_CLASS_VALUE'),
        'extra_horizon_minutes': (10, 20)}),
    (442, 'Directional starter to convex exposure', {
        'roll': ('ITM1_TO_ATM', 'ITM1_TO_ORIGINAL_OTM', 'ATM_TO_ORIGINAL_OTM'),
        'milestone_ATR20': (1, 2)}),
    (443, 'Old option information in a new payoff domain', {
        'information': ('OPTION_IMPLIED_LEVEL', 'BROAD_OI_CHANGE', 'BOTH'),
        'use': ('SIDE_VALUE', 'QUALITY_ONLY')}),
    (444, 'Chronological history and index sharing', {
        'history': ('EXPANDING', 'LAST_120_ELIGIBLE_DATES'),
        'sharing': ('SEPARATE_INDEX', 'SHARED_WITH_INDEX_INTERACTIONS')}),
    (445, 'Dual-purpose wallet opportunity cost', {
        'B_reserved_headroom_rupees': (2500, 5000),
        'allocation': ('B_FIRST', 'RELEASE_AFTER_IDLE', 'MARGINAL_NET_RANK')}),
)


def build():
    families = []
    for number, name, axes in DEFINITIONS:
        keys = list(axes)
        cells = [dict(id=f'EN{number}:{i:04d}', parameters=dict(zip(keys, v)))
                 for i, v in enumerate(product(*axes.values()), 1)]
        families.append(dict(id=f'EN{number}', name=name, cells=cells))
    return dict(status='PROPOSAL_NOT_SCORED', date='2026-11-27', base='fd416b6c',
                wallet_rupees=30000, maximum_daily_loss_rupees=10000,
                primary_cells=sum(len(f['cells']) for f in families),
                controls='Named matched controls in FAMILIES40.md; registered before implementation score',
                definitions='FAMILIES40.md', execution_contract='PROTOCOL40.md',
                families=families)


if __name__ == '__main__':
    proposal = build()
    assert proposal['primary_cells'] == 56
    (HERE / 'grid40.json').write_text(json.dumps(proposal, indent=2) + '\n', encoding='utf-8', newline='\n')
    print('Ten families, 56 finite primary cells; no score executed')
