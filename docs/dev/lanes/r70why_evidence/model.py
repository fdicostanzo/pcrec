"""r70why model: the night's N-B per cell from the walk's own counts and the row's own `none` figure, no free fit per row.
  python3 -I model.py CELLS.tsv CNT.tsv READING.txt LEG
b_row = N - B on the row's `none` text, cycles a walked byte (the pure walk: one entry, 4096 bytes walked; rows whose fill
is a landmark have no walking `none` and are left out). a = ONE constant, cycles an entry, the median over all cells with
entries/byte >= 0.05 of (d - b_row * walked) / entries. Predicted d = a * entries + b_row * walked; the cell is predicted
a LOSS when d/bytes > 0.10 and d > 5 % of B (the rule's bars, noise left out). Prints the confusion against the reading's LOSS cells."""
import sys, statistics as S
def load(f):
    r = [l.rstrip('\n').split('\t') for l in open(f)]; return [dict(zip(r[0], x)) for x in r[1:]]
cells, cnt, reading, leg = sys.argv[1:5]
K = {(x['id'], x['text']): x for x in load(cnt)}; X = load(cells)
loss = set()
for l in open(reading):
    c = l.split()
    if len(c) > 3 and c[0] == 'LOSS' and c[1] == leg: loss.add((c[2], c[3]))
b = {}
for x in X:
    k = K[(x['id'], x['text'])]
    if x['text'] == 'none' and int(k['walked']) >= 4000: b[x['id']] = float(x['tn']) - float(x['ta'])
q = []
for x in X:
    k = K[(x['id'], x['text'])]; n = int(x['bytes']); E = int(k['entries']); W = int(k['walked'])
    if x['id'] in b and E / n >= .05: q.append(((float(x['tn']) - float(x['ta'])) * n - b[x['id']] * W) / E)
a = S.median(q); qq = sorted(q)
print('%s: rows with a walking none %d; b_row (N-B a walked byte) median %.2f; a (N-B an entry) median %.2f [p10 %.2f p90 %.2f] over %d cells'
      % (leg, len(b), S.median(b.values()), a, qq[len(qq) // 10], qq[9 * len(qq) // 10], len(q)))
tp = fp = fn = tn = 0; miss = []
for x in X:
    if x['id'] not in b: continue
    k = K[(x['id'], x['text'])]; n = int(x['bytes']); E = int(k['entries']); W = int(k['walked']); B = float(x['ta'])
    d = (a * E + b[x['id']] * W) / n; p = d > .10 and d > .05 * B; r = (x['id'], x['text']) in loss
    tp += p and r; fp += p and not r; fn += r and not p; tn += not p and not r
    if r and not p: miss.append('%s %s pred %+.3f obs %+.3f' % (x['id'], x['text'], d, float(x['tn']) - B))
print('predicted LOSS vs the reading: TP %d FP %d FN %d TN %d' % (tp, fp, fn, tn)); [print('  missed', m) for m in miss]
