"""onewriter3 (G1, G6, G7): the group step written from the words of the design's section 2 (words.diff on trial.diff) against today's text, whole artifacts, over ident.py's populations.
words.py TRIAL_PCREC WORDS_PCREC PART      PART 0: the words; 1: revision 2's row `end` and a reversed order of the ways, corpus and review only, which have to move; 2: unit C's text, trial against words, the 492 walkers"""
import collections, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); T, N, PART = sys.argv[1:4]; sys.argv[1:] = [T]; sys.path[:0] = [H + '/../onewriter2_evidence']
import ident, pop
ENV = {k: v for k, v in ident.ENV.items() if k != 'WORDS'}
def one(a):
    k, extra, env = a; b = ident.emit(ident.W + '/build/pcrec', k, extra, ENV); return k, b is not None and b'__groups(const' in b, b == ident.emit(N, k, extra, env)
def sweep(name, ks, extra, env, what):
    r = list(X.map(one, [(k, extra, env) for k in ks])); bad = [x[0] for x in r if not x[2]]
    print('%-22s %-13s %-24s patterns %5d, with a group step %4d; text moved: %d' % (what, name, ' '.join(extra) or 'default', len(r), sum(x[1] for x in r), len(bad)), bad[:2], flush=True)
with ThreadPoolExecutor(2) as X:
    if PART == '2':
        L = [k for k in dict.fromkeys(ident.sweep.population()) if b'const rx_targets_0[' in (ident.emit(ident.W + '/build/pcrec', k, (), ENV) or b'')]; S = dict(ENV, OW_FORM='S')
        for what, env in (('from the last case backwards', S), ('every pair of cases', dict(S, WORDS='every'))):
            bad = [k for k, same in zip(L, X.map(lambda k: ident.emit(T, k, (), S) == ident.emit(N, k, (), env), L)) if not same]; print('unit C\'s text, trial against words, %s: walkers %d, text moved: %d' % (what, len(L), len(bad)), bad)
    else:
        for name, ks in ident.pops():
            if PART == '1' and name not in ('review', 'corpus'): continue
            for extra in (('--engine=dfa',), ('--engine=dfa', '--tune=-2')) + (((),) if name == 'corpus' else ()):
                if PART == '0': sweep(name, ks, extra, ENV, 'the words')
                elif extra == ('--engine=dfa',):
                    for w, t in (('old', 'revision 2\'s row'), ('nonl', 'has_nl not asked'), ('rev', 'the ways reversed')): sweep(name, ks, extra, dict(ENV, WORDS=w), t)
