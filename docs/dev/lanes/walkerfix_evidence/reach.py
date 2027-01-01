"""walkerfix part 3: for each form of the text, how many of the timed patterns reach it and the widest one.   reach.py BASE_PCREC SCRATCH   (SCRATCH fresh)
A copy of state_code.c that says which row each state takes is linked with this tree's library; the patterns are kinds.py's whose base artifact holds the walker (what arms.py times)."""
import sys, os, re, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); sys.path[:0] = [H + '/../walkerc_evidence', H]
import kinds as K
B, S = sys.argv[1:3]; os.makedirs(S); t = open(W + '/src/gen/state_code.c').read()
def sub(a, b):
    global t
    assert t.count(a) == 1, a; t = t.replace(a, b)
say = 'if (strstr(w->m->stem, "__walk")) fprintf(stderr, "FORM %s %%s %%d %%d\\n", %s, %s, %s);'
sub('    f->write(w, s);\n', '    ' + say % ('stay', 'f->name', 'count(s->stay, 0, 255)', 's->nway') + '\n    f->write(w, s);\n')
sub('    e->write(w, s);\n', '    ' + say % ('end', 'e->name', 's->nend_way', 's->nway') + '\n    e->write(w, s);\n')
sub('    PCREC_FIRST_ROW(way_forms, r, r->when(&c))->write(w, &c, ind);', '    const WayForm *f = PCREC_FIRST_ROW(way_forms, r, r->when(&c));\n    ' + say % ('way', 'f->name', 'n', 'n') + '\n    f->write(w, &c, ind);')
sub('    if (n < 2) return false;\n', '    if (n < 2) return false;\n    ' + say % ('run', '"line of steps"', 'n', 'n') + '\n')
open(S + '/state_code.c', 'w').write(t)
subprocess.run(['gcc', '-std=gnu11', '-O1', '-w', '-I' + W + '/lib', '-I' + W + '/src', '-o', S + '/pcrec', W + '/cli/main.c', S + '/state_code.c', W + '/build/libpcrec.a'], check=True)
def one(k):
    b = K.emit(B, k)
    if b is None or not K.WALKER.search(b): return None
    r = subprocess.run([S + '/pcrec', '-p', 'rx', '--features', K.feats(k), '-o', '/dev/null', *K.args(k)], capture_output=True, text=True, errors='replace', timeout=300)
    return {(a, n, int(x), int(y)) for a, n, x, y in re.findall(r'(?m)^FORM (\w+) (.+) (\d+) (\d+)$', r.stderr)}
P = K.population()
with ThreadPoolExecutor(8) as X: R = [(k, v[0], f) for (k, v), f in zip(P.items(), X.map(one, P)) if f]
print('%d patterns with the walker\n%-5s %-14s %9s %9s   widest' % (len(R), 'table', 'row', 'corpus', 'others'))
for a, n in sorted({(f[0], f[1]) for _, _, fs in R for f in fs}):
    L = [(f, k, kind) for k, kind, fs in R for f in fs if f[:2] == (a, n)]; c = {bool(z): len({k for f, k, kind in L if (kind == 'corpus') == z}) for z in (True, False)}
    w = max(L, key=lambda q: (q[0][3], q[0][2]) if a != 'stay' or n == 'way' else (q[0][2], q[0][3])); u = {'stay': '%d bytes stay, %d ways', 'end': '%d end ways, %d ways', 'way': '%d ways (%d)', 'run': '%d steps (%d)'}[a] % w[0][2:]
    print('%-5s %-14s %9d %9d   %s: %s %s' % (a, n, c[True], c[False], u, w[1][0], w[1][1].decode('latin-1')[:70].replace('\n', '\\n')))
L = collections.Counter(min(max([f[3] for f in fs if f[0] == 'way'] or [0]), 99) // 5 * 5 for _, _, fs in R); print('patterns by their widest state, ways:', {'%d-%d' % (z, z + 4): L[z] for z in sorted(L)})
