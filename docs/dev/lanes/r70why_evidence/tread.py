"""r70why tread: reads tcheck's times.tsv -> per (row, variant, text): B, B2, N medians over placements 0-3 (cycles a byte),
N - B, |B2 - B|, and N - B an entry (cnt_denseK.tsv / cnt.tsv counts); then the night's figure for the same cell.
  python3 -I tread.py TIMES.tsv CNT.tsv CNT_DENSEK.tsv NIGHT_CELLS.tsv"""
import sys, statistics as S, collections as C
def load(f):
    r = [l.rstrip('\n').split('\t') for l in open(f)]; return [dict(zip(r[0], x)) for x in r[1:]]
times, cnt, cntk, night = sys.argv[1:5]
K = {(x['id'], x['text']): (int(x['entries']), int(x['walked'])) for x in load(cnt)}
for l in open(cntk):
    c = l.rstrip('\n').split('\t'); K[(c[0], c[1])] = (int(c[4]), int(c[5]))
NI = {(x['id'], x['text']): float(x['tn']) - float(x['ta']) for x in load(night)}
v = C.defaultdict(list); nb = {}
for l in open(times):
    i, var, j, t, n, a, cy = l.rstrip('\n').split('\t'); v[(i, var, t, a)].append(float(cy)); nb[(i, t)] = int(n)
keys = sorted({k[:3] for k in v})
print('id var text   B      B2     N     N-B   |B2-B|  N-B/entry  night N-B')
for i, var, t in keys:
    B, B2, N = (S.median(v[(i, var, t, a)]) for a in ('ta', 'tb', 'tn')); e = K.get((i, t), (0, 0))[0]
    d = N - B; pe = d * nb[(i, t)] / e if e else float('nan'); ni = NI.get((i, t)) if t in ('dense', 'none', 'log', 'shfox') else None
    print('%s %-6s %-7s %6.3f %6.3f %6.3f %+6.3f %6.3f %+8.2f %s' % (i, var, t, B, B2, N, d, abs(B2 - B), pe, '%+.3f' % ni if ni is not None else ''))
