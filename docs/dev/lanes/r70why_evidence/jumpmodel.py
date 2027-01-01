"""r70why jumpmodel: the READ taken-jump difference per cell against the night's LOSS cells (no timing).
  python3 -I jumpmodel.py CNT.tsv JUMPS-gcc.tsv READING.txt CELLS.tsv
From the x86 gcc reading (cause.md section 2): a walk of k >= 1 bytes costs N k + 3 taken jumps (the guard's jump into the
out-of-line loop, one a byte, the exit jump and its trampoline) and B  k * J_B (J_B = B's jumps a byte, jumps.py: 1 or 2; the
stop falls through); an empty walk (k = 0) costs both 0. So N - B = 3 * (entries - h0) - (J_B - 1) * walked taken jumps a unit.
Predicted LOSS: (N - B) jumps a byte > T, for T in a small sweep; confusion against the reading's LOSS cells (gcc)."""
import sys
def load(f):
    r = [l.rstrip('\n').split('\t') for l in open(f)]; return [dict(zip(r[0], x)) for x in r[1:]]
cnt, jumps, reading, cells = sys.argv[1:5]
J = {x[0]: float(x[4]) for x in (l.rstrip('\n').split('\t') for l in open(jumps)) if len(x) > 4 and x[2] == 'ta' and x[4] != 'jumps'}
loss = {(c[2], c[3]) for c in (l.split() for l in open(reading)) if len(c) > 3 and c[0] == 'LOSS' and c[1] == 'gcc'}
X = {(x['id'], x['text']): x for x in load(cells)}
V = []
for k in load(cnt):
    n = int(k['bytes']); d = 3 * (int(k['entries']) - int(k['h0'])) - (J[k['id']] - 1) * int(k['walked'])
    c = X[(k['id'], k['text'])]; V.append((d / n, (k['id'], k['text']) in loss, (float(c['tn']) - float(c['ta'])), k['id'], k['text']))
print('cells %d, LOSS cells %d' % (len(V), sum(v[1] for v in V)))
for T in (0.0, 0.05, 0.10, 0.20, 0.30, 0.50):
    tp = sum(1 for v in V if v[0] > T and v[1]); fp = sum(1 for v in V if v[0] > T and not v[1])
    fn = sum(1 for v in V if v[0] <= T and v[1]); print('T %.2f jumps a byte: TP %2d FN %2d FP %4d TN %4d' % (T, tp, fn, fp, len(V) - tp - fp - fn))
import statistics as S
pos = [v for v in V if v[0] > 0.10]
print('cells predicted over 0.10 jumps a byte: %d; their measured N-B median %+.3f c/B; the rest median %+.3f' % (len(pos), S.median(v[2] for v in pos), S.median(v[2] for v in V if v[0] <= 0.10)))
for v in sorted(V, key=lambda v: -v[0])[:0]: print(v)
print('missed LOSS cells (predicted <= 0.10):', ' '.join('%s/%s(%+.2f)' % (v[3], v[4], v[0]) for v in V if v[1] and v[0] <= 0.10))
