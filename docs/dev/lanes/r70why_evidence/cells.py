"""r70why cells: the night's gcc/clang figures per (row, text) in CYCLES A BYTE, with the text's bytes (r70t.text_set).
  python3 -I cells.py TIMES.tsv TEXTDIR > cells.tsv      columns: id text bytes matches ta tb tn  (medians over 16 layouts)"""
import os, sys, statistics as S, collections as C
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(H), 'r70_evidence/time'))
import r70t
def main(times, tdir):
    v = C.defaultdict(list); m = {}
    for l in open(times):
        i, j, t, mm, a, ns, cy = l.rstrip('\n').split('\t'); v[(i, t, a)].append(float(cy)); m[(i, t)] = mm
    U = {u['id']: u for u in r70t.rows(r70t.POPF)}; nb = {}
    print('id\ttext\tbytes\tmatches\tta\ttb\ttn')
    for (i, t) in sorted(m):
        if i not in nb: nb[i] = {n: len(b) for n, (k, b) in r70t.text_set(U[i], tdir).items()}
        n = nb[i][t]
        print('%s\t%s\t%d\t%s\t%s' % (i, t, n, m[(i, t)], '\t'.join('%.3f' % round(S.median(v[(i, t, a)]) / n, 3) for a in ('ta', 'tb', 'tn'))))
if __name__ == '__main__': main(*sys.argv[1:])
