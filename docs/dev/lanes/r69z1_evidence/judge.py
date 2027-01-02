#!/usr/bin/env python3
"""r69z1 proof: DIR holds O/ V/ N/ (or the tree names) of the same artifact names.
Per artifact: every site's class read from O's text (the draw's reading: the WV define's d, the inline
loop's bound w, the test (1) or not) and from V2's and N's WL text; then (a) artifacts with no z site
== O, (b) artifacts whose loop sites are all z == V2, mixed ones judged per site by diff-hunk handles.
The abi number (124 in O, 126 in V2/N) is normalised in its two lines and counted."""
import collections, difflib, os, re, sys
d, o_, v_, n_ = sys.argv[1:5]
ABI = re.compile(r'(abi |\.abi = |ABI_H \+ 0\) != |ABI_H )12[46]\b')
def rd(p): return open(p, encoding='latin-1').read()
def norm(t): return ABI.sub(r'\1ABI', t)
WV = re.compile(r'^#define RX_MF(\d+)_WV\([^)]*\) while \(rx_mf\1_c(?: \+ (\d+))? < rx_mf\1_n', re.M)
WV2 = re.compile(r'^#define RX_MF(\d+)_WV\(', re.M)
INL = re.compile(r'for \(;;\) \{ RX_MF(\d+)_WV\([^)]*\) if \(!\(rx_mf\1_c(?: \+ (\d+))? < rx_mf\1_n\)\) break; if (\(1\) \{|)')
WLE = re.compile(r'^#define RX_MF(\d+)_WL\([^)]*\) for \(;;\) \{ RX_MF\1_WV\([^)]*\) if \(!\(rx_mf\1_c(?: \+ (\d+))? < rx_mf\1_n\)\) break;', re.M)
WLG = re.compile(r'^#define RX_MF(\d+)_WL\([^)]*\) \{ const unsigned char \*rx_mf\1_p = [^,]*, \*rx_mf\1_l = rx_mf\1_s \+ (?:\(rx_mf\1_n > (\d+) \? )?', re.M)
WT1 = re.compile(r'^#define RX_MF(\d+)_WT\([^)]*\) \(1\)$', re.M)
WTA = re.compile(r'^#define RX_MF(\d+)_WT\(', re.M)
def wv_d(t):
    r = {h: int(k or 0) for h, k in WV.findall(t)}
    for h in WV2.findall(t): r.setdefault(h, None)   # a WV not of the plain form (table walk): d unread
    return r
def o_sites(t):
    """the OLD text's loop sites: handle -> (d, w, wt); the draw's reading"""
    D = wv_d(t); r = {}
    for m in INL.finditer(t):
        h = m[1]; r[h] = (D.get(h), int(m[2] or 0), 'one' if m[3] else 'test')
    return r
def wl_sites(t):
    D = wv_d(t); ones = set(WT1.findall(t)); r = {}
    g = {h: int(k or 0) for h, k in WLG.findall(t)}
    for h, k in WLE.findall(t):
        r[h] = (D.get(h), int(k or 0), 'one' if h in ones else 'test', g.get(h, 'none'))
    return r
def cls(dd, w):
    return 'z' if dd == 0 and w == 0 else 'wd' if dd is not None and w > dd else 'other(d=%s,w=%s)' % (dd, w)
def hunk_handles(a, b):
    hs = set(); bad = 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == 'equal': continue
        lines = a[i1:i2] + b[j1:j2]
        hh = set(re.findall(r'(?:RX_MF|rx_mf)(\d+)_', ''.join(lines)))
        if not hh: bad += 1
        hs |= hh
    return hs, bad
C = collections.Counter(); art = collections.Counter(); abi = collections.Counter(); notes = []
sets = [set(f for f in os.listdir(os.path.join(d, x)) if f.endswith(('.c', '.h'))) for x in (o_, v_, n_)]
names = sorted(sets[0] & sets[1] & sets[2]); asym = (sets[0] | sets[1] | sets[2]) - set(names)
print('asymmetric (in some tree, not all):', len(asym), sorted(asym)[:10])
for f in names:
    O, V, N = (rd(os.path.join(d, x, f)) for x in (o_, v_, n_))
    abi['O'] += len(ABI.findall(O)); abi['N'] += len(ABI.findall(N))
    O, V, N = norm(O), norm(V), norm(N)
    os_ = o_sites(O); vs = wl_sites(V); ns = wl_sites(N)
    # the class of every loop site in O's text, and the kit's choice in N (WL written or not)
    for h, (dd, w, wt) in os_.items():
        k = cls(dd, w)
        C[('site', k, wt if k == 'z' else '-', 'N has WL' if h in ns else 'N inline', 'V has WL' if h in vs else 'V inline')] += 1
        if h in ns and ns[h][:3] != (dd, w, wt): notes.append('%s site %s: O reads %s, N WL reads %s' % (f, h, (dd, w, wt), ns[h]))
    for h in ns:
        if h not in os_: notes.append('%s site %s: N writes WL where O has no plain inline loop' % (f, h))
    zs = {h for h in ns}; vz = {h for h in vs if cls(*vs[h][:2]) == 'z'}
    if zs != vz: notes.append('%s: N WL sites %s != V2 z WL sites %s' % (f, sorted(zs), sorted(vz)))
    nonz = set(vs) - zs
    eqO, eqV = N == O, N == V
    if not zs:
        kind = 'no z site'; ok = eqO
        if not ok: notes.append('%s: no z site, N != O' % f)
    elif not nonz:
        kind = 'all loop sites z'; ok = eqV
        if not ok: notes.append('%s: all z, N != V2' % f)
    else:
        kind = 'mixed'
        a, b = O.splitlines(True), N.splitlines(True)
        hO, badO = hunk_handles(a, b); hV, badV = hunk_handles(V.splitlines(True), b)
        ok = hO <= zs and not badO and hV <= nonz and not badV
        notes.append('%s: mixed z=%s wd=%s; N vs O hunks touch %s, N vs V2 hunks touch %s -> %s' % (f, sorted(zs), sorted(nonz), sorted(hO), sorted(hV), 'OK' if ok else 'FAIL'))
    art[(kind, 'OK' if ok else 'FAIL', 'N==O' if eqO else 'N!=O', 'N==V2' if eqV else 'N!=V2', 'O==V2' if O == V else 'O!=V2')] += 1
print('artifacts', len(names), ' abi lines normalised: O', abi['O'], 'N', abi['N'])
for k, v in sorted(art.items()): print('ART', v, *k)
for k, v in sorted(C.items()): print('SITE', v, *k)
for n in notes: print('NOTE', n)
