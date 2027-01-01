"""onewriter2: a text that was only respelled is the same object code.   samecode.py walker NEW_PCREC RUNDIR   the 492 patterns' Zs.o and Zn.o of the timed run against the new spelling's
   samecode.py group NEW_PCREC   every pattern of ident.py's populations with a group step: OW_FORM=S against today's text, --engine=dfa, where the walker is not in it"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import pop, ident
def code(t, fn):
    open(fn + '.c', 'w', encoding='latin-1').write(t); pop.must('gcc', '-O2', '-w', '-c', fn + '.c', '-o', fn + '.o'); return dump(fn + '.o')
def dump(o): return pop.must('objdump', '-s', '-j', '.text', '-j', '.rodata', '-j', '.data.rel.ro.local', o).split('\n', 3)[-1]
S = os.environ.get('SAME_DIR') or os.environ['PCREC_TMPDIR'] + '/scratch/onewriter2/same'; os.makedirs(S, exist_ok=True)
if sys.argv[1] == 'walker':
    N, D = sys.argv[2:4]; X = json.load(open(D + '/pop.json'))
    def one(x):
        k = (x['k'][0], x['k'][1].encode('latin-1')); r = []
        for p, f in (('Zs', 'S'), ('Zn', 'N')):
            t = pop.emit(N, k, p, f); r.append((code(t, '%s/w%d%s' % (S, x['n'], p)) == dump('%s/%d/%s.o' % (D, x['n'], p)), t == open('%s/%d/%s.c' % (D, x['n'], p), encoding='latin-1').read()))
        return x['k'][1], r
    with ThreadPoolExecutor(4) as P: R = list(P.map(one, X))
    print('patterns %d, artifacts %d: object code equal %d, text equal %d' % (len(R), 2 * len(R), sum(a for _, r in R for a, _ in r), sum(b for _, r in R for _, b in r)), [k for k, r in R if not all(a for a, _ in r)][:5])
else:
    N = sys.argv[2]; ks = {k for name, L in ident.pops() for k in L}
    def two(a):
        i, k = a; b = pop.emit(ident.W + '/build/pcrec', k, 'rx', '', ('--engine=dfa',))
        if b is None or '__groups(const' not in b or '_targets_0[' in b: return None
        t = pop.emit(N, k, 'rx', 'S', ('--engine=dfa',)); return k, t == b, code(t, '%s/gt%d' % (S, i)) == code(b, '%s/gb%d' % (S, i))
    with ThreadPoolExecutor(4) as P: R = [r for r in P.map(two, enumerate(sorted(ks))) if r]
    print('patterns with a group step and no walker %d: text equal %d, object code equal %d' % (len(R), sum(r[1] for r in R), sum(r[2] for r in R)), [r[0] for r in R if not r[2]][:5])
