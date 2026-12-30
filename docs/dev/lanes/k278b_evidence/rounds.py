#!/usr/bin/env python3
"""k278b: does asking for the waiting row at every arrival (r421 F1) send more refused patterns into a second round?
OLD and NEW are -DPCREC_CAND_TRACE builds (lane/k278 and this lane). For every pattern of k278_evidence/movers.py's
population, both encodings, that NEW refuses: the retry rows both builds took, compared; prints each difference and counts.
  OLD=.. NEW=.. BASE=$NEW TRIAL=$NEW TESTS=tests BENCH=.../pcrec-bench/bench J=8 python3 -B rounds.py"""
import collections as C, os, sys
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(H, '../k278_evidence'), os.path.join(H, '../capdesign_evidence')]
import movers as M


def one(x):
    k, utf8 = x
    r = M.run(os.environ['NEW'], k, utf8)
    if r[0] != 'refused':
        return k, utf8, r[0], 0, 0
    rows = [[l for l in t.split('\n') if l.startswith('CANDTRACE\tfallback')]
            for t in (r[1], M.run(os.environ['OLD'], k, utf8)[1])]
    return k, utf8, 'refused', len(rows[0]), len(rows[1])


if __name__ == '__main__':
    import recount as RC
    keys = sorted({(k[0], k[1], '', k[3]) for k in RC.population() if len(k[0]) <= 100000}, key=repr)
    c = C.Counter()
    with Pool(int(os.environ.get('J', '4'))) as p:
        for k, utf8, how, new, old in p.imap_unordered(one, [(k, u) for k in keys for u in (False, True)], chunksize=8):
            c[how, 'same rows' if new == old else 'other rows'] += 1
            if new != old:
                print('utf8' if utf8 else 'byte', k[0], 'rows new', new, 'old', old, flush=True)
    for t, n in sorted(c.items()):
        print('#', n, *t)
