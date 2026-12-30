"""Do the slow fixed-place programs get well when ONLY the search's byte loop changes (loopwhy's arm Q)? ta = today, sp = groups on, sq = sp with loop Q."""
import sys, re, subprocess, json
from concurrent.futures import ThreadPoolExecutor
M = '/home/pcrec/projects/pcrec'; sys.path[:0] = [M + '/docs/dev/lanes/capnight_evidence', M + '/worktrees/loopwhy/docs/dev/lanes/loopwhy_evidence']
import night, arms
W = sys.argv[1]; ids = sys.argv[2:]; R = {r['id']: r for r in night.the_set()}
sites = {}
def q(s, a):
    m = re.search(r'^#define (\w+_WV)\((.*?)\) (.*?) *\n', s, re.M)
    if m: s = s.replace(m[0], ''); s = re.sub(r'\b%s\([^()]*\) *' % m[1], lambda _: m[3].rstrip() + ' ', s)
    s = s.replace('sq_mf', 'rx_mf'); t, n = arms.make(s, 'Q'); sites[s and a, hash(s)] = n
    assert n >= 1, 'no site'
    return t.replace('rx_mf', 'sq_mf')
def tb(s, a):
    '''arm Q with the byte test read from a 256-byte table'''
    t = q(s.replace('st_', 'sq_'), 'sq').replace('sq_', 'st_')
    m = re.search(r'__builtin_expect\(!\((.*?)\), 1\)\) continue;', t); e = m[1]; p = re.search(r'(st_mf\d+_p\[[-+\d]*\])', e)[1]
    f = re.sub(r'st_mf\d+_p\[[-+\d]*\]', 'b', e); C = eval('[int(bool(%s)) for b in range(256)]' % f.replace('&&', ' and ').replace('||', ' or ').replace('!(', ' not ('))
    assert 0 < sum(C) < 256
    t = t.replace(m[0], '__builtin_expect(!st_tt[%s], 1)) continue;' % p, 1)
    j = [x.end() for x in re.finditer(r'^#include .*\n', t, re.M)][-1]
    return t[:j] + 'static const unsigned char st_tt[256] = {%s};\n' % ','.join(map(str, C)) + t[j:]
def hop(s, a):
    '''c15: the hop by a table becomes one step'''
    t, n = re.subn(r'(\w+_c) \+= \w+_sh\[\w+\];', r'\1++;', s); assert n == 2, n; return t
def one(i):
    r = R[i]; T = night.texts(r); K = {k: night.MATCH[k] for k in T}; v = ['--harness=vm-free-search']
    try: night.program(f'{W}/{i}', M, night.dec(r['pattern_esc']), r['flags'], {'ta': [], 'sp': v, 'sq': v, 'st': v}, T, K, False, {'sq': hop, 'st': hop} if i == 'c15' else {'sq': q, 'st': tb})
    except Exception as e: return i, 'NOT BUILT: %s' % str(e)[:300]
    return i, None
with ThreadPoolExecutor(6) as P: B = list(P.map(one, ids))
for i, e in B:
    if e: print(i, R[i]['pattern_esc'][:40], e); continue
    a = json.load(open(f'{W}/{i}/args.json')); C = {}
    for j in range(5):
        o = subprocess.run(['timeout', '60', 'setarch', '-R', 'taskset', '-c', '6', f'{W}/{i}/x{j}', 'time', a['flags'], a['pat'], str(j), '5', '300000', *a['args']], capture_output=True, text=True)
        assert o.returncode == 0, o.stdout[-200:] + o.stderr[-200:]
        for l in o.stdout.splitlines():
            f = l.split()
            if len(f) == 5: C.setdefault((f[0], f[1]), {}).setdefault(f[2], []).append(float(f[4]))
    med = lambda x: sorted(x)[len(x) // 2]
    for (k, n), d in C.items(): print('%s %-34s %s matches %5s  cycles today %8.1f  groups on %8.1f  with the single loop %8.1f  and a table %8.1f' % (i, R[i]['pattern_esc'][:34], k, n, *(med(d[x]) for x in ('ta', 'sp', 'sq', 'st'))))
