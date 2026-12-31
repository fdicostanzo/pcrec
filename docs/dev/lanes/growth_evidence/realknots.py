"""realknots.py > realknots.txt -- gccwork's 5,766 patterns: how many get a walk, by states and by largest knot; every walk of 64 states or more by name. Emits only; no compiler."""
import os, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); a = sys.argv; sys.argv = [a[0], a[1]]; sys.path[:0] = [H, H + '/../gccwork_evidence']
import cuts, real
def one(x):
    w, (o, p) = x
    try: c = real.emit(o, p, '--engine=dfa')
    except Exception: return (w, 'time out', p)
    return (w, cuts.counts(c), p) if c and '__groups(const' in c else None
P = real.population()
with ThreadPoolExecutor(3) as X: R = [r for r in X.map(one, P) if r]
print(len(P), 'patterns with a group,', len(R), 'get a walk;', sum(r[1] == 'time out' for r in R), 'timed out'); R = [r for r in R if r[1] != 'time out']
for what, i in (('states', 0), ('largest knot', 5), ('registers', 2), ('parts of 64', 7)):
    v = sorted(r[1][i] for r in R); print(what, 'middle %d, 90 %% %d, 99 %% %d, most %d;' % (v[len(v) // 2], v[len(v) * 9 // 10], v[len(v) * 99 // 100], v[-1]), ', '.join('%d or more: %d' % (t, sum(x >= t for x in v)) for t in (2, 32, 64, 128, 256, 512, 1024)))
print('states', 'jumps', 'registers', 'writes', 'C bytes', 'largest knot', 'knots', 'parts', 'where', 'pattern', sep='\t')
for w, k, p in sorted(R, key=lambda r: -r[1][0]):
    if k[0] >= 64 or k[2] >= 32: print(*k, w, p.decode('utf8', 'backslashreplace').replace('\n', '\\n').replace('\t', '\\t')[:110], sep='\t')
