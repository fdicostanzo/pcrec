#!/usr/bin/env python3
"""wdcensus.py PCREC POP OUTDIR: emit every row of POP (u2time_pop.tsv columns) with PCREC's default, and
print one line per WL site: id, macro, d (the walk's bound, from the #else arm's WV use), w (the window's
bound, from the #else arm's bound), class, bit (the gcc arm's stop test holds a mask shift).
d and w are read from the #else arm (today's text), never from the gcc arm under test. DIRECTIONAL (Mac)."""
import sys, os, re, subprocess, concurrent.futures as cf
pcrec, pop, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
rows = [l.rstrip('\n').split('\t') for l in open(pop, encoding='latin-1')][1:]
def pat(esc):  # u2time_lib.unesc: pattern_esc -> bytes (python escapes, latin-1)
    return esc.encode('latin-1').decode('unicode_escape').encode('latin-1')
def emit(r):
    rid, args, p = r[0], r[2], pat(r[8])
    f = os.path.join(out, rid + '.c')
    a = [os.fsencode(x) for x in [pcrec, '-p', 'rx', '--features', 'all', '--emit-main'] + ([] if args == '-' else args.split()) + ['-o', f, '--pattern']] + [p]
    rc = subprocess.run(a, capture_output=True).returncode
    return rid, rc, f
WV = re.compile(r'#define (RX_MF\d+)_WV\([^)]*\) while \(rx_mf\d+_c(?: \+ (\d+))? < rx_mf\d+_n')
EL = re.compile(r'#define (RX_MF\d+)_WL\([^)]*\) for \(;;\) \{ \1_WV\([^)]*\) if \(!\(rx_mf\d+_c(?: \+ (\d+))? < rx_mf\d+_n\)\) break;')
GA = re.compile(r'#define (RX_MF\d+)_WL\([^)]*\) \{ const unsigned char')
with cf.ThreadPoolExecutor(8) as ex:
    res = list(ex.map(emit, rows))
for rid, rc, f in res:
    if rc:
        print(rid, 'EMITFAIL', rc); continue
    t = open(f, encoding='latin-1').read()
    d = {m.group(1): int(m.group(2) or 0) for m in WV.finditer(t)}
    w = {m.group(1): int(m.group(2) or 0) for m in EL.finditer(t)}
    ga = {}
    for line in t.split('\n'):
        m = GA.match(line)
        if m: ga[m.group(1)] = ('ull >> ' in line)
    if not ga:
        print(rid, 'noWL'); continue
    for mac in sorted(ga):
        dd, ww = d.get(mac), w.get(mac)
        cls = ('?' if dd is None or ww is None else
               'w=d=0' if dd == ww == 0 else 'w=d>0' if dd == ww else 'w>d,d=0' if dd == 0 else 'w>d,d>0' if ww > dd else 'w<d')
        print(rid, mac, 'd=%s' % dd, 'w=%s' % ww, cls, 'bit' if ga[mac] else 'chain')
