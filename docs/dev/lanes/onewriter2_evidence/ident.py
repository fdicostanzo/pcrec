"""onewriter2, unit B: the group step written from the records against today's text, byte for byte.   ident.py TRIAL_PCREC
Whole artifacts are compared (TRIAL with OW_FORM unset: the walker is today's, the group step the shared writer's)."""
import collections, os, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); sys.path[:0] = [H + '/../caprepb_evidence', W + '/tests/captures']
import sweep, finish_pops as P, finish_big
T = sys.argv[1]; ENV = {k: v for k, v in os.environ.items() if not k.startswith('OW_')}
def emit(exe, k, extra, env=ENV):
    a = [exe, '-p', 'rx', '--features', 'all', *extra, '-o', '-'] + (['-e', 'utf8'] if 'u' in k[0] else []) + (['-i'] if 'i' in k[0] else []) + (['--ucp'] if 'p' in k[0] else []) + ['--pattern', k[1]]
    r = subprocess.run(a, capture_output=True, timeout=300, env=env); return r.stdout if r.returncode == 0 else None
REVIEW = [r'(?:(a+)$|(a+)\b|(a+))', r'(?:(a)$|(a))(\n|b)', r'(?s)^x(?:(.))*$', r'(x+)(?:abc(y+)?|(a)|(ab))', r'(x+)y*(?:a(?:b(?:c(?:d(z+)?)?)?)?)?', r'(\w*)(\W?)\b', r'(a+)(\s*$)?', r'(?:(a+)\b|(a+))', r'^(a+)b(c+)']
def pops():
    yield 'review', [('', p.encode()) for p in REVIEW]
    yield 'NAMED', [('u' if len(x) > 4 else '', x[0].encode()) for x in P.NAMED]
    yield 'big', [('', (b'(?m)' if 'm' in r[1] else b'') + r[2]) for r in finish_big.rows()]
    for g, n in (('page', 400), ('anchored', 400), ('anchored utf8', 200), ('newline_ends', 400), ('family', 0), ("big28", 0), ("fields", 0), ("empties", 0)):
        f = getattr(P, g.split()[0], None); f = (lambda a, b, ns=1, h=f: h(a, b, True, ns)) if ' ' in g else f
        if not f: print('no population', g); continue
        try: X = list(f(1, n, ns=1)) if n else list(f(1, 200))
        except TypeError: X = list(f(1, n or 200))
        yield g, [(('u' if x[3] else ''), (('(?%s)' % x[1]).encode() if x[1] else b'') + x[2]) for x in X]
    yield 'corpus', sweep.population()
def one(a):
    k, extra = a; b = emit(W + '/build/pcrec', k, extra); t = emit(T, k, extra); g = b is not None and b'__groups(const' in b
    s = emit(T, k, extra, dict(ENV, OW_FORM='S')) if g else None; F = lambda x: re.findall(rb"\nstatic [^\n]*void \w*__groups\([^;{]*\{\n.*?\n}\n", x, re.S)
    return k, b is None, g, b == t, not g or s is None or F(s) == F(b)
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as X:
        for name, ks in pops():
            for extra in (('--engine=dfa',), ('--engine=dfa', '--tune=-2')) + (((),) if name == 'corpus' else ()):
                r = list(X.map(one, [(k, extra) for k in ks])); bad = [x[0] for x in r if not x[3]]; bs = [x[0] for x in r if not x[4]]
                print('%-9s %-24s patterns %5d refused %5d with a group step %4d; text moved: %d; the group step moved when kit matchers are shared (OW_FORM=S): %d' % (name, ' '.join(extra) or 'default', len(r), sum(x[1] for x in r), sum(x[2] for x in r), len(bad), len(bs)), bad[:3], bs[:3], flush=True)
