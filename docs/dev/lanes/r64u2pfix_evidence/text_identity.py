#!/usr/bin/env python3
"""text_identity.py -- lane r64u2pfix: does the lane's build emit the SAME text as the de44e34dc build (r64u2p's)?
Both default and --memfn=no-walk-vector, over the census population and every distinct corpus pattern at byte and
utf8, same basename in two dirs. Prints the count of rows whose text (or refusal state) differs; exit 0 iff 0.
  python3 -I text_identity.py --a BIN_A --b BIN_B --tree TREE --out DIR [--jobs J]
"""
import argparse, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ap = argparse.ArgumentParser()
for k in ('--a', '--b', '--tree', '--out'):
    ap.add_argument(k, required=True)
ap.add_argument('--jobs', type=int, default=8)
a = ap.parse_args()
sys.path.insert(0, a.tree + '/tests/memfn/timing'); sys.path.insert(0, a.tree + '/scripts')
import u2time_lib as L      # noqa: E402
import emit_sweep as ES     # noqa: E402
rows = [(r['id'], L.args(r['args']), L.unesc(r['pattern_esc'])) for r in L.read_pop(a.tree + '/tests/memfn/timing/u2time_pop.tsv')]
seen = set(); k = 0
for _, _, pat in ES.enumerate_corpus(a.b, a.tree, 120):
    if pat in seen:
        continue
    seen.add(pat); k += 1
    rows += [('c%05db' % k, [], pat), ('c%05du' % k, ['-e', 'utf8'], pat)]
for d in ('a', 'b', 'tmp'):
    os.makedirs(f'{a.out}/{d}', exist_ok=True)
os.environ['TMPDIR'] = a.out + '/tmp'


def text(binary, sub, i, args, pat, extra):
    out = f'{a.out}/{sub}/{i}.c'
    r = subprocess.run([binary, '-p', 'rx', '--features', 'all', *args, *extra, '-o', out, '--pattern', pat],
                       capture_output=True, timeout=300)
    if r.returncode:
        return None
    t = open(out, 'rb').read(); os.remove(out)
    return t


def one(row):
    i, args, pat = row
    bad = []
    for extra in ([], ['--memfn=no-walk-vector']):
        if text(a.a, 'a', i, args, pat, extra) != text(a.b, 'b', i, args, pat, extra):
            bad.append(' '.join(extra) or 'default')
    return i, bad


with ThreadPoolExecutor(a.jobs) as ex:
    R = list(ex.map(one, rows))
diff = [(i, b) for i, b in R if b]
print(f'TEXT IDENTITY: {len(R)} rows x 2 arms; rows differing {len(diff)}' + (f' {diff[:20]}' if diff else ''))
sys.exit(1 if diff else 0)
