"""question 5, on more patterns: the clamp of a search that can only start at 0, written as the test it is.   toolong.py count | toolong.py N.. CORE"""
import sys, json
from edits import *
CL = re.compile(r'    if \(subject_length > (\d+)ULL && search_from < subject_length - \1ULL\)\n        search_from = subject_length - \1ULL;\n(?=    size_t start;\n    const size_t start_max = 0 )')
if sys.argv[1] == 'count':
    X = [x for x in json.load(open(P + '/pop.json')) if 'bad' not in x]; v = [x for x in X if CL.search(src(x['n'], 'Zb'))]; print('of %d patterns %d have the clamp in a search that starts at 0 only: dfa %d, vm %d' % (len(X), len(v), sum(x['engine'] == 'dfa' for x in v), sum(x['engine'] == 'vm' for x in v))); sys.exit()
T = collections.defaultdict(list)
for n in map(int, sys.argv[1:-1]):
    A, W = four(n); A['ca'] = cc(CL.sub(lambda m: '    if (subject_length > %sULL) return 0;\n' % m[1], src(n, 'Zb')), 'Zb'); W['ca'] = 'unit C, too long: return'; kinds = [z for z in ('M', 'L', 'E', 'PM', 'PF') if os.path.exists('%s/%d/%s' % (P, n, z))]
    d, off = program('toolong%d' % n, A); D = run(d, off, n, kinds, sys.argv[-1])
    for z in kinds: m = {a: [st.median(q[i] for q in D[z, a]) for i in (0, 1)] for a in A}; print('%5d %-3s main %6.2f %6.2f  unit C %6.2f %6.2f  changed %6.2f   instructions %5.1f %5.1f %5.1f' % (n, z, m['ta'][0], m['tb'][0], m['ba'][0], m['bb'][0], m['ca'][0], m['ta'][1], m['ba'][1], m['ca'][1]), flush=True)
