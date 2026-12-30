"""r68design prototype (THROWAWAY, design evidence only; COUNTS, never times): limit (a), the hop.

For every no-capture B-hors site of the census (hors_sites.tsv), two texts from pcrec at this worktree's base:
  H  the default (B-hors: probe, test, `c += sh[b]`)
  D  `--memfn=no-window-skip` (D-hors denied: the row below decides; its search row is read from the text)
and, from D by r67design's `r67()` (form Qs), DQ: what gcc would run there once R-67 lands.
Compiled gcc-16 -O2 arm64, Apple clang -O2 arm64 and x86-64. Read: the hot loop (the smallest backward conditional
branch loop holding a byte load), its instructions; whether H's loop holds the two dependent loads (byte, then sh[byte])
that a hop must wait for. Forecast per byte: H's loop over E[sh] (the expected shift under the default byte-rate)
against D's loop (one byte a turn, the walk's own floor). A forecast, not a time: the loss is latency (two loads a hop),
which an instruction count cannot see; the count shows only what the hop must beat.

python3 -I -B hop.py PCREC LIBDIR CENSUS.tsv OUTDIR
"""
import os, re, subprocess, sys
PCREC, LIB, CENSUS, OUT = sys.argv[1:5]
here = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.abspath(os.path.join(here, '../../../..'))
sys.path[:0] = [LIB, here, TREE + '/tests/memfn/timing', TREE + '/docs/dev/lanes/loopwhy_evidence']
import r67census as R  # noqa: E402
from kern import hot  # noqa: E402  (kern.py runs nothing on import: guarded below)

CELLS = [('gcc-16', 'gcc-16', [], 'arm64'), ('clang-a64', 'clang', [], 'arm64'),
         ('clang-x86', 'clang', ['-target', 'x86_64-apple-macos'], 'x86')]


def build(src, cc, extra, arch, obj):
    r = subprocess.run([cc, '-O2', '-c', '-w', *extra, '-o', obj, src], capture_output=True)
    return hot(obj, arch) if r.returncode == 0 else None


def row_kind(t):
    if re.search(r'_sh\[256\]', t): return 'hop'
    if re.search(r'_st\[256\]', t): return 'walk-table'
    if re.search(r'_WV\(', t): return 'walk'
    if 'memchr' in t: return 'memchr'
    return 'other'


os.makedirs(OUT, exist_ok=True)
rows = [l.rstrip('\n').split('\t') for l in open(CENSUS)][1:]
print('pattern\tk\tEsh\tD_row\t' + '\t'.join('H/%s\tD/%s\tDQ/%s' % (c[0], c[0], c[0]) for c in CELLS) + '\tH_per_byte(gcc)')
for r in rows:
    if r[0] != 'nocap': continue
    pat = r[1].encode().decode('unicode_escape'); k = r[3]; esh = float(r[6])
    b = os.path.join(OUT, 'p%02d' % rows.index(r))
    for f, extra in (('H', []), ('D', ['--memfn=no-window-skip'])):
        subprocess.run([PCREC, '-p', 'rx', '--features', 'all', '--no-captures', *extra, '-o', b + f + '.c', '--pattern', pat], check=True)
    d = open(b + 'D.c', encoding='latin-1').read()
    q, sites, skip = R.r67(d, 'Qs')
    open(b + 'DQ.c', 'w', encoding='latin-1').write(q)
    out = []
    for name, cc, extra, arch in CELLS:
        for f in ('H', 'D', 'DQ'):
            if f == 'DQ' and (cc == 'clang' or not sites):
                out.append('='); continue
            h = build(b + f + '.c', cc, extra, arch, '%s%s_%s.o' % (b, f, name))
            out.append(str(h[0]) if h else 'ERR')
    hg = int(out[0]) if out[0].isdigit() else 0
    print('%s\t%s\t%.2f\t%s\t%s\t%.1f' % (r[1], k, esh, row_kind(d), '\t'.join(out), hg / esh))
