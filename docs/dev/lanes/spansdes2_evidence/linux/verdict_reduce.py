"""spansdes2: THE VERDICT RULE's reducer (spans_design.md rev 1, "Measurement plan"; flipcand_design.md "THE VERDICT
RULE, ONE TABLE", applied verbatim). It reads the job's raw rows and prints, per cell, its outcome (rules 1-4), per
regime its verdict, and the one comparison verdict (V1-V4). It decides nothing the table does not: no threshold, no
pooling, no box other than the one that produced the rows.

INPUT (TSV, the job's `runs.tsv`; '#' lines ignored): round  cell  regime  metric  arm  run  value
  round   1, or 2 for the single re-run rule 1 orders (the job writes round 2 only for cells it re-ran)
  metric  `cycles` (a representative cell: five runs per arm) or `instructions` (a population cell: one run)
  arm     A (the unit's deny row: `--memfn=no-<row>`), A2 (arm A again: the A/A pair), B (the default)
  layer   optional 8th column `simd` marks a SIMD-layer cell: its loss is reported, never a regime LOSE (D210)
and the V1 input `--emit-diff FILE`: the job's emit diff of arm B against arm A, one line per moved artifact,
`<pattern-id>\t<axis>` where axis is `named` (inside the arm's axis) or anything else (outside it).

STATISTIC: five runs sorted x[0..4], MED = x[2], IQR = x[3] - x[1]; an instructions cell is one run, IQR 0.
usage: verdict_reduce.py RUNS.tsv --emit-diff DIFF.tsv | verdict_reduce.py --drill"""
import sys

FLOOR = 1.044


def stat(xs):
    xs = sorted(xs)
    if len(xs) == 1:
        return xs[0], 0.0
    if len(xs) != 5:
        raise SystemExit(f'verdict_reduce: a cycles cell needs 5 runs, got {len(xs)}')
    return xs[2], xs[3] - xs[1]


def cell_outcome(r1, r2):
    """r1, r2: {arm: [values]} for round 1 and (or None) round 2. Returns (outcome, note)."""
    def spread(r):
        a, _ = stat(r['A'])
        a2, _ = stat(r['A2'])
        return max(a, a2) / min(a, a2)
    use = r1
    sp = spread(r1)
    note = f'aa={sp:.3f}'
    if sp > FLOOR:
        if r2 is None:
            return 'RERUN', note + ' (rule 1: re-run owed)'
        use = r2
        sp2 = spread(r2)
        note += f' rerun_aa={sp2:.3f}'
        if sp2 > FLOOR:
            return 'UNDECIDED', note
    ref, iqr_ref = stat(use['A'])
    new, iqr_new = stat(use['B'])
    note += f' ref={ref:g} new={new:g} ratio={new / ref:.3f}'
    if new > ref + iqr_ref and new / ref > FLOOR:
        return 'LOSE', note
    if ref > new + iqr_new and ref / new > FLOOR:
        return 'RECOVERED', note
    return 'NEUTRAL', note


def reduce(rows, diff):
    cells = {}
    for rnd, cell, regime, metric, arm, run, value, layer in rows:
        c = cells.setdefault(cell, {'regime': regime, 'layer': layer, 1: {}, 2: {}})
        c[rnd].setdefault(arm, []).append(value)
    out, regimes = [], {}
    for cell, c in sorted(cells.items()):
        oc, note = cell_outcome(c[1], c[2] or None)
        if oc == 'LOSE' and c['layer'] == 'simd':
            oc, note = 'SIMD-LOSS(reported)', note
        out.append(f'cell {cell} regime={c["regime"]} {oc} {note}')
        regimes.setdefault(c['regime'], []).append(oc)
    rv = {}
    for reg, ocs in sorted(regimes.items()):
        v = ('LOSE' if 'LOSE' in ocs else 'UNDECIDED' if ('UNDECIDED' in ocs or 'RERUN' in ocs)
             else 'PASS' if 'RECOVERED' in ocs else 'NEUTRAL')
        rv[reg] = v
        out.append(f'regime {reg} {v}')
    outside = [d for d in diff if d[1] != 'named']
    if outside:
        verdict = 'V1 INVALID (bytes moved outside the arm\'s axis: ' + ', '.join(d[0] for d in outside[:5]) + ')'
    elif any(v in ('LOSE', 'UNDECIDED') for v in rv.values()):
        verdict = 'V2 OWNER'
    elif any(v == 'PASS' for v in rv.values()):
        verdict = 'V3 PASS'
    else:
        verdict = 'V4 STOP'
    out.append(f'VERDICT: {verdict}')
    return out


def parse(path):
    rows = []
    for line in open(path):
        if not line.strip() or line.startswith('#'):
            continue
        f = line.rstrip('\n').split('\t')
        rows.append((int(f[0]), f[1], f[2], f[3], f[4], int(f[5]), float(f[6]), f[7] if len(f) > 7 else ''))
    return rows


def five(base, spread=0.0):
    return [base * (1 + spread * k) for k in (-2, -1, 0, 1, 2)]


def drill():
    """Constructed outcomes through every rule, one verdict each (flipcand's DRILLED BEFORE DATA, r244 lesson 3)."""
    def rows_for(cells):
        rows = []
        for (cell, regime, a, a2, b, layer, rnd) in cells:
            for arm, vals in (('A', a), ('A2', a2), ('B', b)):
                for i, v in enumerate(vals):
                    rows.append((rnd, cell, regime, 'cycles', arm, i, v, layer))
        return rows
    cases = [
        ('(A) one RECOVERED + one LOSE in LIT -> V2 OWNER', [
            ('c1', 'LIT', five(100), five(100), five(80), '', 1),
            ('c2', 'LIT', five(100), five(100), five(120), '', 1)], [], 'V2 OWNER'),
        ('(B) one RECOVERED, rest NEUTRAL -> V3 PASS', [
            ('c1', 'LONG', five(100), five(100), five(50), '', 1),
            ('c2', 'SHORT', five(100), five(100), five(101), '', 1)], [], 'V3 PASS'),
        ('(C) all NEUTRAL -> V4 STOP', [
            ('c1', 'LONG', five(100), five(100), five(103), '', 1)], [], 'V4 STOP'),
        ('(D) A/A spread x1.06, re-run still noisy -> UNDECIDED -> V2 OWNER', [
            ('c1', 'MID', five(100), five(106), five(50), '', 1),
            ('c1', 'MID', five(100), five(107), five(50), '', 2)], [], 'V2 OWNER'),
        ('(E) A/A spread x1.06, re-run quiet and RECOVERED -> V3 PASS', [
            ('c1', 'MID', five(100), five(106), five(50), '', 1),
            ('c1', 'MID', five(100), five(101), five(50), '', 2)], [], 'V3 PASS'),
        ('(F) a ratio past the floor inside the reference IQR -> NEUTRAL -> V4 STOP', [
            ('c1', 'SHORT', five(100, 0.04), five(100, 0.04), five(105), '', 1)], [], 'V4 STOP'),
        ('(G) a SIMD-layer loss is reported, not a regime LOSE -> V3 PASS', [
            ('c1', 'LONG', five(100), five(100), five(50), '', 1),
            ('c2', 'LONG', five(100), five(100), five(130), 'simd', 1)], [], 'V3 PASS'),
        ('(H) emit diff outside the axis -> V1 INVALID', [
            ('c1', 'LONG', five(100), five(100), five(50), '', 1)], [('p7', 'outside')], 'V1 INVALID'),
        ('(I) rule 1 fires and no re-run was written -> UNDECIDED (re-run owed) -> V2 OWNER', [
            ('c1', 'LONG', five(100), five(110), five(50), '', 1)], [], 'V2 OWNER'),
    ]
    bad = 0
    for name, cells, diff, want in cases:
        got = reduce(rows_for(cells), diff)[-1]
        ok = got.startswith('VERDICT: ' + want)
        bad += not ok
        print(f'{"ok  " if ok else "FAIL"} {name}: {got}')
    print('VERDICT: drill', 'PASS' if not bad else f'FAIL ({bad})')
    return bad


def main():
    if sys.argv[1:] == ['--drill']:
        sys.exit(1 if drill() else 0)
    diff = []
    if '--emit-diff' in sys.argv:
        p = sys.argv[sys.argv.index('--emit-diff') + 1]
        diff = [tuple(l.rstrip('\n').split('\t')[:2]) for l in open(p) if l.strip() and not l.startswith('#')]
    else:
        raise SystemExit('verdict_reduce: --emit-diff is required (V1 is checked before any clock is read)')
    for line in reduce(parse(sys.argv[1]), diff):
        print(line)


main()
