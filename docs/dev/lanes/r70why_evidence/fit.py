"""r70why fit: the night's N-B difference per unit against the walk's own counts (cnt.py), per row and overall.
  python3 -I fit.py CELLS.tsv CNT.tsv [LEG]   CELLS: cells.py output (cycles a byte); CNT: cnt.py output
Per row: least squares  (tn - ta) cycles a unit = a * entries + b * walked  over the row's texts (no intercept).
Prints: the walk's share per text (walked / bytes, entries / byte), the per-row a, b, and the losers' cells with their counts."""
import sys, collections as C, statistics as S
def load(f):
    r = [l.rstrip('\n').split('\t') for l in open(f)]; h = r[0]; return [dict(zip(h, x)) for x in r[1:]]
def main(cells, cnt, leg='gcc', losers=''):
    K = {(x['id'], x['text']): x for x in load(cnt)}; rows = C.defaultdict(list); out = []
    for x in load(cells):
        k = (x['id'], x['text']); c = K.get(k)
        if not c: continue
        n = int(x['bytes']); assert n == int(c['bytes']), k
        d = (float(x['tn']) - float(x['ta'])) * n; E = int(c['entries']); W = int(c['walked'])
        rows[x['id']].append((x['text'], d, E, W, n, float(x['ta']), float(x['tn']), c))
    fits = {}
    for i, v in rows.items():
        see = sum(e * e for _, _, e, _, _, _, _, _ in v); sww = sum(w * w for _, _, _, w, _, _, _, _ in v); sew = sum(e * w for _, _, e, w, _, _, _, _ in v)
        sde = sum(d * e for _, d, e, _, _, _, _, _ in v); sdw = sum(d * w for _, d, _, w, _, _, _, _ in v); det = see * sww - sew * sew
        if det > 0: fits[i] = ((sde * sww - sdw * sew) / det, (sdw * see - sde * sew) / det)
    return rows, fits
if __name__ == '__main__':
    rows, fits = main(*sys.argv[1:4])
    L = set(sys.argv[4].split(',')) if len(sys.argv) > 4 else set()
    print('== per text: the walk share (walked bytes / text bytes) and entries a byte, median over rows [p10, p90]')
    by = C.defaultdict(list)
    for i, v in rows.items():
        for t, d, E, W, n, a, b, c in v: by[t].append((W / n, E / n))
    for t, q in sorted(by.items()):
        w = sorted(x[0] for x in q); e = sorted(x[1] for x in q)
        print('%-8s rows %3d  walked/byte %.3f [%.3f %.3f]  entries/byte %.3f [%.3f %.3f]' % (t, len(q), S.median(w), w[len(w) // 10], w[9 * len(w) // 10], S.median(e), e[len(e) // 10], e[9 * len(e) // 10]))
    for grp, ids in (('losers', [i for i in fits if i in L]), ('others', [i for i in fits if i not in L])):
        A = sorted(fits[i][0] for i in ids); B = sorted(fits[i][1] for i in ids)
        if A: print('== fit %s rows %d: a (cycles an entry) median %.2f [p10 %.2f p90 %.2f]; b (cycles a walked byte) median %.2f [p10 %.2f p90 %.2f]'
                    % (grp, len(A), S.median(A), A[len(A) // 10], A[9 * len(A) // 10], S.median(B), B[len(B) // 10], B[9 * len(B) // 10]))
    for i in sorted(L & set(rows)):
        print('%s a %+.2f b %+.2f' % ((i,) + fits.get(i, (float('nan'),) * 2)))
        for t, d, E, W, n, a, b, c in sorted(rows[i]):
            print('   %-8s B %6.3f N %6.3f c/B  entries/B %.3f  walk/entry %5.2f  h0..h8+ %s' % (t, a, b, E / n, W / max(E, 1), ' '.join(c[k] for k in ('h0', 'h1', 'h2', 'h3', 'h4_7', 'h8p'))))
