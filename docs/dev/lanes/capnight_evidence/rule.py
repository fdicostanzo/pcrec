"""capnight: section 6 of docs/design/dfa_engine/fixcap_design.md as a program. The rule is that section's; nothing here is chosen.
  python3 -I rule.py --selftest            made-up results: every row of the table is shown to fire
  rule.judge(SET, RUNS)                    used by night.py
SET: rows of set.tsv. RUNS: [run, re-run, second re-run], each {(id, regime): {arm: [ns of one trial, ..]}}; a trial is one code
layout, and trial k of every arm comes from the same program. Arms: ta TWIN, tb TWIN2, sp SPLIT.

How the text is read where it leaves a choice (the reading is rule3.py's, the design's own model of the rule; ruled R-3, 2026-12-29):
  - a cell whose run decides nothing (row 0) is run again, and that run then IS the run: if it reads SLOWER it still needs its one
    confirming re-run (row 1's last sentence). So at most two re-runs, and only for such a cell;
  - a re-run that decides nothing itself sends the cell to the owner;
  - row 3 asks any two runs in a row; it stands beside the cell's own verdict."""
import math, random, statistics as st, sys
FLOOR_LEAST, FLOOR_MOST, CONTROL, GUARD, ONE = .01, .03, 1.06, 1.044, 1.2
REG = 'SNF'
gm = lambda x: math.exp(sum(map(math.log, x)) / len(x))
med = st.median
def iqr(x): q = st.quantiles(x, n=4, method='inclusive'); return q[2] - q[0]
def floor(null, B=10000):
    r = random.Random(6); d = sorted(abs(gm([r.choice(null) for _ in null]) - 1) for _ in range(B)); return max(FLOOR_LEAST, d[int(.95 * B)])

def cell(run, ids, g):
    """One cell of one run: its mean, its floor, whether the control holds, the patterns over 1.2."""
    k = [i for i in ids if (i, g) in run]; m = {i: {a: med(v) for a, v in run[i, g].items()} for i in k}
    null = [m[i]['tb'] / m[i]['ta'] for i in k]; x = {i: m[i]['sp'] / m[i]['ta'] for i in k}; f = floor(null)
    why = [w for w, b in (('floor %.1f %% is above 3 %%' % (100 * (f)), f > FLOOR_MOST), ('TWIN2 reads SLOWER than TWIN', gm(null) > 1 + f),
                          ('TWIN2 x 1.06 does not read SLOWER', not gm([a * CONTROL for a in null]) > 1 + f)) if b]
    return dict(n=len(k), mean=gm(x.values()), null=gm(null), floor=f, void=why, slower=gm(x.values()) > 1 + f, over=[i for i in k if x[i] > ONE], x=x,
                seen={c: gm([a * c for a in null]) > 1 + f for c in (1.08, 1.10)})

def decide_cell(C):
    """C: the cell in each run made so far. (row, verdict, needs another run, the patterns for the owner by row 3)"""
    own = sorted({i for a, b in zip(C, C[1:]) for i in a['over'] if i in b['over']}); c = C[0]
    if c['void'] and len(C) == 1: return 0, 'decides nothing', True, own
    if c['void']:
        if C[1]['void']: return 0, 'UNDECIDED twice: to the owner', False, own
        C = C[1:]; c = C[0]
    if not c['slower']: return 4, 'passes', len(C) == 1 and any(i not in own for i in c['over']), own
    if len(C) == 1: return 1, 'SLOWER, not confirmed yet', True, own
    if C[1]['void']: return 0, 'SLOWER once, its re-run decides nothing: to the owner', False, own
    return (1, 'SLOWER: the switch does not land as it is', False, own) if C[1]['slower'] else (4, 'passes (SLOWER once, not in its re-run)', False, own)

def guard(run, i, g):
    t, s = run[i, g]['ta'], run[i, g]['sp']; r = med(s) / med(t)
    return dict(ratio=r, over=med(s) > med(t) + iqr(t) and r > GUARD)

def decide_guard(G, accepted):
    if not G[0]['over']: return 4, 'passes', False
    if len(G) == 1: return 2, 'slower, not confirmed yet', True
    if not G[1]['over']: return 4, 'passes (slower once, not in its re-run)', False
    return (4, 'slower twice, accepted: ' + accepted, False) if accepted else (2, 'SLOWER twice: to the owner', False)

def judge(SET, RUNS):
    """(cells, guards, the (id, regime) pairs to run again); a watch row (ruling R-4) comes back among the guards, only if it is over 1.2"""
    cells, guards, again = [], [], set()
    for c in dict.fromkeys(r['class'] for r in SET if r['role'] == 'cell'):
        ids = [r['id'] for r in SET if r['role'] == 'cell' and r['class'] == c]
        for g in REG:
            k = [(i, g) for i in ids if (i, g) in RUNS[0]]
            C = [cell(R, ids, g) for R in RUNS if k and k[0] in R]
            if not C: continue
            row, v, more, own = decide_cell(C); cells.append(dict(cls=c, regime=g, runs=C, row=row, verdict=v, owner=own)); again |= set(k) if more else set()
    for r in SET:
        if r['role'] == 'guard':
            k = (r['id'], r['regimes']); G = [guard(R, *k) for R in RUNS if k in R]; row, v, more = decide_guard(G, r['accepted'])
            guards.append(dict(id=r['id'], regime=k[1], runs=G, row=row, verdict=v)); again |= {k} if more else set()
        if r['role'] == 'watch':
            for g in REG:
                G = [med(R[r['id'], g]['sp']) / med(R[r['id'], g]['ta']) for R in RUNS if (r['id'], g) in R]
                if not G or G[0] <= ONE: continue
                row, v, more = (3, 'over 1.2, not confirmed yet', True) if len(G) == 1 else (3, 'over 1.2 twice: to the owner', False) if G[1] > ONE else (4, 'over 1.2 once, not in its re-run', False)
                guards.append(dict(id=r['id'], regime=g, runs=[dict(ratio=x) for x in G], row=row, verdict=v, watch=True)); again |= {(r['id'], g)} if more else set()
    return cells, guards, sorted(again)

# ---- made-up results ----
def made(n, split, null, sd, seed, trials=16):
    """n patterns of 1000 ns; split and null: the true ratio of each pattern (a number, or a list)."""
    r = random.Random(seed); L = lambda v: v if isinstance(v, list) else [v] * n; o = {}
    for i, (s, u) in enumerate(zip(L(split), L(null))):
        w = [1000 * math.exp(r.gauss(0, sd)) for _ in range(trials)]; j = lambda q: [a * q * math.exp(r.gauss(0, sd / 4)) for a in w]
        o['p%02d' % i, 'S'] = dict(ta=w, tb=j(u), sp=j(s))
    return o
def selftest():
    ids = [dict(id='p%02d' % i, role='cell', regimes='S', accepted='') for i in range(12)]; [r.update({'class': 'made'}) for r in ids]
    q = .005; ok = made(12, .8, 1, q, 1); bad = 0; R = lambda s, u=1, k=1: made(12, s, u, q, k); hi = [1.5] + [.79] * 11; wild = [1.12, .9] * 6
    T = [  # name, runs, wanted row, wanted word, wants another run, wants a pattern for the owner
        ('row 4: all gain', [ok], 4, 'passes', False, 0), ('row 4: all equal', [R(1)], 4, 'passes', False, 0),
        ('row 1: 3 % slower, first run', [R(1.03)], 1, 'not confirmed', True, 0), ('row 1: 3 % slower, twice', [R(1.03), R(1.03, 1, 2)], 1, 'does not land', False, 0),
        ('row 1: slower once', [R(1.03), R(1, 1, 2)], 4, 'not in its re-run', False, 0),
        ('row 0: floor above 3 %', [R(1, wild)], 0, 'decides nothing', True, 0), ('row 0: the same, twice', [R(1, wild), R(1, wild, 2)], 0, 'UNDECIDED', False, 0),
        ('row 0: the 1.06 control is not seen', [made(12, 1, .9704, 1e-6, 1)], 0, 'decides nothing', True, 0),
        ('row 0, then sound and equal', [R(1, wild), R(1, 1, 2)], 4, 'passes', False, 0), ('row 0, then sound and slower', [R(1, wild), R(1.03, 1, 2)], 1, 'not confirmed', True, 0),
        ('row 0, then slower twice', [R(1, wild), R(1.03, 1, 2), R(1.03, 1, 3)], 1, 'does not land', False, 0),
        ('row 1, its re-run void', [R(1.03), R(1.03, wild, 2)], 0, 'to the owner', False, 0),
        ('row 3: one at 1.5, eleven at .79, first run', [R(hi)], 4, 'passes', True, 0), ('row 3: the same, twice', [R(hi), R(hi, 1, 2)], 4, 'passes', False, 1),
        ('row 3 in a cell that decides nothing', [R(hi, wild), R(hi, wild, 2)], 0, 'UNDECIDED', False, 1), ('row 3: over 1.2 once', [R(hi), R(.8, 1, 2)], 4, 'passes', False, 0)]
    for name, runs, row, word, more, own in T:
        c, _, again = judge(ids, runs); c = c[0]; good = c['row'] == row and word in c['verdict'] and bool(again) == more and len(c['owner']) == own; bad += not good
        print('%-46s mean %.3f floor %.3f | row %d %s%s%s%s' % (name, c['runs'][0]['mean'], c['runs'][0]['floor'], c['row'], c['verdict'], ' | again: %d' % len(again) if again else '', ' | row 3, to the owner: ' + ' '.join(c['owner']) if c['owner'] else '', '' if good else '   WRONG'))
        if c['runs'][0]['void']: print('%46s because: %s' % ('', '; '.join(c['runs'][0]['void'])))
    for name, rat, sd, runs, acc, row, word in (('row 2: a guard 10 % slower, first run', 1.10, q, 1, '', 2, 'not confirmed'), ('row 2: twice', 1.10, q, 2, '', 2, 'to the owner'), ('row 2: twice, accepted', 1.9, q, 2, 'D242', 4, 'accepted'),
            ('row 2: over 1.044, inside the quartile range', 1.12, .3, 1, '', 4, 'passes'), ('row 2: outside the range, under 1.044', 1.04, q, 1, '', 4, 'passes')):
        G = [dict(id='p00', role='guard', regimes='S', accepted=acc)]; G[0]['class'] = 'guard'
        _, g, again = judge(G, [made(1, rat, 1, sd, k) for k in range(1, runs + 1)]); g = g[0]; good = g['row'] == row and word in g['verdict'] and bool(again) == (word == 'not confirmed'); bad += not good
        print('%-46s ratio %.3f | row %d %s%s' % (name, g['runs'][0]['ratio'], g['row'], g['verdict'], '' if good else '   WRONG'))
    _, g, _ = judge([{**ids[0], 'role': 'guard'}], [made(1, 1.1, 1, q, 1), made(1, 1, 1, q, 2)]); good = 'not in its re-run' in g[0]['verdict']; bad += not good; print('%-46s row %d %s%s' % ('row 2: slower once', g[0]['row'], g[0]['verdict'], '' if good else '   WRONG'))
    for name, rat, row, word in (('watch: 1.3, first run', [1.3], 3, 'not confirmed'), ('watch: twice', [1.3, 1.3], 3, 'to the owner'), ('watch: once', [1.3, 1.1], 4, 'not in its re-run'), ('watch: 1.15', [1.15], None, '')):
        _, g, again = judge([{**ids[0], 'role': 'watch'}], [made(1, x, 1, q, k) for k, x in enumerate(rat, 1)]); good = (not g and not again) if row is None else g[0]['row'] == row and word in g[0]['verdict'] and bool(again) == (len(rat) == 1); bad += not good
        print('%-46s %s%s' % (name, 'row %d %s' % (g[0]['row'], g[0]['verdict']) if g else 'not listed', '' if good else '   WRONG'))
    # row 0's clause "TWIN2 reads SLOWER than TWIN": can it fire? the floor is taken from the same ratios
    r = random.Random(3); hit = 0
    for _ in range(400): hit += (lambda u: gm(u) > 1 + floor(u, 400))([math.exp(r.gauss(r.uniform(0, .05), r.uniform(0, .03))) for _ in range(12)])
    print('row 0, "TWIN2 reads SLOWER than TWIN": %d of 400 made-up nulls with a true shift of 0 to 5 %%' % hit)
    print('rule.py selftest COMPLETE wrong %d' % bad); return bad
if __name__ == '__main__': sys.exit(bool(selftest()) if sys.argv[1:] == ['--selftest'] else __doc__)
