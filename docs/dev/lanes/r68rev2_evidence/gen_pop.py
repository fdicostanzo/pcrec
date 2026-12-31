"""r68rev2: the FROZEN population of r68time_rule.md rev 2, made before any program of it was timed (COUNTS only).

Rev 1's generator (r68design_evidence/gen_pop.py), with review r428's changes:
  - limit a is banded by E_fail (esh.py: the expected shift on a probe whose window fails), default analysis; bands
    E0 [1, 1.4), E1 [1.4, 2), E2 [2, 3), E3 [3, 4), E4 [4, 6), E5 [6, 10), E6 10 and over; per row also E_rate, m(STOP),
    M, k, whether a test reads a context byte (an assertion), the stratum (W: M >= 0.5, the window fails by its own common
    tests; R: M < 0.5, it fails by a rare test), and the declined walk's kind at 129b49c1d (`--memfn=no-window-skip`:
    `table`, or `B<n>` a compare walk of n written compares; FLOOR-4's crossing rows are B4/B5);
  - inside an (a) band the rows alternate W, R, W, R .. in sha256 order (one stratum running out, the other goes on);
  - SPARES (RULE-9): 16 rows an (a) band, 36 at C3, C4, C5, 16 at C6 (the null band), 24 controls at C2; `rank` is the
    order inside the band; the judged rows are the first 12 (30; C6 12; C2 20) left after the dry run's drops;
  - EXCLUDED: every string of earlier.py's census (every earlier list, a checked grep), by pattern, and by search text
    (the kit's file-scope tables and macro lines and the scan statement, prefix `rx`) for every census string that
    looks like a pattern (keys cached in OUTDIR/seen_keys.txt with their count); rev 1's own population is in the
    census (r68design_evidence/r68_pop.tsv), so no row of rev 1 is a row of rev 2;
  - CHECKED at the end: no row's pattern is in R-67's frozen list (fresh3.tsv at c36d60faf), none in job 588's tables.
Order: by sha256 of the pattern; nothing is chosen by hand.

python3 -I -B gen_pop.py PCREC TREE OUTDIR [--keys-only]  ->  OUTDIR/r68_pop.tsv, a band count on stdout
"""
import hashlib, itertools, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esh, earlier

PCREC, TREE, OUT = sys.argv[1:4]
KEYS_ONLY = '--keys-only' in sys.argv
TEST_LIMIT = int(os.environ.get('R68_TEST_LIMIT', '0'))  # a smoke test of the code path only; the frozen file never sets it
RATE = esh.rate(PCREC, 'default')
TMP = os.path.join(OUT, 'tmp')
THREADS = 4
N_A, N_B, N_B6, N_B_CTL = 16, 36, 16, 24
BANDS_A = [(1.0, 1.4), (1.4, 2.0), (2.0, 3.0), (3.0, 4.0), (4.0, 6.0), (6.0, 10.0), (10.0, 1e9)]


def emit(pat, extra=()):
    return esh.emit(PCREC, pat, ['--no-captures', *extra], TMP)


def search_key(src):
    """the search's own text, prefix-free: the file-scope tables and macro lines of the kit, and the scan statement"""
    if not src: return None
    keep = [l for l in src.splitlines() if re.match(r'(static const unsigned char rx_mf\d+_|#define RX_MF\d+_)', l)
            or 'rx_mf1_s = (const unsigned char *)' in l]
    return '\n'.join(keep) or None


def pattern_like(s):
    if len(s) > 80 or '\n' in s or not re.search(r'\[|\\[wWdDsSbBN]|\.\{|\.\.', s): return False
    if re.search(r'[A-Za-z]{4,} [A-Za-z]{3,}', s): return False
    return not s.startswith(('docs/', 'tests/', 'memfn/', 'src/', 'http', '--', '$', 'python', 'make ', 'git '))


WV = re.compile(r'#define RX_MF\d+_WV\(\w+, \w+, (\w+)\) while \(\1(?: [+-] \d+)? < \w+ && !\((.*?)\)\) \1\+\+; ')
WVT = re.compile(r'#define RX_MF\d+_WV\(.*_st\[')


def walk_kind(src):
    if not src: return None
    if WVT.search(src): return 'table'
    ms = WV.findall(src)
    if len(ms) != 1: return None
    return 'B%d' % len(re.findall(r'<=|>=|==', ms[0][1]))


def sha(p): return hashlib.sha256(p.encode('latin-1')).hexdigest()


# ---- candidates, limit a: dense classes x window lengths x shapes (rev 1's) -----------------------------------------
DENSE = [r'\w', '[a-z]', '[A-Za-z]', r'[^\s]', r'\S', '[^\n]', '[0-9a-f]', '[0-9A-Fa-f]', '[a-m]', '[n-z]', '[^aeiou]',
         '[[:alnum:]]', '[a-z0-9]', '[a-z0-9_]', '[^ ]', '[a-zA-Z0-9.]', '[a-z.,]', '[^0-9]', '[aeiounrst]', '[a-z ]',
         '[ -~]', '[^A-Z]', '[a-f]', '[0-9a-z-]', r'[\w.-]', '[A-Z0-9a-z+/]', '[aeiou]', '[etaoin]', '[^\n\r]', r'[\w\s]']
SHAPES_A = ['{C}{{{k}}}', r'\b{C}{{{k}}}\b', '{C}{{{k}}}(?=[;:])', '(?<![0-9]){C}{{{k}}}', '{C}{{{k}}}x?', '[A-Z]{C}{{{km1}}}']
LENS = [2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 18, 20, 24, 28, 40]


def cand_a():
    out = set()
    for c, k, s in itertools.product(DENSE, LENS, SHAPES_A):
        if k == 2 and s.startswith('[A-Z]'): continue
        out.add(s.format(C=c, k=k, km1=k - 1))
    for c1, c2 in itertools.permutations(DENSE[:12], 2):
        out.add('%s%s' % (c1, c2)); out.add(r'\b%s%s\b' % (c1, c2))
    return sorted(out, key=sha)


# ---- candidates, limit b: classes of 2..6 written compares, one stop, near-miss windows (rev 1's, seed 68) --------
def classes_b():
    import random
    rnd = random.Random(68)
    pool = [chr(x) for x in range(33, 127) if chr(x) not in '\\]^-[']
    seen = set()
    for _ in range(40000):
        parts = []
        for _ in range(rnd.randint(1, 4)):
            a = rnd.choice(pool)
            if rnd.random() < 0.5:
                b = chr(min(126, ord(a) + rnd.randint(1, 12)))
                if b in '\\]^-[' or b <= a: parts.append(a)
                else: parts.append('%s-%s' % (a, b))
            else: parts.append(a)
        c = '[%s]' % ''.join(parts)
        if c not in seen:
            seen.add(c); yield c


SHAPES_B = ['{C}', '{C}[0-9]{{2}}', '{C}[A-Z][a-z]', '{C}(?=[0-9])', r'{C}\b', r'\b{C}', '(?<![a-z]){C}', '{C}x[0-9]']


def judge(p, limit):
    src = emit(p)
    if not src: return None
    if limit == 'a':
        ss = esh.sites(src) if esh.SH.search(src) else None
        if not ss or len(ss) != 1: return None
        s = ss[0]; f = s.facts(RATE)
        ctx = any(o < 0 or o >= s.k for o, _ in s.tests)
        return (p, 'a', (s.k, f, ctx, walk_kind(emit(p, ['--memfn=no-window-skip']))), search_key(src))
    if esh.SH.search(src): return None
    n = walk_kind(emit(p, ['--memfn=no-byte-table']))
    if not n or n == 'table' or not 2 <= int(n[1:]) <= 6: return None
    return (p, 'b', int(n[1:]), search_key(src))


def main():
    os.makedirs(TMP, exist_ok=True)
    S, by = earlier.seen(TREE)
    earlier.check(S, by)
    kf = os.path.join(OUT, 'seen_keys.txt')
    if os.path.exists(kf):
        exkeys = set(open(kf, encoding='latin-1').read().split('\n\x00\n')) - {''}
    else:
        pl = sorted(s for s in S if pattern_like(s))
        with ThreadPoolExecutor(THREADS) as tp:
            exkeys = {k for k in tp.map(lambda p: search_key(emit(p)), pl) if k}
        open(kf, 'w', encoding='latin-1').write('\n\x00\n'.join(sorted(exkeys)))
        print('census strings', len(S), 'pattern-like', len(pl), 'search texts', len(exkeys))
    if KEYS_ONLY: return
    ca = [p for p in cand_a() if p not in S]
    cb = sorted({s.format(C=c) for c in itertools.islice(classes_b(), 900) for s in SHAPES_B} - S, key=sha)
    if TEST_LIMIT: ca, cb = ca[:TEST_LIMIT], cb[:TEST_LIMIT]
    with ThreadPoolExecutor(THREADS) as tp:
        ra = [r for r in tp.map(lambda p: judge(p, 'a'), ca) if r]
        rb = [r for r in tp.map(lambda p: judge(p, 'b'), cb[:6000]) if r]
    keys, rows, cnt = set(exkeys), [], {}
    for band in range(len(BANDS_A)):
        lo, hi = BANDS_A[band]
        strata = {'W': [], 'R': []}
        for p, _, (k, f, ctx, wk), key in ra:
            if lo <= f['e_fail'] < hi: strata['W' if f['M'] >= 0.5 else 'R'].append((p, k, f, ctx, wk, key))
        order, turn = [], 'W'
        while len(order) < N_A and (strata['W'] or strata['R']):
            q = strata[turn] or strata['R' if turn == 'W' else 'W']
            p, k, f, ctx, wk, key = q.pop(0)
            if key in keys: continue
            keys.add(key); order.append((p, k, f, ctx, wk, 'W' if f['M'] >= 0.5 else 'R'))
            turn = 'R' if turn == 'W' else 'W'
        for i, (p, k, f, ctx, wk, st) in enumerate(order):
            rows.append(('a', 'E%d' % band, i + 1, k, '%.3f' % f['e_fail'], '%.3f' % f['e_rate'], '%.3f' % f['m_stop'],
                         '%.3f' % f['M'], 'y' if ctx else 'n', st, wk or '-', p))
        cnt[('a', band)] = len(order)
    for p, _, n, key in rb:
        need = {2: N_B_CTL, 6: N_B6}.get(n, N_B)
        if cnt.get(('b', n), 0) >= need or key in keys: continue
        keys.add(key); cnt[('b', n)] = cnt.get(('b', n), 0) + 1
        rows.append(('b', 'C%d' % n, cnt[('b', n)], '-', '%d' % n, '-', '-', '-', '-', '-', '-', p))
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    # the checks the review asked for, on the frozen rows
    r67 = earlier.git(TREE, 'show', earlier.R67 + ':docs/dev/lanes/r67list_evidence/fresh3.tsv')
    f3 = {x for l in r67.splitlines() for x in earlier.forms(l.split('\t')[3])} if r67 else None
    s3 = {x for f in ('esh_588.tsv', 'sample_588.tsv', 'pair_588.tsv')
          for l in open(os.path.join(TREE, 'docs/dev/lanes/s3_evidence', f), encoding='latin-1') for c in l.split('\t')
          for x in earlier.forms(c)}
    assert f3, 'fresh3.tsv not read'
    clash = [r[-1] for r in rows if r[-1] in f3 or r[-1] in s3 or r[-1] in S]
    assert not clash, clash
    with open(os.path.join(OUT, 'r68_pop.tsv'), 'w', encoding='latin-1') as f:
        f.write('# r68time_rule.md rev 2 population, FROZEN with the rule; gen_pop.py (r68rev2); census strings %d, '
                'search texts %d; shares no pattern with fresh3.tsv (%d rows) or job 588\n' % (len(S), len(exkeys), len(r67.splitlines())))
        f.write('id\tlimit\tband\trank\tk\tvalue\tE_rate\tm_stop\tM\tcontext\tstratum\tw_walk\tpattern_esc\n')
        for i, r in enumerate(rows):
            f.write('r68b_%03d\t%s\t%s\n' % (i, '\t'.join(str(x) for x in r[:-1]), r[-1].encode('unicode_escape').decode('latin-1')))
    print('census strings', len(S), 'search texts', len(exkeys), '| candidates a', len(ca), 'one D-hors site', len(ra),
          '| candidates b', min(len(cb), 6000), 'B-walk 2..6', len(rb))
    for b in sorted(cnt): print(b, cnt[b])


main()
