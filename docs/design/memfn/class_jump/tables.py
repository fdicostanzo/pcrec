"""tables.py OUT... -- class_jump's timing tables (DIRECTIONAL, Mac; class_jump.md §8).

Reads time.sh lines `ROUND TAG CELL ARM MODE X ns/B (min A max B) matches N`. Checks the match
count agrees across every arm of a (cell, mode) (exit 1 if not); prints, per cell and mode, the
LAST round's ns/B for A, DFLT, B0 (b0t), B, BT, the arm-4 variants and C2, with the ratio of
each arm-4 variant to B (the D147 comparison: SIMD vs the best scalar), and the round-to-round
spread (median |r2/r1 - 1| over every arm-cell) when two rounds are given.
"""
import re
import sys
import statistics

LINE = re.compile(r'^(\d+) (\S+) (\S+) (\S+) (\S+)\s+([\d.]+) ns/B \(min ([\d.]+) max ([\d.]+)\) matches (\d+)')
rows = {}
for f in sys.argv[1:]:
    for ln in open(f):
        m = LINE.match(ln)
        if m:
            rnd, tag, cell, arm, mode, x, lo, hi, mt = m.groups()
            rows.setdefault((cell, mode), {}).setdefault(arm, {})[int(rnd)] = (float(x), float(lo), float(hi), int(mt))
bad = 0
for (cell, mode), arms in rows.items():
    counts = {v[3] for a in arms.values() for v in a.values()}
    if len(counts) != 1:
        print('MATCH COUNT DISAGREES', cell, mode, {a: [v[3] for v in r.values()] for a, r in arms.items()})
        bad += 1
order = ['a', 'dflt', 'hors', 'b0t', 'b', 'bt', 'b4', 'b4t', 'b4b', 'b4bt', 'b4f', 'b4ft', 'c2']
if any('unroll' in f for f in sys.argv[1:]):
    order = ['a', 'dflt', 'b0t', 'b', 'bt', 'bf', 'bft', 'bu', 'but', 'b4', 'b4t', 'b4h2', 'b4h2t', 'b4h4', 'b4h4t']
cells = ['d16', 'd20', 'd32', 'd64', 'd1000', 'h32', 'w40']
modes = ['rand', 'eng', 'dlog', 'nmi_short', 'hitdense', 'nearmiss', 'exactk', 'solid']
print('# ns/B, last round; [x] = arm/B for the arm-4 variants (b4*t over bt at h32/w40)')
print('cell  mode       ' + ' '.join('%9s' % a for a in order))
spreads = []
for c in cells:
    for md in modes:
        arms = rows.get((c, md))
        if not arms:
            continue
        out = []
        for a in order:
            r = arms.get(a)
            if not r:
                out.append('%9s' % '-')
                continue
            last = r[max(r)][0]
            if len(r) >= 2:
                ks = sorted(r)
                spreads.append(abs(r[ks[-1]][0] / r[ks[0]][0] - 1))
            out.append('%9.4f' % last)
        print('%-5s %-10s ' % (c, md) + ' '.join(out))
        ref = arms.get('b')
        reft = arms.get('bt', ref)
        rat = []
        for a in ('b4', 'b4b', 'b4f', 'b4t', 'b4bt', 'b4ft'):
            r = arms.get(a)
            base = reft if a.endswith('t') else ref
            if r and base:
                rat.append('%s %.2f' % (a, r[max(r)][0] / base[max(base)][0]))
        aa = arms.get('a')
        if aa and ref:
            rat.append('B/A %.3f' % (ref[max(ref)][0] / aa[max(aa)][0]))
        dd = arms.get('dflt')
        if dd and ref:
            rat.append('B/DFLT %.3f' % (ref[max(ref)][0] / dd[max(dd)][0]))
        b0 = arms.get('b0t')
        if b0 and aa:
            rat.append('B0/A %.3f' % (b0[max(b0)][0] / aa[max(aa)][0]))
        last = lambda a: arms[a][max(arms[a])][0] if a in arms else None
        sc = [last(a) for a in ('b', 'bt', 'bf', 'bft', 'bu', 'but') if last(a)]
        if 'bf' in arms and aa:
            for a in ('bf', 'bft', 'bu', 'but'):
                if a in arms:
                    rat.append('%s/A %.3f' % (a.upper(), last(a) / last('a')))
            if dd:
                rat.append('BF*/DFLT %.3f' % (min(last(a) for a in ('bf', 'bft') if a in arms) / last('dflt')))
        if sc and 'bf' in arms:
            for a in ('b4', 'b4t', 'b4h2', 'b4h2t', 'b4h4', 'b4h4t'):
                if a in arms:
                    rat.append('%s/bestscalar %.2f' % (a, last(a) / min(sc)))
        print('      %-10s ' % '' + '  '.join(rat))
if spreads:
    print('# round-to-round: median |r2/r1 - 1| = %.3f over %d arm-cells; max %.3f'
          % (statistics.median(spreads), len(spreads), max(spreads)))
print('# match-count disagreements: %d' % bad)
sys.exit(1 if bad else 0)
