"""walkerc: the patterns of this lane's runs, by kind, beside the corpus.   kinds.py PCREC : counts per kind, before any run
A row is (kind, flags, pattern, judge): flags as sweep.py's (u utf8, i caseless, p ucp), d (--engine=dfa) and s (--tune=-2); judge is the
pattern libpcre2 is asked for the same answer, None: itself, '-': there is none."""
import collections, os, re, subprocess, sys
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..')
sys.path[:0] = [H + '/../onewriter2_evidence', H + '/../caprepb_evidence', W + '/tests/captures', W + '/tests/mixed', H + '/../walkerfix_evidence']
PAIRS = [(r'[a-z]+', r'.*e.*'), (r'\w{3,8}', r'.*\d.*'), (r'[a-z0-9-]{3,16}', r'[a-z].*'), (r'(?:[a-z]+:)*[a-z]+', r'.*id.*'), (r'\d+(?:\.\d+)?', r'.{2,5}'),
         (r'[^,\n]*,[^,\n]*', r'.*x.*'), (r'[0-9a-f]{4}', r'.*[a-f].*'), (r'\S+@\S+', r'.{5,20}'), (r'(?:ab|cd)+', r'(?:....)*'), (r'[A-Z][a-z]*', r'.{2,}'),
         (r'(?:\w+ )*\w+', r'.*of.*'), (r'.+', r'[^\t]*')]
def rows():
    for a, b in PAIRS:
        yield 'A&B', '', r'^(?:%s&%s)$' % (a, b), r'^(?=(?:%s)$)(?:%s)$' % (b, a)
        yield 'A&~B', '', r'^(?:%s&~%s)$' % (a, b), r'^(?!(?:%s)$)(?:%s)$' % (b, a)
        yield r'\G with &', '', r'\G(?:%s&%s)\n' % (a, b), r'\G(?=(?:%s)\n)(?:%s)\n' % (b, a)
        yield r'\G with &~', '', r'\G(?:%s&~%s)\n' % (a, b), r'\G(?!(?:%s)\n)(?:%s)\n' % (b, a)
    for p in (r'^(\d{4})-(\d\d)-(\d\d)$', r'^([a-f0-9]{2}):([a-f0-9]{2})', r'^(GET|PUT) /', r'\G(\w)(\d)', r'^(.{3})(.{3})$', r'^"([^"])"', r'(?m)^(#)(\w)', r'^(ab|cd)(\d)[a-z]+$', r'^([+-])\d+', r'^(\d\d):(\d\d)(?= )'):
        yield 'groups at fixed places', '', p, None
    for p in (r'^(\w+)=(\w+)$', r'^(\d+)\.(\d+)', r'^([^,]*),([^,]*),', r'^\s*(\w+)\s*\(', r'^(a+)b(c+)', r'^(?:(\w+) )+(\d+)$', r'\G(\w+)[,;]', r'^(a|bc)(\d+)', r'^([a-z]+)(?:-([a-z]+))?$', r'(?m)^(\w+):\s*(.*)$'):
        yield 'moving groups', 'd', p, None
        yield 'moving groups, default engine', '', p, None
    for p in (r'^[^:]+: \d+', r'^(?:GET|POST|PUT) /\S*', r'^\s*#', r'^[a-z]+(?:-[a-z]+)*$', r'^(?:\d+,)*\d+$', r'\G[a-z]+,?', r'\G\s*\d+', r'(?m)^(?:ERROR|WARN) ', r'^.*;$', r'^-?\d+(?:\.\d+)?(?:e-?\d+)?$'):
        yield 'no groups', '', p, None
    for p in (r'\G(?!b)', r'(?<=b)\G', r'\G', r'\Ga*', r'(?:\G|^)a*', r'\G(a)*', r'\G(?:a|bc)*$', r'\G\B'): yield 'starts beyond the end (K290)', '', p, None
    for p in (r'^\w+\b', r'^\b\w+ \w+\b', r'^(?:\w+\b\W*)+$', r'^\d+\b(?!\.)', r'\G\b\w+', r'^\w+\B', r'^if\b', r'^(?:\bfoo\b|bar)', r'(?m)^\w+\b.', r'\G\w+\b\s*'):
        yield r'\b', '', p, None
    for p in (r'^\d{1,3}(?:\.\d{1,3}){3}$', r'^[a-f0-9]{8}-[a-f0-9]{4}', r'^(?:ab){2,5}', r'^.{3,10}$', r'^(?:\w{2}:){5}\w{2}$', r'\G\d{2,4}', r'^a{2,}b{0,3}c', r'^(?:[a-z]\d){6}$', r'^\s{4}\S', r'^[^,]{1,20},'):
        yield 'counted repeats', '', p, None
    for p in (r'^é+', r'^[α-ω]+$', r'^.{2,4}$', r'^(?:ä|ö|ü)\w*', r'\G[^,]+,', r'^[^\x00-\x7f]+', r'(?m)^—\s', r'^\S+ — \S+$', r'^.é', r'^[а-я]{2,6}\b'):
        yield 'utf8', 'u', p, None
    for p in (r'(*UCP)^\w+$', r'(*UCP)^\d+', r'(*UCP)^\p{Lu}\w*', r'(*UCP)\G\s*\w+', r'(*UCP)^\p{L}{2,5}$', r'(*UCP)^[\w.]+@', r'(*UCP)^\D+\d', r'(*UCP)(?m)^\w+:', r'(*UCP)^\w{1,8}$', r'(*UCP)^\S+\s'):
        yield '(*UCP)', 'u', p, None
    import hard
    for p, _ in hard.WALK: yield "the design's walker patterns (hard.py)", '', p, None
    for p, _ in hard.GROUPS + [(hard.PLANTS['g'][0], '')]: yield 'the group step (hard.py)', 'd', p, None
    import family      # review r453 F1, F2
    for r in family.rows(): yield r
    import mixed_set
    for r in MIXED(mixed_set): yield r
def MIXED(m):
    out = subprocess.run([sys.executable, '-I', W + '/tests/mixed/mixed_set.py', '--list'], capture_output=True, text=True, check=True).stdout
    for l in out.splitlines():
        name, fl, p, kinds = l.split('\t'); p = re.sub(r'\\(x[0-9a-f]{2}|.)', lambda g: chr(int(g[1][1:], 16)) if g[1][0] == 'x' and len(g[1]) == 3 else {'n': '\n', 't': '\t'}.get(g[1], g[1]), p)
        f = ('u' if 'utf8' in fl else '') + ('i' if '-i' in fl.split() else '') + ('p' if '--ucp' in fl else '')
        yield 'tests/mixed', f, p, '-' if '&' in p else None
def population():
    """{(flags, pattern bytes): (kind, judge bytes or None)}: this lane's rows first, then the corpus."""
    import sweep
    out = {}
    for kind, f, p, j in rows(): out.setdefault((f, p.encode()), (kind, None if j is None else j.encode()))
    for k in sweep.population(): out.setdefault(k, ('corpus', '-'.encode() if b'&' in k[1] else None))
    return out
def feats(k):
    """`all` leaves the module of `&` and `~` out (there they are plain characters): a pattern with an `&` outside a class is asked with it"""
    import mixed_set
    try: return mixed_set.features(k[1].decode('latin-1')) if b'&' in k[1] else 'all'
    except SystemExit: return 'all,bool-ops'     # read as an operator, in a form it does not convert
    except Exception: return 'all'      # a corpus pattern with an `&` in a text that reader does not take, as \Q(&
def args(k):
    return (['--engine=dfa'] if 'd' in k[0] else []) + (['--tune=-2'] if 's' in k[0] else []) + (['-e', 'utf8'] if 'u' in k[0] else []) + (['-i'] if 'i' in k[0] else []) + (['--ucp'] if 'p' in k[0] else []) + ['--pattern', k[1]]
def emit(exe, k, pre='rx', extra=()):
    r = subprocess.run([exe, '-p', pre, '--features', feats(k), *extra, '-o', '-', *args(k)], capture_output=True, timeout=300)
    return r.stdout.decode('latin-1') if r.returncode == 0 else None
WALKER = re.compile(r'_targets_\d+\[|size_t at = start, last = \(size_t\)-1;')     # the walker's text, before this change and after
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    P = population(); n = collections.defaultdict(collections.Counter)
    with ThreadPoolExecutor(8) as X: T = list(X.map(lambda k: emit(sys.argv[1], k), P))
    for (k, (kind, j)), t in zip(P.items(), T):
        c = n[kind]; c['patterns'] += 1; c['& an operator'] += feats(k) != 'all' and t is not None and t != emit(sys.argv[1], (k[0], k[1].replace(b'&', rb'\&'))); c['refused'] += t is None
        if t is None: continue
        c['with the walker'] += bool(WALKER.search(t)); c['with a group step'] += '__groups(const' in t; c['stamped attempt'] += bool(re.search(r'DFA_SCAN "attempt"', t))
        c['walker on a vm artifact'] += bool(WALKER.search(t)) and 'RX_ENGINE "vm"' in t
    H2 = ('patterns', 'refused', '& an operator', 'with the walker', 'walker on a vm artifact', 'stamped attempt', 'with a group step')
    print('%-42s %s' % ('kind', '  '.join(H2)))
    for kind, c in n.items(): print('%-42s %s' % (kind, '  '.join('%*d' % (len(h), c[h]) for h in H2)))
