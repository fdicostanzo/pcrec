"""r67 prototype (THROWAWAY): gcc-16 -O2 arm64 hot-loop size, static: D (today), Q (pointer test), Qi (index test)."""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import census, hot
DIR = sys.argv[1]; EVERY = int(sys.argv[2])
rows = [x for x in json.load(open(DIR + '/stage1.json')) if x.get('sites')][::EVERY]
def one(x):
    d = DIR + '/' + x['id']; src = open(d + '/a.c', encoding='latin-1').read(); r = {'id': x['id'], 'kind': x['sites'][0]['kind']}
    for f in ('Q', 'Qi', 'Qs'):
        t, s, k = census.r67(src, f); open(d + '/h_%s.c' % f, 'w', encoding='latin-1').write(t)
    for f in ('a', 'h_Q', 'h_Qi', 'h_Qs'):
        subprocess.run(['gcc-16', '-O2', '-w', '-c', '-o', d + '/%s.ho' % f, d + '/%s.c' % f], check=True, cwd=d)
        r[f] = hot.hot(d + '/%s.ho' % f)
    return r
with ThreadPoolExecutor(8) as P: R = list(P.map(one, rows))
json.dump(R, open(DIR + '/hot_%d.json' % EVERY, 'w'))
from collections import Counter
print('Q hot (insns, branches):', Counter((r['h_Q'][0], r['h_Q'][1]) for r in R if r['h_Q']))
print('Qi hot:', Counter((r['h_Qi'][0], r['h_Qi'][1]) for r in R if r['h_Qi']))
print('Qi - Q insns:', Counter(r['h_Qi'][0] - r['h_Q'][0] for r in R if r['h_Q'] and r['h_Qi']))
print('by kind Qi-Q:', Counter((r['kind'], r['h_Qi'][0] - r['h_Q'][0]) for r in R if r['h_Q'] and r['h_Qi']))
print('Qs - Q insns:', Counter(r['h_Qs'][0] - r['h_Q'][0] for r in R if r['h_Q'] and r['h_Qs']))
print('Qs hot:', Counter((r['h_Qs'][0], r['h_Qs'][1]) for r in R if r['h_Qs']))
print('Qs != Q ids:', [(r['id'], r['h_Q'], r['h_Qs']) for r in R if r['h_Q'] and r['h_Qs'] and r['h_Q'][0] != r['h_Qs'][0]])
