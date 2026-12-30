"""onewriter3 (G2): what three suites read today, on today's text, against what the design's section 9 has them read, on unit C's text; artifact by artifact.   read_instead.py TRIAL_PCREC"""
import collections, os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); T = sys.argv[1]; sys.argv[1:] = [T]; sys.path[:0] = [H + '/../onewriter2_evidence', W + '/tests/anchored']
import ident, match_here as M
S = dict(ident.ENV, OW_FORM='S')
two = lambda k, o: (ident.emit(T, k, o, ident.ENV), ident.emit(T, k, o, S))
def fold(t):            # run_dfa_uniform_fold.sh, `dfa`
    return b'_byte_class[256]' in t or bool(re.search(rb'(?m)^(static .*)?int rx_prefilter\(const ', t))
WALK = b'size_t at = start, last = (size_t)-1;'
START = {'today': (rb'\(start == search_from\)', rb'const size_t start_max = search_from'), 'new': (rb'if \(at == search_from\)', rb'const size_t start_max = search_from')}
def part(t):            # the start's part of a split: the body of its search
    m = re.search(rb'(?ms)^static int \w+__f_search\([^;{]*\)\n\{\n.*?^}', t); return m[0] if m else b''
NEWF = {'seeded': rb'subject\[at - 1\]', 'last-newline': rb"if \(at \+ 1 == end && subject\[at\] == '\\n'\) \{ at\+\+; last = at - \d+; goto done; \}"}
with ThreadPoolExecutor(4) as X:
    L = list(dict.fromkeys(ident.sweep.population()))
    for o in ((), ('--engine=dfa',)):
        R = [r for r in X.map(lambda k: two(k, o), L) if r[0] and r[1]]
        print('uniform_fold, corpus %s: artifacts %d, a DFA by today\'s reader %d; new text: by today\'s reader %d, by `_byte_class[256]` or `%s` %d; the two disagree on %d' % (' '.join(o) or 'default', len(R), sum(fold(a) for a, _ in R), sum(fold(b) for _, b in R), WALK.decode(), sum(fold(b) or WALK in b for _, b in R), sum(fold(a) != (fold(b) or WALK in b) for a, b in R)))
    P = [m.replace('\\\\', '\\') for m in re.findall(r'^    "(?:full|partial|dead|control):(.*)"$', open(W + '/tests/assertions/run_gstart_diff.sh').read(), re.M)]
    R = [two(('', p.encode()), ()) for p in P]; n = lambda j, w: [sum(bool(re.search(z, r[j])) for r in R) for z in START[w]]
    print('gstart_diff: patterns %d; three-way and start_max, today %s; new text by today\'s reader %s, by `if (at == search_from)` %s; neither, new:' % (len(R), n(0, 'today'), n(1, 'today'), n(1, 'new')), [p for p, r in zip(P, R) if any(re.search(z, r[0]) for z in START['today']) and not any(re.search(z, r[1]) for z in START['new'])])
    Q = [(e, p) for p in M.split_pool() for e in ('', 'u')]; R = [r for r in X.map(lambda k: two(k, ()), Q) if r[0] and b'_COMPOUND "split"' in r[0]]
    c = collections.Counter()
    for a, b in R:
        o = M.split_forms(a, b'M0_NCAPS 0'); f = part(a)
        for k in ('seeded', 'next-byte'): c['today: ' + k] += k in o
        c['today: seeded, and the start reads the table'] += b'__f_seed_state[rx__f_byte_class[' in f; c['today: next-byte, the table is the start part\'s own'] += b'__f_is_accepting_by_class' in a
        c['new, old reader: next-byte with the cut left out'] += b'is_accepting_by_class' in b
        for k, z in NEWF.items(): c['new: ' + k] += bool(re.search(z, part(b)))
    print('match_here, splits %d;' % len(R), '; '.join('%s %d' % x for x in c.items()))
