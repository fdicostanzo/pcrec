"""loopstep census: which corpus patterns carry each fault's lines, by route.
  python3 -I census.py TREE OUT   (env J: processes)  -> OUT/census.tsv, OUT/c/<text id>.c (one file a distinct artifact)
Population: every distinct (pattern, encoding, icase) of tests/**/*.rxt (covchoice's census.py), --features all, two settings:
def (default) and nocap (--no-captures). T: the scan's start-state block holds the test for enough bytes. J: a landmark walk.
loops: every one-line or two-line `while (..) x++` of the artifact, by its variable."""
import collections, hashlib, importlib.util, os, re, subprocess, sys
from multiprocessing import Pool
TREE, OUT = map(os.path.abspath, sys.argv[1:3]); os.environ['CORPUS'] = TREE; P = TREE + '/build/pcrec'
os.environ['PCREC'] = P; sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location('g', TREE + '/docs/dev/optloop/artrev/gen/census.py'); sv = sys.argv; sys.argv = ['x']
G = importlib.util.module_from_spec(s); s.loader.exec_module(G); sys.argv = sv; G.CORPUS = TREE; G.PCREC = P
esc = lambda b: b.decode('latin-1').encode('unicode_escape').decode()
FLOOR = re.compile(r'^ {8,}if \(subject_length - scan_position < (\d+)ULL\) return 0;\n', re.M)
st = lambda t, n: (re.search(r'^#define RX_%s "?(.*?)"?$' % n, t, re.M) or [0, '-'])[1]
def comp(r, extra=()):
    q = subprocess.run([P, '-p', 'rx', *G.opts(r, extra), '-o', '-', '--pattern', r['pat']], capture_output=True, timeout=120)
    return q.stdout.decode('latin-1') if q.returncode == 0 else None
def shape(t):
    """the start-state block that holds the test: which search text stands before it"""
    m = FLOOR.search(t)
    if not m: return '-'
    b = t[t.rindex('(size_t)-1) {\n', 0, m.start()):m.start()]; b = re.sub(r'//.*|/\*.*?\*/', '', b, flags=re.S)
    w = re.search(r'while \(scan_position( \+ 1)? < subject_length && !\w+\[subject\[scan_position\]\]\) scan_position\+\+;', b)
    if w: return 'table-loop' + ('+1' if w[1] else '')
    if '_ofsskip' in b or 'cand = ' in b: return 'window-skip'
    if 'memchr(' in b: return 'memchr'
    if 'while' in b: return 'other-loop'
    return 'none' if not b.split('\n', 1)[1].strip() else 'other'
def one(r):
    o = []
    for k, x in (('def', []), ('nocap', ['--no-captures'])):
        t = comp(r, x)
        if t is None: o.append((k, None)); continue
        i = hashlib.sha256(t.encode('latin-1')).hexdigest()[:12]; f = f'{OUT}/c/{i}.c'
        if not os.path.exists(f): open(f, 'w', encoding='latin-1').write(t)
        m = FLOOR.search(t)
        o.append((k, i, st(t, 'ENGINE'), st(t, 'DFA_SCAN'), st(t, 'DFA_PREFILTER'), st(t, 'VM_START_SCAN'), m[1] if m else '0', shape(t), len(re.findall(r'\blandmark_position\+\+', t)), ','.join(sorted(set(re.findall(r'(?:while|for) \([^\n]*\)\s*(\w+)\+\+;', t)))) or '-'))
    return r['enc'], int(r['icase']), esc(r['pat']), o
if __name__ == '__main__':
    os.makedirs(OUT + '/c'); R = G.corpus_pop(); R = R[0] if isinstance(R, tuple) else R; C = {k: collections.Counter() for k in ('def', 'nocap')}; L = []
    with Pool(int(os.environ.get('J', '8'))) as p:
        for e, ic, pat, o in p.imap(one, R, chunksize=16):
            for x in o:
                k = x[0]; c = C[k]
                if x[1] is None: c['refused'] += 1; continue
                c['compiled'] += 1; c['route', x[2], x[3]] += 1; L.append((x[0], x[1], e, ic, *x[2:], pat))
                if x[6] != '0': c['T'] += 1; c['T route', x[2], x[3]] += 1; c['T shape', x[7]] += 1
                if x[8]: c['J'] += 1; c['J route', x[2], x[3]] += 1
                for v in x[9].split(','): c['loop', v] += 1
    open(OUT + '/census.tsv', 'w', encoding='latin-1').write('set\ttext\tenc\ticase\tengine\tscan\tprefilter\tvmscan\tW\tshape\tnj\tloops\tpattern_esc\n' + ''.join('\t'.join(map(str, k)) + '\n' for k in L))
    print('corpus rows', len(R))
    for k in C:
        print(k, *('   %s %d' % (a if isinstance(a, str) else ' / '.join(a), n) for a, n in sorted(C[k].items(), key=lambda q: str(q[0]))), sep='\n')
        for f, what in ((8, 'T'), (10, 'J')): pass
        print('   distinct artifacts', len({l[1] for l in L if l[0] == k}), 'with T', len({l[1] for l in L if l[0] == k and l[8] != '0'}), 'with J', len({l[1] for l in L if l[0] == k and l[10]}))
