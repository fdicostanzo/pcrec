"""python3 -I nullalt.py TIMES.out LIST.tsv [LABEL] | --selftest: R-69 v2's NULL design (lane r69bt, r69bt_rulings.md item 4).
READS ARMS O AND O2 ONLY: every line of arm N is dropped as it is parsed, before any field of it is split, so no figure of N is
held, computed or printed (the brief: the null is O against O2). Input: ptime.py's line format
`s:ID ARM ROUND text units matches hash repeats flags cy ..`, round k at placement k//4 % 4 (r67time_ptime.py).
The judged cells are the list's stratum c rows (c1..c4), every text present (short included; `--noshort` leaves it out, as
verdict69.py's 111 reading did). For each candidate per-cell FIGURE it prints the null as the verdict readers compute it: the 95th
percentile of |log(O2/O)| over the cells, and the undecided cells (|log(O2/O)| > log 1.03).
Figures (each arm gets the same treatment):
  mean-of-mins   today's: per placement the lowest of its rounds, then the mean of the placements (the frozen rules)
  median-of-mins per placement the lowest of its rounds, then the median of the placements
  min-of-mins    the lowest round over all placements
  mean-of-meds   per placement the median of its rounds, then the mean of the placements
  median-of-meds per placement the median of its rounds, then the median of the placements
  median-of-all  the median of every round;  mean-of-all  the mean of every round (controls)
  PAIRED         per placement: |log(O2/O)| of that placement's lows, the worst placement of the cell (where a placement splits)
Then the DIAGNOSIS of every cell whose null pair is apart by more than 3 % under today's figure: for O and O2, the four rounds of
each placement. A cell whose rounds at ONE placement fall in two levels is split by the PROCESS (a run-to-run state); a cell
whose rounds agree inside each placement but whose placements differ, and where O and O2 agree placement by placement, is not split
by the null at all. The counts of each kind are printed."""
import collections, math, sys

LAY = 4


def parse(lines):
    """(id, text, arm) -> {placement: [cy..]} for arms O and O2 ONLY; N lines are dropped unsplit"""
    V = collections.defaultdict(lambda: collections.defaultdict(list))
    for l in lines:
        h = l.split('\t', 3)
        if len(h) < 4 or h[1] not in ('O', 'O2'):
            continue   # arm N (or a broken line): never split further
        f = l.rstrip('\n').split('\t')
        i, a, k, t, cy = f[0].split(':')[-1], f[1], int(f[2]), f[3].replace('.set', ''), float(f[9])
        V[i, t, a][k // 4 % LAY].append(cy)
    return V


def med(x):
    x = sorted(x)
    n = len(x)
    return x[n // 2] if n % 2 else (x[n // 2 - 1] + x[n // 2]) / 2


FIG = collections.OrderedDict([
    ('mean-of-mins', lambda v: sum(min(r) for r in v.values()) / len(v)),
    ('median-of-mins', lambda v: med([min(r) for r in v.values()])),
    ('min-of-mins', lambda v: min(min(r) for r in v.values())),
    ('mean-of-meds', lambda v: sum(med(r) for r in v.values()) / len(v)),
    ('median-of-meds', lambda v: med([med(r) for r in v.values()])),
    ('median-of-all', lambda v: med([c for r in v.values() for c in r])),
    ('mean-of-all', lambda v: sum(c for r in v.values() for c in r) / sum(len(r) for r in v.values())),
])


def p95(x):
    x = sorted(x)
    return math.exp(x[min(len(x) - 1, int(.95 * len(x)))]) - 1 if x else float('nan')


def cells(V, rows, noshort):
    return sorted((i, t) for i, t, a in V if a == 'O' and i in rows and (i, t, 'O2') in V and not (noshort and t == 'short'))


def report(V, rows, label, noshort=False):
    C = cells(V, rows, noshort)
    out = ['== %s: %d judged c cells (%s), arms O and O2 only' % (label, len(C), 'short left out' if noshort else 'short included')]
    for name, fn in FIG.items():
        d = [abs(math.log(fn(V[i, t, 'O2']) / fn(V[i, t, 'O']))) for i, t in C]
        out.append('  %-15s null p95 %.2f %% | undecided (> 3 %%) %d of %d | max %.1f %%' % (
            name, 100 * p95(d), sum(x > math.log(1.03) for x in d), len(d), 100 * (math.exp(max(d)) - 1) if d else 0))
    pd = [max(abs(math.log(min(V[i, t, 'O2'][z]) / min(V[i, t, 'O'][z]))) for z in V[i, t, 'O']) for i, t in C]
    out.append('  %-15s null p95 %.2f %% | cells with a placement apart > 3 %%: %d of %d' % (
        'PAIRED (worst)', 100 * p95(pd), sum(x > math.log(1.03) for x in pd), len(pd)))
    kind = collections.Counter()
    diag = []
    f0 = FIG['mean-of-mins']
    for i, t in C:
        o, o2 = V[i, t, 'O'], V[i, t, 'O2']
        if abs(math.log(f0(o2) / f0(o))) <= math.log(1.03):
            continue
        within = max(max(r) / min(r) for v in (o, o2) for r in v.values())   # the worst spread of rounds at one placement
        across = max(max(min(r) for r in v.values()) / min(min(r) for r in v.values()) for v in (o, o2))
        k = 'process' if within > 1.03 else 'placement' if across > 1.03 else 'small'
        kind[k] += 1
        diag.append('    %s %-8s %-9s O/O2 today %.3f | ' % (i, t, k, f0(o2) / f0(o)) + ' | '.join(
            'z%d O %s O2 %s' % (16 * z, ','.join('%.4g' % c for c in o[z]), ','.join('%.4g' % c for c in o2[z])) for z in sorted(o)))
    out.append('  the cells apart > 3 %% today, by kind: %s (process = the rounds of one placement fall in two levels; placement = '
               'the rounds agree inside a placement, the placements differ)' % dict(kind))
    return out, diag


def selftest():
    """a process-split cell (rounds in two levels at a placement) moves today's figure and not min-of-mins; a placement-only split
    (O and O2 alike) moves neither; N lines are never read (a malformed N line would raise if split)"""
    rows = {'a', 'b'}
    L = []
    for i, lv in (('a', None), ('b', None)):
        for a in ('O', 'O2', 'N'):
            for k in range(16):
                z = k // 4 % 4
                if i == 'a':   # process split: O2's placement 1 rounds all land high; O's land low once
                    cy = 1.5 if (a == 'O2' and z == 1) or (a == 'O' and z == 1 and k % 4) else 1.0
                else:          # placement only: placement 2 is 1.5 for both arms
                    cy = 1.5 if z == 2 else 1.0
                L.append('x:%s\t%s\t%d\tprose\t1\t1\th\t1\t0\t%s\t8\t1\t0\t1\n' % (i, a, k, cy) if a != 'N' else 'x:%s\tN\tBROKEN\n' % i)
    V = parse(L)
    f0, f2 = FIG['mean-of-mins'], FIG['median-of-mins']
    ok = [('a', 'prose', 'N') not in V,
          abs(f0(V['a', 'prose', 'O2']) / f0(V['a', 'prose', 'O']) - 1.125) < 1e-9,
          abs(f2(V['a', 'prose', 'O2']) / f2(V['a', 'prose', 'O']) - 1) < 1e-9,
          abs(f0(V['b', 'prose', 'O2']) / f0(V['b', 'prose', 'O']) - 1) < 1e-9]
    out, diag = report(V, rows, 'selftest')
    ok.append(any('process' in d for d in diag) and not any(' b ' in d for d in diag))
    print('nullalt selftest', sum(ok), 'of', len(ok))
    return not all(ok)


if __name__ == '__main__':
    if sys.argv[1] == '--selftest':
        sys.exit(selftest())
    rows = {l.split('\t')[0] for l in open(sys.argv[2], encoding='latin-1') if l.split('\t')[5] in ('c1', 'c2', 'c3', 'c4')}
    V = parse(open(sys.argv[1], encoding='latin-1'))
    label = sys.argv[3] if len(sys.argv) > 3 else sys.argv[1]
    for ns in (False, True):
        out, diag = report(V, rows, label, ns)
        print('\n'.join(out))
        if not ns:
            print('\n'.join(diag))
