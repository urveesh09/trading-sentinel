import json, sys, collections
R = json.load(open(sys.argv[1]))
I = int(sys.argv[2]) if len(sys.argv) > 2 else 0  # 0 = rupees as traded, 4 = per lot
print('units:', 'per 1 lot' if I == 4 else 'as traded (their lots)')
keys = [k for k in R[0] if '|' in k]
base_e = sum(r['NONE|earlier'][I] for r in R); base_r = sum(r['NONE|replace'][I] for r in R)
print(f"trades {len(R)} days {len({r['day'] for r in R})} | actual (model charges) {base_e:,.0f} | plan stop + 60 min, no advisory {base_r:,.0f}")
rise_loss = [r for r in R if r['mfe'] >= 0.08 * r['e'] and r['NONE|earlier'][I] < 0]
print(f"trades that rose 8%+ and still closed at a loss: {len(rise_loss)}, together {sum(r['NONE|earlier'][I] for r in rise_loss):,.0f}")
print(f"{'rule':38} {'mode':8} {'net':>10} {'vs base':>9} {'fired':>6} {'helped':>7} {'hurt':>5} {'days+':>6} {'rise→loss fixed':>15}")
for k in keys:
    name, mode = k.split('|')
    if name == 'NONE': continue
    base = 'NONE|' + mode
    net = sum(r[k][I] for r in R); fired = sum(r[k][1] for r in R)
    diff = [r[k][I] - r[base][I] for r in R]
    byday = collections.defaultdict(float)
    for r, dd in zip(R, diff): byday[r['day']] += dd
    fixed = sum(1 for r in rise_loss if r[k][I] > 0)
    print(f"{name:38} {mode:8} {net:>10,.0f} {net - sum(r[base][I] for r in R):>+9,.0f} {fired:>6} {sum(d > 1 for d in diff):>7} {sum(d < -1 for d in diff):>5} {sum(v > 0 for v in byday.values()):>3}/{len(byday):<2} {fixed:>15}")
