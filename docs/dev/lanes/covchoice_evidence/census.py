"""covchoice census: which corpus patterns take the window search ("cover") today, and what row 2 declined gives.
  python3 -I census.py TREE OUT   (env J: processes)   -> OUT/census.tsv, OUT/c/<id>.{COV,UNA}.c
Population: every distinct (pattern, encoding, icase) of tests/**/*.rxt (docs/dev/optloop/artrev/gen/census.py corpus_pop),
--features all, default flags, whose artifact stamps RX_DFA_SCAN "cover". UNA = the same tree, --memfn=no-window-search."""
import collections, hashlib, importlib.util, os, re, subprocess, sys
from multiprocessing import Pool
TREE, OUT = map(os.path.abspath, sys.argv[1:3]); os.environ['CORPUS'] = TREE; P = TREE + '/build/pcrec'
os.environ['PCREC'] = P; sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location('g', TREE + '/docs/dev/optloop/artrev/gen/census.py'); sv = sys.argv; sys.argv = ['x']
G = importlib.util.module_from_spec(s); s.loader.exec_module(G); sys.argv = sv; G.CORPUS = TREE; G.PCREC = P
esc = lambda b: b.decode('latin-1').encode('unicode_escape').decode()
def comp(r, extra=()):
    q = subprocess.run([P, '-p', 'rx', *G.opts(r, extra), '-o', '-', '--pattern', r['pat']], capture_output=True, timeout=120)
    return q.stdout.decode('latin-1') if q.returncode == 0 else None
st = lambda t, n: (re.search(r'^#define RX_%s "?(.*?)"?$' % n, t, re.M) or [0, '-'])[1]
def form(t):
    """the cover's own search, read off the emitted text"""
    b = t[re.search(r'^(?:static [^;\n]*?)?int rx__(?:find|search)\(const[^;]*?\)\n\{', t, re.M).start():]; b = b[:b.index('\n}')]
    x = ' '.join(l for l in b.split('\n') if 'scan_position = ({' in l)
    if not x: return 'no-site'
    if '_ofsskip(' in x: return 'two-memchr'      # two byte searches running side by side, in a function
    if re.search(r'mf\d+_sh\[', x): return 'hop'
    if re.search(r'mf\d+_ha\b', x): return 'two-memchr'
    if re.search(r'\bmem(chr|mem)\(', x):
        v = x[x.rindex(')) break; if (') + 12:]; v = v[:v.index('_f = 1')]      # the test of the rest of the window
        return 'one-byte' if v.startswith('(1)') else 'memchr+literal' if not re.search(r'[<>]=|!=|_st|==(?! rx_w)', re.sub(r'rx_w\d\([^()]*\) == rx_w\d\("[^"]*"\)|!memcmp\([^()]*\)', '', v)) else 'memchr+test'
    if '_WV(' in x: return 'walk-table' if re.search(r'#define \w+_WV\(.*st\[', t) else 'walk'
    return 'other'
def one(r):
    t = comp(r)
    if t is None: return None
    if st(t, 'DFA_SCAN') != 'cover': return ('n', st(t, 'DFA_SCAN'))
    u = comp(r, ['--memfn=no-window-search']); i = hashlib.sha256(r['pat'] + r['enc'].encode() + b'i' * r['icase']).hexdigest()[:10]
    for a, x in (('COV', t), ('UNA', u or '')): open(f'{OUT}/c/{i}.{a}.c', 'w', encoding='latin-1').write(x)
    b = t[re.search(r'^(?:static [^;\n]*?)?int rx__(?:find|search)\(const[^;]*?\)\n\{', t, re.M).start():]; tx = hashlib.sha256((b[:b.index('\n}')] + ''.join(re.findall(r'^(?:static const unsigned char rx_mf|#define RX_MF).*$', t, re.M))).encode()).hexdigest()[:10]
    return ('c', i, r['enc'], int(r['icase']), form(t), st(u, 'DFA_SCAN') if u else 'refused', st(u, 'DFA_PREFILTER') if u else '-', st(u, 'DFA_START') if u else '-', tx, esc(r['pat']))
if __name__ == '__main__':
    R = G.corpus_pop(); R = R[0] if isinstance(R, tuple) else R; N = collections.Counter(); K = []
    with Pool(int(os.environ.get('J', '4'))) as p:
        for x in p.imap(one, R, chunksize=16):
            if x is None: N['refused'] += 1
            elif x[0] == 'n': N[x[1]] += 1
            else: N['cover'] += 1; K.append(x[1:])
    open(OUT + '/census.tsv', 'w', encoding='latin-1').write('id\tenc\ticase\tform\tuna_scan\tuna_prefilter\tuna_start\tsearch_text\tpattern_esc\n' + ''.join('\t'.join(map(str, k)) + '\n' for k in K))
    print('corpus rows', len(R), dict(N)); print('distinct search texts', len({k[7] for k in K}))
    for f, c in (('form', 3), ('una scan', 4), ('una prefilter', 5), ('una start', 6)): print(f, collections.Counter(k[c] for k in K).most_common())
    print('form x una prefilter', collections.Counter((k[3], k[5]) for k in K).most_common())
