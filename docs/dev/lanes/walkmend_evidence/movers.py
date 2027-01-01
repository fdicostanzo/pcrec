"""walkmend: which patterns each row moves, against unit C.   movers.py UNITC WORDS NEWLINE BOTH OUT [ENGINE-OR-TUNE ARG ..]   (OUT fresh; four folders with a pcrec)
walkerc_evidence/movers.py's population (the corpus, that lane's kinds, the group step's). Per pattern: refused by one alone; what row moved it; whether only its
stamps moved; that the two rows together move what either does and no more; every mover compiled -O1 and -O2 -Wall -Wextra -Werror. ODD: a mover whose new text has
neither form of its row, or a moved engine."""
import collections, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/../walkerc_evidence']
import kinds as K, ident
U, A, N, F, O = sys.argv[1:6]; EXTRA = tuple(sys.argv[6:])
TABLE = re.compile(r'static const void \*const to\['); BACK = re.compile(r'if \(at \+ 1 < \w+\) at = \w+ - 1;|while \(at \+ 1 < \w+ && ')
DEF = re.compile(r'(?m)^#define RX_\w+ .*$')
def one(a):
    i, (k, kind) = a; u, w, n, f = (K.emit(x + '/pcrec', k, 'rx', EXTRA) for x in (U, A, N, F))
    if len({x is None for x in (u, w, n, f)}) > 1: return k, kind, 'ODD', 'refused by one', 0, 0, ''
    if u is None: return None
    if u == w == n == f: return k, kind, '', '', 0, 0, ''
    r = ('words ' if w != u else '') + ('newline' if n != u else ''); odd = []
    if ((w != u) or (n != u)) != (f != u): odd.append('together is not the sum')
    bare = lambda t: DEF.sub('', t); stamp = bare(f) == bare(u)
    if w != u and not stamp and not TABLE.search(w): odd.append('no table')
    if n != u and not stamp and not BACK.search(n): odd.append('no such loop')
    g = lambda s: {m.split()[1]: m.split(None, 2)[2] for m in DEF.findall(s)}; x, y = g(u), g(f); d = sorted(q for q in {*x, *y} if x.get(q) != y.get(q))
    if set(d) - {'RX_FINDINGS'}: odd.append('stamps ' + ' '.join(d))
    c = '%s/%d' % (O, i); open(c + '.c', 'w', encoding='latin-1').write(f)
    for o in ('-O1', '-O2'):
        z = subprocess.run(['gcc', o, '-std=gnu11', '-Wall', '-Wextra', '-Werror', '-c', c + '.c', '-o', c + '.o'], capture_output=True, text=True)
        if z.returncode: odd.append(z.stderr[:200])
    return k, kind, 'ODD ' + '; '.join(odd) if odd else 'stamp only' if stamp else 'moved', r, len(TABLE.findall(f)), len(BACK.findall(f)), ' '.join(d)
if __name__ == '__main__':
    os.makedirs(O); P = {k: v[0] for k, v in K.population().items()}
    for name, L in ident.pops():
        for k in L: P.setdefault((k[0] + ('d' if 'd' not in k[0] else ''), k[1]), 'group step: ' + name)
    with ThreadPoolExecutor(16) as X: R = [r for r in X.map(one, enumerate(P.items())) if r]
    V = [r for r in R if r[2]]; print(' '.join(EXTRA) or 'default', ': patterns', len(P), 'accepted', len(R), 'moved', len(V), dict(collections.Counter((r[2].split()[0] + ' ' + r[3]) for r in V)))
    print('by kind:', dict(collections.Counter((r[3], r[1]) for r in V)))
    for r in sorted(V, key=lambda r: (r[3], r[1])): print('%-10s %-16s %-36s %-3s tables %3d loops %2d %s  %s' % (r[2], r[3], r[1][:36], r[0][0], r[4], r[5], r[6], ascii(r[0][1].decode('latin-1'))[1:-1][:110]))
