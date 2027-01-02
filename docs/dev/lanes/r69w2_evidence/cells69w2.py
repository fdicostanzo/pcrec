"""python3 -I cells69w2.py TIMES.out.gz timed69b.tsv [--all]: lane r69w2 (D233 causes for job 114). A READING of job 114's times; it
judges nothing. verdict69b.py's figure (per placement the median of its 4 rounds, then the mean of the 4 placements), per cell
(pattern, text) and arm, over the FRESH rows of stratum c (c1..c4) of both classes. Prints one line per cell whose N/O is over 1.10
(or every cell with --all): id cls text N/O, then O's and N's four placement medians in cycles a byte (short: cycles a call),
and the two-level placements of N (the highest round over the lowest above 1.10). The rounds' placement is k // 4 % 4 (the timer's)."""
import collections, gzip, sys

P, R = 4, 4
NAT = ('prose', 'log', 'source', 'records')
MADE = ('none', 'late', 'dense', 'near', 'freq')
COLS = ('id', 'src', 'cmps', 'pattern_esc', 'args', 'stratum', 'freq', 'share', 'd', 'w', 'bits', 'wt', 'cls', 'set')


def med(x):
    x = sorted(x)
    return (x[1] + x[2]) / 2


def main():
    pats = {f[0]: dict(zip(COLS, f)) for f in (l.rstrip('\n').split('\t') for l in open(sys.argv[2], encoding='latin-1') if l.strip())}
    V = collections.defaultdict(lambda: collections.defaultdict(list))
    op = gzip.open if sys.argv[1].endswith('.gz') else open
    for l in op(sys.argv[1], 'rt', encoding='latin-1'):
        f = l.rstrip('\n').split('\t')
        if len(f) < 10 or ':' not in f[0]:
            continue
        i, a, k, t, cy = f[0].split(':')[-1], f[1], int(f[2]), f[3].replace('.set', ''), float(f[9])
        V[i, t, a][k // R % P].append(cy)
    allc = '--all' in sys.argv
    print('id\tcls\tstratum\twt\targs\ttext\tN/O\tO_pl0..3\tN_pl0..3\tO2_pl0..3\tN_two_level_placements\tpattern')
    for (i, t, a) in sorted(V):
        if a != 'O' or i not in pats or pats[i]['set'] != 'fresh' or pats[i]['stratum'] not in ('c1', 'c2', 'c3', 'c4'):
            continue
        p = pats[i]
        m = {b: [med(V[i, t, b][z]) for z in range(P)] for b in ('O', 'N', 'O2')}
        r = (sum(m['N']) / P) / (sum(m['O']) / P)
        if r <= 1.10 and not allc:
            continue
        two = [z for z in range(P) if max(V[i, t, 'N'][z]) > 1.1 * min(V[i, t, 'N'][z])]
        fmt = lambda v: ' '.join('%.3f' % x for x in v)
        print('\t'.join((i, p['cls'], p['stratum'], p['wt'], p['args'], t, '%.3f' % r, fmt(m['O']), fmt(m['N']), fmt(m['O2']),
                         ','.join(map(str, two)) or '-', p['pattern_esc'])))


main()
