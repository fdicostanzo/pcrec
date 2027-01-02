"""python3 -I check69w2.py TIMES.out CAUSE.tsv CAUSE_SWAP.tsv PRED.tsv [LOOPS.txt] | --selftest: lane r69w2's reading of its check job
(D233 (3)). It reads the job's times (ptime69w2.py's lines, arms O N O2 NH NA OA) with job 114's figure (verdict69b.py's FIGURE: per
placement the median of its four rounds, then the mean of the four placements) and the counters of the same runs (ins, jumps,
misses a byte), and prints, against the PREDICTIONS committed before the run (PRED.tsv), one line each:
`PRED id MET|MISSED read X (predicted OP V) cells n -- what`. It judges no landing and changes no mark of R-69: a MISSED prediction
is a finding (the cause named for that group is wrong or partial), never a re-run.
PRED.tsv columns: id, set, metric, op, value, what.
  set     GROUP[:TEXTS][@ROWS] over CAUSE.tsv (the job-114 cells over 1.10, cause69w2.py's groups) or SWAP:GROUP[@ROWS] over
          CAUSE_SWAP.tsv (cells where O lost to N by the same rules), or ALL (every cell timed here); TEXTS and ROWS comma lists.
  metric  A/B  the geometric mean over the set of arm A's figure over arm B's;   dJ:A-B the mean taken jumps a byte of A less B's;
          dM:A-B the same for wrong guesses a byte;   null  the 95th percentile of |log(O2/O)|, as 100 * (exp - 1) %;
          n<=X:A/B the count of cells whose A/B is at most X;   X:cross@ARM:ROW the placements (z) where the walk's byte loop
          crosses a 64-byte line in LOOPS.txt (loop69w2.py's output; `lines 2` or more), compared with `=` to value (e.g. 48 or
          0,16 or -).
  op      <= >= = ."""
import collections, math, re, sys

P, R = 4, 4


def med(x):
    x = sorted(x)
    return (x[1] + x[2]) / 2


def load_times(path):
    V = collections.defaultdict(lambda: collections.defaultdict(list))
    Cn = collections.defaultdict(list)
    for l in open(path, encoding='latin-1'):
        f = l.rstrip('\n').split('\t')
        if len(f) < 13 or ':' not in f[0]:
            continue
        i, a, k, t = f[0].split(':')[-1], f[1], int(f[2]), f[3].replace('.set', '')
        V[i, t, a][k // R % P].append(float(f[9]))
        Cn[i, t, a].append((float(f[10]), float(f[11]), float(f[12])))
    M = {k: sum(med(r) for r in v.values()) / len(v) for k, v in V.items() if len(v) == P and all(len(r) == R for r in v.values())}
    C = {k: tuple(sum(x[j] for x in v) / len(v) for j in range(3)) for k, v in Cn.items()}
    return M, C


def load_cause(path):
    out = []
    for l in open(path, encoding='latin-1'):
        if l.startswith(('#', 'id\t')) or l.strip() in ('', 'id'):
            continue
        f = l.rstrip('\n').split('\t')
        out.append((f[0], f[3], f[5]))   # id, text, group
    return out


def load_loops(path):
    X = {}
    for l in open(path, encoding='latin-1'):
        m = re.match(r'LOOP (\S+) (\S+) \d+ \([^)]*\): (.*)$', l.rstrip('\n'))
        if not m:
            continue
        s = X.setdefault((m[1], m[2]), set())
        for c in m[3].split(' | '):
            z = re.match(r'z(\d+) .*lines (\d+)', c)
            if z and int(z[2]) >= 2:
                s.add(int(z[1]))
    return X


def cells(spec, fwd, swp, M):
    src, rest = (swp, spec[5:]) if spec.startswith('SWAP:') else (fwd, spec)
    rows = None
    if '@' in rest:
        rest, r = rest.split('@', 1)
        rows = set(r.split(','))
    texts = None
    if ':' in rest:
        rest, t = rest.split(':', 1)
        texts = set(t.split(','))
    if rest == 'ALL':
        ks = sorted({(i, t) for i, t, _ in M})
    else:
        ks = [(i, t) for i, t, g in src if g == rest]
    return [(i, t) for i, t in ks if (rows is None or i in rows) and (texts is None or t in texts)]


def gm(x):
    return math.exp(sum(map(math.log, x)) / len(x)) if x else float('nan')


def evaluate(pred, M, C, fwd, swp, loops):
    out = []
    for p in pred:
        pid, spec, metric, op, val, what = p
        if metric.startswith('X:cross@'):
            arm, row = metric[8:].split(':')
            got = 'no-listing' if (row, arm) not in loops else ','.join(str(z) for z in sorted(loops[row, arm])) or '-'
            ok = got == val
            out.append('PRED %s %s read %s (predicted = %s) -- %s' % (pid, 'MET' if ok else 'MISSED', got, val, what))
            continue
        cs = cells(spec, fwd, swp, M)
        if metric == 'null':
            ks = [(i, t) for i, t in cs if (i, t, 'O') in M and (i, t, 'O2') in M]
            nl = sorted(abs(math.log(M[i, t, 'O2'] / M[i, t, 'O'])) for i, t in ks)
            x = 100 * (math.exp(nl[min(len(nl) - 1, int(.95 * len(nl)))]) - 1) if nl else float('nan')
        elif metric.startswith(('dJ:', 'dM:')):
            a, b = metric[3:].split('-')
            j = 1 if metric[1] == 'J' else 2
            ks = [(i, t) for i, t in cs if (i, t, a) in C and (i, t, b) in C]
            x = sum(C[i, t, a][j] - C[i, t, b][j] for i, t in ks) / len(ks) if ks else float('nan')
        elif metric.startswith('n<='):
            lim, ab = metric[3:].split(':')
            a, b = ab.split('/')
            ks = [(i, t) for i, t in cs if (i, t, a) in M and (i, t, b) in M]
            x = sum(M[i, t, a] / M[i, t, b] <= float(lim) for i, t in ks)
        else:
            a, b = metric.split('/')
            ks = [(i, t) for i, t in cs if (i, t, a) in M and (i, t, b) in M]
            x = gm([M[i, t, a] / M[i, t, b] for i, t in ks])
        v = float(val)
        ok = (x <= v) if op == '<=' else (x >= v) if op == '>=' else abs(x - v) < 1e-9
        out.append('PRED %s %s read %.3f (predicted %s %s) cells %d -- %s' % (pid, 'MET' if ok else 'MISSED', x, op, val, len(ks), what))
    return out


def table(M, C, fwd):
    g = {(i, t): grp for i, t, grp in fwd}
    arms = ('O', 'N', 'O2', 'NH', 'NA', 'OA')
    out = ['CELL id text group114 | figure O N O2 NH NA OA (cycles a byte; short: a call) | N/O NH/O NA/O OA/O | jumps a byte O N NH NA | misses a byte O N NH']
    for i, t in sorted({(i, t) for i, t, _ in M}):
        if not all((i, t, a) in M for a in arms):
            continue
        f = [M[i, t, a] for a in arms]
        out.append('CELL %s %s %s | %s | %s | %s | %s' % (
            i, t, g.get((i, t), '-'), ' '.join('%.3f' % x for x in f), ' '.join('%.3f' % (f[k] / f[0]) for k in (1, 3, 4, 5)),
            ' '.join('%.3f' % C[i, t, a][1] for a in ('O', 'N', 'NH', 'NA')), ' '.join('%.5f' % C[i, t, a][2] for a in ('O', 'N', 'NH'))))
    return out


def selftest():
    import tempfile, os
    d = tempfile.mkdtemp(prefix='check69w2.')
    L = []
    for i, t, fac in (('b1', 'none', {'N': 1.25, 'NA': 1.0, 'NH': 1.25, 'OA': 1.0}), ('b2', 'near', {'N': 1.4, 'NA': 1.4, 'NH': 1.0, 'OA': 1.0})):
        for a in ('O', 'N', 'O2', 'NH', 'NA', 'OA'):
            for k in range(16):
                cy = 2.0 * fac.get(a, 1.0)
                L.append('r67:%s\t%s\t%d\t%s\t1\t1\th\t1\t0\t%.4f\t9\t%s\t0.001\t1' % (i, a, k, t, cy, '3' if (a == 'N' and t == 'near') else '1'))
    open(d + '/t', 'w').write('\n'.join(L) + '\n')
    open(d + '/c', 'w').write('id\tcls\twt\ttext\tN/O\tgroup\n' + 'b1\twd\ttest\tnone\t1.25\tSTEP\nb2\tz\ttest\tnear\t1.4\tSTOP-PATH\n')
    open(d + '/s', 'w').write('id\n')
    open(d + '/l', 'w').write('LOOP b1 N 0 (rx__search): z0 head 40 len 14 w16 1 w32 1 lines 1 | z16 head 56 len 14 w16 2 w32 1 lines 2 | z32 - | z48 -\n')
    M, C = load_times(d + '/t')
    pred = [('a', 'STEP', 'N/O', '>=', '1.2', ''), ('b', 'STEP', 'NA/O', '<=', '1.03', ''), ('c', 'STOP-PATH', 'NH/O', '<=', '1.05', ''),
            ('d', 'STOP-PATH', 'dJ:N-O', '>=', '1.9', ''), ('e', 'ALL', 'null', '<=', '3', ''), ('f', 'STEP', 'X:cross@N:b1', '=', '16', ''),
            ('g', 'STOP-PATH', 'NA/O', '<=', '1.05', ''), ('h', 'ALL', 'n<=1.05:NA/O', '>=', '1', '')]
    r = evaluate(pred, M, C, load_cause(d + '/c'), load_cause(d + '/s'), load_loops(d + '/l'))
    want = ['MET', 'MET', 'MET', 'MET', 'MET', 'MET', 'MISSED', 'MET']
    ok = [x.split()[2] == w for x, w in zip(r, want)] + [len(r) == len(want), len(table(M, C, load_cause(d + '/c'))) == 3]
    for f in 'tcsl':
        os.unlink(d + '/' + f)
    os.rmdir(d)
    print('check69w2 selftest', sum(ok), 'of', len(ok))
    return 0 if all(ok) else 1


def main():
    if sys.argv[1:2] == ['--selftest']:
        sys.exit(selftest())
    M, C = load_times(sys.argv[1])
    fwd, swp = load_cause(sys.argv[2]), load_cause(sys.argv[3])
    pred = [tuple(l.rstrip('\n').split('\t')) for l in open(sys.argv[4], encoding='latin-1') if l.strip() and not l.startswith('#')]
    loops = load_loops(sys.argv[5]) if len(sys.argv) > 5 else {}
    for l in table(M, C, fwd):
        print(l)
    res = evaluate(pred, M, C, fwd, swp, loops)
    for l in res:
        print(l)
    print('CHECK69W2 predictions %d met %d missed %d' % (len(res), sum(' MET ' in x for x in res), sum(' MISSED ' in x for x in res)))


if __name__ == '__main__':
    main()
