"""walkfix R-11: whose engine changes.   engines.py A B A.json B.json   (two files of `movers.py hash`, and the compilers that made them)   Asked: every pattern and setting whose text differs."""
import json, os, re, sys, collections
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]; sys.dont_write_bytecode = True
import movers as V
A, B = sys.argv[1:3]; a, b = ({tuple(r[:3]): r[3] for r in json.load(open(f))} for f in sys.argv[3:5]); P = V.population()
def engine(x, k):
    t = V.text(x, (k[1], k[2].encode('latin-1')), k[0])
    return 'refused' if t is None else ' '.join(re.findall(r'(?m)^#define RX_(?:ENGINE|VM_PREFILTER) "(.*)"', t))
M = [k for k in b if k in a and a[k] != b[k]]
with ThreadPoolExecutor(2) as X: R = list(X.map(lambda k: (engine(A, k), engine(B, k)), M))
print('texts that differ', len(M)); C = collections.Counter((k[0], *r) for k, r in zip(M, R) if r[0] != r[1]); [print('  %-8s %s -> %s: %d' % (*k, n)) for k, n in sorted(C.items())]
for k, r in zip(M, R):
    if r[0] != r[1]: print('   ', k[0], k[1] or '-', r[0], '->', r[1], '|', P[k[1], k[2].encode('latin-1')][:24], '|', ascii(k[2])[1:-1][:120])
