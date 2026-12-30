#!/usr/bin/env python3
"""edge_scan.py -- lane r64u2pfix (main's F14 ruling, r415): at DEFAULT options, does any row's engine or size-cap
outcome differ between NEW (the default, the walk macro) and OLD (`--memfn=no-walk-vector`, the build before's bytes)?

  python3 -I edge_scan.py --pcrec BIN --tree TREE --out DIR [--bench BENCHROOT] [--jobs J]

Populations: (1) the census population tests/memfn/timing/u2time_pop.tsv (606 rows, its own args, --features all, as
u2p_census.py compiles them); (2) pcrec-bench's patterns (BENCHROOT/*/patterns/*.rx; the x86 census's 412) the same
way; (3) the corpus as emit_sweep reads it (every distinct pattern of every .rxt under tests/, --features all, at the
byte and the `-e utf8` base). Each arm is written under the SAME basename in its own dir (r415 F11). A row DIFFERS
when one arm compiles and the other refuses, or when any VALUE stamp (`#define RX_NAME value`, function-like lines
left out) differs; the engine and size-cap stamps (RX_ENGINE, RX_ENGINE_SEL, RX_ENGINE_WHY, RX_VM_PREFILTER, the
DFA table stamps) are value stamps. Prints one count line per population and the differing rows; exit 0 iff 0.
"""
import argparse, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser()
ap.add_argument('--pcrec', required=True); ap.add_argument('--tree', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--bench', default=''); ap.add_argument('--jobs', type=int, default=6)
a = ap.parse_args()
sys.path.insert(0, a.tree + '/tests/memfn/timing'); sys.path.insert(0, a.tree + '/scripts')
import u2time_lib as L          # noqa: E402
import emit_sweep as ES         # noqa: E402

STAMP = re.compile(rb'^#define (RX_[A-Za-z0-9_]+)[ \t]+(.*)$', re.M)   # value stamps only: a `(` right after the name is not matched

rows = []
for r in L.read_pop(a.tree + '/tests/memfn/timing/u2time_pop.tsv'):
    rows.append(('pop', r['id'], L.args(r['args']), L.unesc(r['pattern_esc'])))
if a.bench:
    k = 0
    for d in sorted(os.listdir(a.bench)):
        pd = os.path.join(a.bench, d, 'patterns')
        if os.path.isdir(pd):
            for fn in sorted(os.listdir(pd)):
                if fn.endswith('.rx'):
                    p = open(os.path.join(pd, fn), 'rb').read()
                    rows.append(('bench', 'b%04d' % k, [], p[:-1] if p.endswith(b'\n') else p)); k += 1
seen = set(); k = 0
for rel, kind, pat in ES.enumerate_corpus(a.pcrec, a.tree, 120):
    if pat in seen:
        continue
    seen.add(pat)
    for base, extra in (('byte', []), ('utf8', ['-e', 'utf8'])):
        rows.append(('corpus-' + base, 'c%05d%s' % (k, base[0]), extra, pat))
    k += 1
for d in ('n', 'o', 'tmp'):
    os.makedirs(f'{a.out}/{d}', exist_ok=True)
os.environ['TMPDIR'] = a.out + '/tmp'


def arm(i, args, pat, sub, extra):
    out = f'{a.out}/{sub}/{i}.c'
    try:
        r = subprocess.run([a.pcrec, '-p', 'rx', '--features', 'all', *args, *extra, '-o', out, '--pattern', pat],
                           capture_output=True, timeout=300)
        rc = r.returncode
    except subprocess.TimeoutExpired:
        return ('timeout', None)
    if rc:
        return ('refused', None)
    t = open(out, 'rb').read()
    os.remove(out)
    return ('ok', [(m.group(1), m.group(2)) for m in STAMP.finditer(t)])


def one(row):
    pop, i, args, pat = row
    n = arm(i, args, pat, 'n', []); o = arm(i, args, pat, 'o', ['--memfn=no-walk-vector'])
    if n[0] != o[0]:
        return (pop, i, 'STATE NEW=%s OLD=%s' % (n[0], o[0]), pat)
    if n[0] == 'ok' and n[1] != o[1]:
        dn = [x for x in n[1] if x not in o[1]]; do = [x for x in o[1] if x not in n[1]]
        return (pop, i, 'STAMPS NEW-only %r OLD-only %r' % (dn[:4], do[:4]), pat)
    return (pop, i, 'same-' + n[0], pat)


with ThreadPoolExecutor(a.jobs) as ex:
    R = list(ex.map(one, rows))
bad = [x for x in R if not x[2].startswith('same-')]
with open(f'{a.out}/edge_rows.tsv', 'w') as f:
    f.write('population\tid\tverdict\tpattern_esc\n')
    for pop, i, v, pat in R:
        f.write(f'{pop}\t{i}\t{v}\t{L.esc(pat)}\n')
for pop in sorted({x[0] for x in R}):
    P = [x for x in R if x[0] == pop]
    print(f'EDGE {pop}: rows {len(P)}; both compile {sum(x[2] == "same-ok" for x in P)}; both refuse '
          f'{sum(x[2] == "same-refused" for x in P)}; both time out {sum(x[2] == "same-timeout" for x in P)}; '
          f'DIFFER {sum(1 for x in P if not x[2].startswith("same-"))}')
for x in bad:
    print('DIFFER', x[0], x[1], x[2], L.esc(x[3])[:120])
print(f'EDGE TOTAL: rows {len(R)}; engine/size-cap/stamp/refusal differences at default options: {len(bad)}')
sys.exit(1 if bad else 0)
