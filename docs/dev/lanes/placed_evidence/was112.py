"""placed: where job 112's own programs stood.   was112.py 112DIR OUT   the placed functions of OUT's pop.json, read with nm from the ten programs of each pattern in 112DIR; patterns by the number of offsets that their worst function took"""
import sys, os, json, collections
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import placed as P
def one(a): x, d = a; T = [P.offsets('%s/%d/x%d' % (d, x['n'], j)) for j in range(10)]; return {p: min(len({t[f] for t in T}) for f in fs) for p, fs in x['placed'].items()}
if __name__ == '__main__':
    c = collections.defaultdict(collections.Counter)
    with ProcessPoolExecutor(8) as X:
        for r in X.map(one, [(x, sys.argv[1]) for x in P.good(json.load(open(sys.argv[2] + '/pop.json')))], chunksize=4):
            for p, k in r.items(): c[p][k] += 1
    print("112's own programs, ten placements: patterns whose functions took 1, 2, 3, 4 offsets")
    for p in c: print('  %s: %s' % (p, ', '.join(str(c[p][i]) for i in (1, 2, 3, 4))))
