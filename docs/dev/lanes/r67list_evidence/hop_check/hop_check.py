import sys, re
sys.dont_write_bytecode = True
sys.path.insert(0, '/home/pcrec/projects/pcrec/docs/dev/lanes/losswhy_evidence')
import lw
f0 = lw.fixed
NH = ['--harness=vm-free-search', '--memfn=no-window-skip']
def fixed(d, i):
    a = list(f0(d, i)); a[4] = {'ta': [], 'sp': ['--harness=vm-free-search'], 'nh': NH}; return tuple(a)
lw.fixed = fixed
def one(s, a):
    m = a + '_mf1_'; U = a.upper()
    x = re.search(r'for \(;;\) \{ %s_MF1_WV\([^)]*\) if \(!\(%sc \+ 1 < %sn\)\) break; if \(' % (U, m, m), s); assert x, 'shape'
    s = s[:x.start()] + 'for (; %sc + 1 < %sn; %sc++) { if (__builtin_expect(!%sst[%ss[%sc]], 1)) continue; if (' % ((m,) * 6) + s[x.end():]
    t = '%sf = 1; break; } %sc++; }' % (m, m); assert s.count(t) == 1, s.count(t)
    return s.replace(t, '%sf = 1; break; } }' % m)
lw.changes.ARMS['c15'] = {'ol': ('nh', one)}
sys.argv = ['lw.py', sys.argv[1], 'c15']
lw.main()
