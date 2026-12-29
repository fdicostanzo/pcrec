#!/usr/bin/env python3
"""u2cause: docs/dev/lanes/u2cause_rule.md carried out. If the two differ, the rule file holds.
  python3 -I u2cause_ana.py CELLS.tsv CENSUS.tsv RESULT.tsv ROUNDS > verdict.txt          --selftest: made-up figures
The LAST line printed is the whole outcome:
  VERDICT H1-gcc <state> ...; H1-clang <state> ...; H2-gcc <state> ... | null max X% | judged N
  VERDICT VOID <why>                                        (null over 5 %, a flag, a missing round, answers that differ)
<state> is CONFIRMED, PARTIAL, REFUTED or VOID (too few reproduced cells to judge), each with its median recovery and count."""
import collections, math, os, statistics as st, sys

NULLMAX = 0.05; CONF, REF, SHARE, MINN = 0.75, 0.25, 2 / 3, 5
HYP = (('H1-gcc', 'gcc', 'E', 'NG', 'OLD'), ('H1-clang', 'clang', 'E', 'NG', 'OLD'), ('H2-gcc', 'gcc', 'P', 'NEWA', 'OLDA'))


def pct95(x):
    x = sorted(x)
    return x[min(len(x) - 1, int(math.ceil(0.95 * len(x))) - 1)] if x else 0.0


def fam(c):
    return c.split('-')[0]


def read(path):
    L = [l.rstrip('\n').split('\t') for l in open(path, encoding='latin-1') if l.strip()]
    return [dict(zip(L[0], x)) for x in L[1:]]


def analyse(cells, census, res, rounds):
    out = []; red = []
    V = collections.defaultdict(list); K = collections.defaultdict(list); ans = collections.defaultdict(set); seen = collections.defaultdict(set)
    for l in res:
        f = l.rstrip('\n').split('\t')
        if len(f) != 16:
            red.append('a result line of %d fields' % len(f)); continue
        box, cell, r, i, a, t, unit, n, h, rep, fl, cy, ins, tk, ms, ns = f; t = t.replace('.set', '')
        v = float(cy) if float(cy) > 0 else float(ns)
        V[fam(cell), i, t, a].append(v); K[fam(cell), i, t, a].append((float(ins), float(tk), float(ms)))
        ans[i, t].add((n, h)); seen[fam(cell), i, a].add(r)
        if fl != '0':
            red.append('flag %s %s %s %s %s' % (fl, cell, i, a, t))
    for k, rs in seen.items():
        if len(rs) != rounds:
            red.append('rounds %d of %d: %s %s %s' % (len(rs), rounds, *k))
    for k, s in ans.items():
        if len(s) != 1:
            red.append('answers differ across arms: %s %s' % k)
    C = {(fam(c['compiler']), c['id']): c for c in census}
    med = {k: st.median(v) for k, v in V.items()}
    kmed = {k: tuple(st.median(x[j] for x in v) for j in range(3)) for k, v in K.items()}
    # the null, per compiler family and text: 95th percentile of |log(OLD2/OLD)| over the timed rows
    nl = collections.defaultdict(list)
    for (f, i, t, a), v in med.items():
        if a == 'OLD2' and (f, i, t, 'OLD') in med:
            nl[f, t].append(abs(math.log(v / med[f, i, t, 'OLD'])))
    null = {k: math.exp(pct95(v)) - 1 for k, v in nl.items()}
    for (f, t), v in sorted(null.items()):
        if v > NULLMAX:
            red.append('null %.1f%% over 5%% on %s %s' % (100 * v, f, t))
    out.append('null 95th percentile (OLD2 vs OLD): ' + '; '.join('%s %s %.1f%%' % (f, t, 100 * v) for (f, t), v in sorted(null.items())))
    if red:
        out += ['RED ' + x for x in red[:40]]
        out.append('VERDICT VOID ' + '; '.join(red[:5]) + (' (+%d more)' % (len(red) - 5) if len(red) > 5 else ''))
        return out
    states = []; judged = 0
    for name, f, klass, va, base in HYP:
        rows = []; skipped = collections.Counter()
        for c in cells:
            if fam(c['cell']) != f or c['class'] != klass:
                continue
            i, t = c['alias'], c['text']; cen = C.get((f, i))
            if not cen or cen['state'] != 'ok':
                skipped['not built'] += 1; continue
            if va not in cen['arms'].split():
                skipped['variant n/a'] += 1; continue
            if klass == 'P' and not (cen['pad_only_old'] == 'y' and cen['pad_only_new'] == 'y'):
                skipped['alignment moved more than padding'] += 1; continue
            g = lambda a: med.get((f, i, t, a))
            if None in (g('OLD'), g('NEW'), g(va), g(base)):
                skipped['not timed'] += 1; continue
            qn = g('NEW') / g('OLD'); qv = g(va) / g(base); band = null.get((f, t), 0.0)
            if qn <= 1 + band:
                skipped['not reproduced'] += 1; continue
            rows.append((c['id'], t, qn, qv, (qn - qv) / (qn - 1), qv <= 1 + band, kmed.get((f, i, t, 'OLD')), kmed.get((f, i, t, 'NEW')),
                         kmed.get((f, i, t, va)), c['pattern_esc'], cen['ng_eq_new']))
        total = len(rows) + sum(skipped.values())
        sk = ', '.join('%s %d' % kv for kv in sorted(skipped.items())) or 'none'
        if len(rows) < MINN or len(rows) < (total - skipped['variant n/a'] - skipped['alignment moved more than padding']) / 2:
            st_ = 'VOID'; mr = float('nan')
        else:
            mr = st.median(r[4] for r in rows); share = sum(r[5] for r in rows) / len(rows)
            st_ = 'CONFIRMED' if mr >= CONF and share >= SHARE else 'REFUTED' if mr <= REF else 'PARTIAL'
        judged += len(rows)
        out.append('== %s (class %s, variant %s over %s): %s, median recovery %.2f, cells judged %d of %d; skipped: %s' % (
            name, klass, va, base, st_, mr, len(rows), total, sk))
        for r in sorted(rows, key=lambda r: -r[2]):
            kk = lambda x: '%.2f/%.2f/%.4f' % x if x else '-'
            out.append('  %-7s %-8s NEW/OLD %.3f  %s/%s %.3f  recovery %+.2f  %s  ins/taken/miss old %s new %s var %s  ng_eq_new %s  %s' % (
                r[0], r[1], r[2], va, base, r[3], r[4], 'within' if r[5] else 'OVER', kk(r[6]), kk(r[7]), kk(r[8]), r[10], r[9]))
        states.append('%s %s (r %.2f, n %d)' % (name, st_, mr, len(rows)))
    # the side readings: controls (class W) and the M finding, NEW and each variant, no verdict
    for klass, label in (('W', 'controls: the win the guard must keep'), ('M', 'finding M: mispredicts only, no hypothesis')):
        out.append('== ' + label)
        for c in cells:
            if c['class'] != klass:
                continue
            f, i, t = fam(c['cell']), c['alias'], c['text']; g = lambda a: med.get((f, i, t, a))
            if g('OLD') is None:
                continue
            q = lambda a, b='OLD': '%.3f' % (g(a) / g(b)) if g(a) and g(b) else '-'
            keep = (g('NG') / g('OLD') <= g('NEW') / g('OLD') + null.get((f, t), 0.0)) if g('NG') and g('NEW') else None
            out.append('  %-7s %-8s NEW/OLD %s  NG/OLD %s  NEWA/OLDA %s%s  %s' % (
                c['id'], t, q('NEW'), q('NG'), q('NEWA', 'OLDA'), '' if klass != 'W' else '  kept' if keep else '  LOST', c['pattern_esc']))
    out.append('VERDICT %s | null max %.1f%% | judged %d' % ('; '.join(states), 100 * max(null.values() or [0]), judged))
    return out


def selftest():
    import random
    rnd = random.Random(7); cells = []; census = []; res = []
    def line(fa, i, a, t, r, cy):
        return '\t'.join(['box', fa + '-x-O2', str(r), i, a, t, '1', '1', 'h', '1', '0', '%.4f' % cy, '1', '1', '0.01', '1'])
    def mk(fa, klass, n, qn, qv, arms):
        for k in range(n):
            i = '%s%s%d' % (fa[0], klass, k)
            cells.append(dict(cell=fa + '-x-O2', id=i, alias=i, text='near', **{'class': klass}, pattern_esc='p'))
            census.append(dict(compiler=fa + '-x', id=i, state='ok', arms=' '.join(arms), ng_eq_new='n', pad_only_old='y', pad_only_new='y'))
            for r in range(5):
                j = lambda: 1 + rnd.uniform(-0.002, 0.002)
                base = {'OLD': 2, 'OLD2': 2 * j(), 'NEW': 2 * qn * j(), 'NG': 2 * qv * j(), 'OLDA': 2 * j(), 'NEWA': 2 * qv * j()}
                for a in arms:
                    res.append(line(fa, i, a, 'near', r, base[a] * j()))
    mk('gcc', 'E', 6, 1.5, 1.0, ('OLD', 'NEW', 'OLD2', 'NG'))
    mk('clang', 'E', 6, 1.3, 1.3, ('OLD', 'NEW', 'OLD2', 'NG'))
    mk('gcc', 'P', 6, 1.1, 1.06, ('OLD', 'NEW', 'OLD2', 'NG', 'OLDA', 'NEWA'))
    o = analyse(cells, census, res, 5); v = o[-1]
    ok = [v.startswith('VERDICT H1-gcc CONFIRMED'), 'H1-clang REFUTED' in v, 'H2-gcc PARTIAL' in v]
    o2 = analyse(cells, census, res[:-1], 5); ok.append(o2[-1].startswith('VERDICT VOID rounds'))
    bad = [l.replace('\t1\th\t', '\t2\th\t', 1) if k == 3 else l for k, l in enumerate(res)]
    ok.append(analyse(cells, census, bad, 5)[-1].startswith('VERDICT VOID answers differ'))
    print('u2cause_ana selftest %d of %d' % (sum(ok), len(ok)))
    if not all(ok):
        print('\n'.join(o + o2))
    return 0 if all(ok) else 1


def main(a):
    if a[:1] == ['--selftest']:
        return selftest()
    cells, census, res, rounds = a
    print('\n'.join(analyse(read(cells), read(census), open(res, encoding='latin-1'), int(rounds))))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
