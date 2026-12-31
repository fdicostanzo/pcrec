"""Do the slow fixed-place programs get well when ONLY the search's byte loop changes (loopwhy's arm Q)? ta = today, sp = groups on, sq = sp with loop Q."""
import sys, re, subprocess, json
from concurrent.futures import ThreadPoolExecutor
M = '/home/pcrec/projects/pcrec'; sys.path[:0] = [M + '/docs/dev/lanes/capnight_evidence', M + '/worktrees/loopwhy/docs/dev/lanes/loopwhy_evidence']
import night, arms
_t = night.tool
def tool(*a, **k): return _t(*(('clang',) + a[1:] if a[0] == 'gcc' and '-c' in a and not str(a[-1]).endswith('drv.o') else a), **k)
night.tool = tool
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
def two(s, a, pre='', hint=False):
    '''today's shape: a loop that only skips, over a table, to the last start a match can have; then the window's test'''
    s = s.replace(a + '_mf', 'rx_mf'); m = re.search(r'^#define (\w+_WV)\((.*?)\) (.*?) *\n', s, re.M)
    if m: s = s.replace(m[0], ''); s = re.sub(r'\b%s\([^()]*\) *' % m[1], lambda _: m[3].rstrip() + ' ', s)
    m = arms.SITE.search(s); h = m['h']; c = h + 'c'
    x = re.match(r'if \(!\(%s(?: \+ (\d+))? < %sn\)\) break; (.*)' % (c, h), m['rest']); w = int(x[1] or 0)
    B = re.search(r'%ss\[%s( \+ \d+)?\]' % (h, c), m['e'])[0]; e = m['e'].replace(B, 'b')
    C = eval('[int(bool(%s)) for b in range(256)]' % e.replace('&&', ' and ').replace('||', ' or ').replace('!(', ' not ('))
    t = 'size_t %sl = %s; for (;;) { while (%s < %sl && !%stt[%s]) %s++; if (%s >= %sl) break; %s %s++; } ' % (h, '%sn' % h if not w else '(%sn > %d ? %sn - %d : 0)' % (h, w, h, w), c, h, h, B, c, c, h, x[2], c)
    s = s[:m.start()] + t + s[m.end():]
    j = [y.end() for y in re.finditer(r'^#include .*\n', s, re.M)][-1]
    return (s[:j] + 'static const unsigned char %stt[256] = {%s};\n' % (h, ','.join(map(str, C))) + s[j:]).replace('rx_mf', a + '_mf')
def one(i):
    r = R[i]; T = night.texts(r); K = {k: night.MATCH[k] for k in T}; v = ['--harness=vm-free-search']
    try: night.program(f'{W}/{i}', M, night.dec(r['pattern_esc']), r['flags'], {'ta': [], 'sp': v, 'sq': v, 'st': v}, T, K, False, {'sq': hop, 'st': hop} if i == 'c15' else {'sq': two, 'st': tb})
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
    for (k, n), d in C.items(): print('%s %-34s %s matches %5s  cycles today %8.1f  groups on %8.1f  two loops, table %8.1f  single loop, table %8.1f' % (i, R[i]['pattern_esc'][:34], k, n, *(med(d[x]) for x in ('ta', 'sp', 'sq', 'st'))))
