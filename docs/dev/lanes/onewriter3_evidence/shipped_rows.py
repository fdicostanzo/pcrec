"""onewriter3 (G10): how often each row of the design's section 3 stands in the text that is SHIPPED, by customer (the marks of words.diff, OW_MARK), and that the marks change nothing else.
shipped_rows.py TRIAL_PCREC WORDS_PCREC      walker: the 492 patterns, default options, unit C's text. group step: ident.py's corpus, NAMED, review and big, --engine=dfa"""
import collections, os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); T, N = sys.argv[1:3]; sys.argv[1:] = [T]; sys.path[:0] = [H + '/../onewriter2_evidence']
import ident
S = dict({k: v for k, v in ident.ENV.items() if k != 'WORDS'}, OW_FORM='S'); M = dict(S, OW_MARK='1'); MARK = re.compile(rb'/\*@(\w+) (\w+ [\w-]+)\*/')
def ask(a):
    k, extra = a; t = ident.emit(N, k, extra, M); return None if t is None else (MARK.sub(b'', t) == ident.emit(T, k, extra, S), collections.Counter((x.decode(), y.decode()) for x, y in MARK.findall(t)))
with ThreadPoolExecutor(4) as X:
    L = list(dict.fromkeys(ident.sweep.population())); W = [k for k, t in zip(L, X.map(lambda k: ident.emit(ident.W + '/build/pcrec', k, (), ident.ENV) or b'', L)) if b'const rx_targets_0[' in t]
    G = sorted({k for name, ks in ident.pops() if name in ('corpus', 'NAMED', 'review', 'big') for k in ks})
    for who, ks, extra in (('walker', W, ()), ('group', G, ('--engine=dfa',))):
        R = [r for r in X.map(ask, [(k, extra) for k in ks]) if r]; c = sum((r[1] for r in R if r[0]), collections.Counter()); n = sum(any(w == who for w, _ in r[1]) for r in R)
        print('%s: patterns %d, artifacts %d, with this customer %d, text without the marks not the trial\'s: %d;' % (who, len(ks), len(R), n, sum(not r[0] for r in R)), [k for k, r in zip(ks, X.map(ask, [(k, extra) for k in ks])) if r and not r[0]] if any(not r[0] for r in R) else '', '; '.join('%s %d' % (q, v) for (w, q), v in sorted(c.items()) if w == who))
