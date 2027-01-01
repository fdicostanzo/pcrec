"""freshtext: which patterns the mend moves, against unit C.   mend_movers.py UNITC MEND OUT [ENGINE-OR-TUNE ARG ..]   (OUT fresh)   movers.py's population; every mover is compiled with -Wall -Wextra -Werror"""
import collections, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/../walkerc_evidence']
import kinds as K, ident
U, M, O = sys.argv[1:4]; EXTRA = tuple(sys.argv[4:])
def one(a):
    i, (k, kind) = a; u, m = K.emit(U + '/pcrec', k, 'rx', EXTRA), K.emit(M + '/pcrec', k, 'rx', EXTRA)
    if (u is None) != (m is None): return k, kind, 'REFUSED BY ONE', 0, 0, 0, 0, '', ''
    if u is None: return None
    if u == m: return k, kind, None
    f = '%s/%d' % (O, i); open(f + '.c', 'w', encoding='latin-1').write(m); w = [subprocess.run(['gcc', o, '-std=gnu11', '-Wall', '-Wextra', '-Werror', '-c', f + '.c', '-o', f + '.o'], capture_output=True, text=True) for o in ('-O1', '-O2')]
    e = [re.search(r'RX_ENGINE "(\w+)', t)[1] for t in (u, m)]; old = u.count('switch (') ; new = m.count('switch (')
    return k, kind, 'moved', len(re.findall(r'static const void \*const to', m)), old, new, m.count('goto *(at == '), '->'.join(e) if e[0] != e[1] else '', ' '.join(x.stderr[:200] for x in w if x.returncode) + (' GROUP STEP' if re.search(r'__groups\(const.*?static const void \*const to.*?\n}\n', m, re.S) else '')
if __name__ == '__main__':
    os.makedirs(O); P = {k: v[0] for k, v in K.population().items()}
    for name, L in ident.pops():
        for k in L: P.setdefault((k[0] + ('d' if 'd' not in k[0] else ''), k[1]), 'group step: ' + name)
    with ThreadPoolExecutor(8) as X: R = [r for r in X.map(one, enumerate(P.items())) if r]
    V = [r for r in R if r[2]]; print(' '.join(EXTRA) or 'default', ': patterns', len(P), 'accepted', len(R), 'moved', len(V), 'with the entry by an address', sum(r[6] > 0 for r in V), 'engine moved', sum(r[7] != '' for r in V)); print(collections.Counter(r[1] for r in V))
    for r in V: print('%-34s %-3s tables %4d, switches %4d to %4d, entry %d %s %s  %s' % (r[1][:34], r[0][0], r[3], r[4], r[5], r[6], r[7], r[8], r[0][1].decode('latin-1')[:90]))
