"""r69build cblock_identity.py: THE PROOF THAT THE kit_compiler_block COMMIT MOVES NO EMITTED BYTE (walk_bound.md rev 3 §4.1,
§12 unit A; R-2 item 7, R-3 item 3). Compile only: no time, no compiler of the artifact is run.

  python3 -I cblock_identity.py OUT BASE NEW [J]

BASE, NEW: two pcrec binaries (the commit's parent and the commit, one box). Per pair: BASE and NEW are run with the same
argv, `-p rx --features all ROWFLAGS ARM -o DIR/rx.c --pattern P`, and rc, stderr, rx.c and rx.h must be byte-equal,
with NO normalisation of rx.c and rx.h (the commit is not an abi event); stderr's output directory is rewritten to `DIR`
(the two sides write to two directories; r448 IDENT-2).
  leg 1: R-72's 684 timed rows (docs/dev/lanes/r71_evidence/time/pop.tsv; set/icase/enc columns as r72_evidence/
         objcheck72.py reads them) x {default, --memfn=walk-rotated, --memfn=no-walk-rotated}
  leg 2: R-67's census (tests/memfn/timing/u2time_pop.tsv, 606 rows, its args column) x {default, --memfn=no-walk-loop}
  leg 3: the same 606 at the top vector level, -fmemfn-simd=x86-64-v3 (one arm)
COUNTS, NO CONSTANTS (r447 FI-9): per leg and arm, in each side's rx.c, the `#if defined(__GNUC__) && !defined(__clang__)`
blocks PER MACRO (the name of the `#define` line that follows, by its suffix `_WL` or `_PFWALK`, any other suffix its own
key) and the one-arm `_WL` defines that stand outside such a block (the PLACE CLAUSE's vector-level WL). NEW's counts must
EQUAL BASE's, per key; every count that reaches the writer (leg 1 default PFWALK, leg 2 default WL, leg 3 WL in a block or
one-arm) must be ABOVE ZERO (K35). A row holding both macros is counted under each.
Last line: `cblock: COMPLETE pairs N equal E differ D counts-equal Y floors-held Y` (PASS iff D == 0 and both Y; exit 0).
For the CONTROL (must be red) the caller builds NEW with a one-byte plant in the writer's condition string and expects
the differing pairs to be exactly the pairs whose BASE text holds a condition line (`control-shape: ... ARE exactly`).
"""
import csv, os, re, subprocess, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

H = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(H))))
POP72 = os.path.join(TREE, 'docs/dev/lanes/r71_evidence/time/pop.tsv')
POP67 = os.path.join(TREE, 'tests/memfn/timing/u2time_pop.tsv')
un = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1')
COND = '#if defined(__GNUC__) && !defined(__clang__)\n'
BLOCK = re.compile(r'^#if defined\(__GNUC__\) && !defined\(__clang__\)\n#define (\w+?)\(', re.M)
DEF = re.compile(r'^#define (\w+_WL)\(', re.M)


def rows():
    """[(leg, id, rowflags, pattern bytes, arm flags)]"""
    out = []
    for u in csv.DictReader(open(POP72, encoding='latin-1'), delimiter='\t', quoting=3):
        fl = ['--no-captures'] * (u['set'] == 'nocap') + ['-i'] * (u['icase'] == '1') + ['-e', 'utf8'] * (u['enc'] == 'utf8')
        for arm in ('', '--memfn=walk-rotated', '--memfn=no-walk-rotated'):
            out.append(('1', u['id'], fl, un(u['pattern_esc']), [arm] if arm else []))
    p67 = list(csv.DictReader(open(POP67, encoding='latin-1'), delimiter='\t', quoting=3))
    for u in p67:
        fl = [] if u['args'] in ('', '-') else [x.replace('_', ' ') for x in u['args'].split()]
        for arm in ('', '--memfn=no-walk-loop'):
            out.append(('2', u['id'], fl, un(u['pattern_esc']), [arm] if arm else []))
    for u in p67:
        fl = [] if u['args'] in ('', '-') else [x.replace('_', ' ') for x in u['args'].split()]
        out.append(('3', u['id'], fl, un(u['pattern_esc']), ['-fmemfn-simd=x86-64-v3']))
    return out


def emit(b, d, r):
    os.makedirs(d, exist_ok=True)
    p = subprocess.run([b, '-p', 'rx', '--features', 'all', *r[2], *r[4], '-o', d + '/rx.c', '--pattern', r[3]],
                       capture_output=True, timeout=300)
    got = {'rc': str(p.returncode).encode(), 'stderr': p.stderr.replace(d.encode(), b'DIR')}
    for f in ('rx.c', 'rx.h'):
        fp = os.path.join(d, f)
        got[f] = open(fp, 'rb').read() if os.path.exists(fp) else None
        if os.path.exists(fp): os.remove(fp)
    return got


def counts(c):
    """Counter of condition blocks per macro suffix and of one-arm WL defines outside a block"""
    t = (c or b'').decode('latin-1'); k = Counter()
    for m in BLOCK.finditer(t):
        k['block' + re.sub(r'^\w*?_MF\d+', '', m.group(1))] += 1
    inb = {m.start() for m in DEF.finditer(t) if t[max(0, m.start() - len(COND)):m.start()] == COND or
           t[:m.start()].endswith('#else\n')}
    k['onearm_WL'] += sum(1 for m in DEF.finditer(t) if m.start() not in inb)
    return k


def one(a):
    i, r, out, base, new = a
    d = os.path.join(out, 'w%d' % i)
    x, y = emit(base, d + '/b', r), emit(new, d + '/n', r)
    bad = [k for k in x if x[k] != y[k]]
    return r[0], r[1], ' '.join(r[4]) or 'default', bad, counts(x['rx.c']), counts(y['rx.c']), COND.encode() in (x['rx.c'] or b'')


def main():
    out, base, new = sys.argv[1:4]
    j = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    R = rows()
    print('cblock: BASE %s NEW %s rows %d (leg1 %d, leg2 %d, leg3 %d)' % (base, new, len(R),
          *(sum(1 for r in R if r[0] == g) for g in '123')))
    cb, cn, differ, cond_rows, condset = {}, {}, [], 0, set()
    with ThreadPoolExecutor(j) as ex:
        for leg, rid, arm, bad, kb_, kn, hascond in ex.map(one, [(i, r, out, base, new) for i, r in enumerate(R)]):
            cb.setdefault((leg, arm), Counter()).update(kb_)
            cn.setdefault((leg, arm), Counter()).update(kn)
            cond_rows += hascond
            if hascond: condset.add((leg, rid, arm))
            if bad:
                differ.append((leg, rid, arm, bad))
    for x in differ[:40]:
        print('DIFFER leg %s %s %s: %s' % x)
    ok_counts = True
    for key in sorted(set(cb) | set(cn)):
        b, n = cb.get(key, Counter()), cn.get(key, Counter())
        eq = b == n
        ok_counts &= eq
        print('counts leg %s arm %-24s BASE %s NEW %s %s' % (key[0], key[1], dict(sorted(b.items())), dict(sorted(n.items())),
                                                           'equal' if eq else 'DIFFER'))
    fl = {('1', 'default'): ['block_PFWALK'], ('2', 'default'): ['block_WL'], ('3', '-fmemfn-simd=x86-64-v3'): ['block_WL', 'onearm_WL']}
    ok_floor = True
    for key, ks in fl.items():
        v = sum(cb.get(key, Counter())[k] for k in ks)
        print('floor leg %s %s %s: %d %s' % (key[0], key[1], '+'.join(ks), v, 'held' if v > 0 else 'FAILS (K35)'))
        ok_floor &= v > 0
    print('cond-rows %d (pairs whose BASE rx.c holds the condition line)' % cond_rows)
    dset = {(l, i, a) for l, i, a, _ in differ}
    print('control-shape: the differing pairs %s the cond-rows (differ-only %d, cond-only %d)' % (
        'ARE exactly' if dset == condset else 'are NOT', len(dset - condset), len(condset - dset)))
    print('cblock: COMPLETE pairs %d equal %d differ %d counts-equal %s floors-held %s' % (
        len(R), len(R) - len(differ), len(differ), 'Y' if ok_counts else 'N', 'Y' if ok_floor else 'N'))
    return 0 if not differ and ok_counts and ok_floor else 1


if __name__ == '__main__':
    sys.exit(main())
