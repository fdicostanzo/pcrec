"""r68rev3: the FROZEN population of limit (a)'s rule (r68time_rule.md rev 3), made before any program of it was timed
(COUNTS only), at R-67's BUILT code (the baseline, COORD-R2).

Limit (a) is the shortest-window fact (R-7): D-hors is declined where the window has k <= 2 positions. Two groups:
  M, the MOVERS: generated windows with k = 2 that take D-hors at the baseline (one `<H>sh[256]` site); the decline
    moves them. Four strata, taken in turn in sha256 order: (W, tab), (R, tab), (W, cmp), (R, cmp), where W: M >= 0.5
    (the window fails by its own common tests), R: M < 0.5 (it fails by a rare test: an assertion's context, a rare
    position), tab: the declined walk reads a table, cmp: it writes compares (R-67's WL at 1 to 4). 64 rows; the
    judged rows are the first 48 left after the dry run's drops.
  N, the NULLS: generated windows with k >= 3 that take D-hors; (a) leaves their text as it is, so H and W are one
    program: the null. Two strata in turn: k 3 to 8 (R-68's "windows of 2 to 8 bytes") and k 9 and over. 32 rows; the
    judged rows are the first 24 left.
Per row: k, the largest shift, E_fail under default, log and weblog and E_rate (REPORTED beside, never deciding), m(STOP),
M, whether a test reads a context byte, the stratum, the declined walk's kind (`table`, `B<n>`; `+WL` where R-67's loop
macro is written), the pattern.
EXCLUDED, by earlier3.py's census (every earlier list, widened; COORD-R1): a candidate equal to a seen string, or found
as a SUBSTRING of any file of docs/, memfn/docs/, tests/memfn/ or the running lanes' branch files, or whose search text
(the kit's file-scope tables and macro lines and the scan statement, prefix `rx`) equals a seen pattern-like string's.
CHECKED at the end: no row in R-67's frozen list (fresh3.tsv at c36d60faf), none in job 588's tables, none in rev 2's
population, and every row's search text distinct. Order: sha256 of the pattern; nothing is chosen by hand.

python3 -I -B gen_pop3.py PCREC TREE OUTDIR  ->  OUTDIR/r68a_pop.tsv, counts on stdout
"""
import hashlib, itertools, multiprocessing, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'r68rev2_evidence')]
import esh  # noqa: E402
import earlier as E2  # noqa: E402
import earlier3  # noqa: E402

PCREC, TREE, OUT = sys.argv[1:4]
RATES = {a: esh.rate(PCREC, a) for a in esh.ANALYSES}
TMP = os.path.join(OUT, 'tmp')
THREADS = int(os.environ.get('R68_THREADS', '6'))
N_M, N_N = 64, 32
STRATA_M = [('W', 'tab'), ('R', 'tab'), ('W', 'cmp'), ('R', 'cmp')]
STRATA_N = ['short', 'long']


def emit(pat, extra=()):
    return esh.emit(PCREC, pat, ['--no-captures', *extra], TMP)


def search_key(src):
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
    wl = '+WL' if re.search(r'#define RX_MF\d+_WL\(', src) else ''
    if WVT.search(src): return 'table' + wl
    ms = WV.findall(src)
    if len(ms) != 1: return None
    return 'B%d%s' % (len(re.findall(r'<=|>=|==', ms[0][1])), wl)


def sha(p): return hashlib.sha256(p.encode('latin-1')).hexdigest()


DENSE = [r'\w', '[a-z]', '[A-Za-z]', r'[^\s]', r'\S', '[^\n]', '[0-9a-f]', '[0-9A-Fa-f]', '[a-m]', '[n-z]', '[^aeiou]',
         '[[:alnum:]]', '[a-z0-9]', '[a-z0-9_]', '[^ ]', '[a-zA-Z0-9.]', '[a-z.,]', '[^0-9]', '[aeiounrst]', '[a-z ]',
         '[ -~]', '[^A-Z]', '[a-f]', '[0-9a-z-]', r'[\w.-]', '[A-Z0-9a-z+/]', '[aeiou]', '[etaoin]', '[^\n\r]', r'[\w\s]']
SHAPES = ['{C}{{{k}}}', r'\b{C}{{{k}}}\b', '{C}{{{k}}}(?=[;:])', '(?<![0-9]){C}{{{k}}}', '{C}{{{k}}}x?', '[A-Z]{C}{{{km1}}}']
LENS = [2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 18, 20, 24, 28, 40]
PAIRS = ['{a}{b}', r'\b{a}{b}\b', '(?<![0-9]){a}{b}', '{a}{b}(?=[;:])', '{a}{b}x?']
RANGES2 = ['{C}{{2,4}}?', '{C}{{2,3}}', r'\b{C}{{2,5}}\b']


def candidates():
    out = set()
    for c, k, s in itertools.product(DENSE, LENS, SHAPES):
        if k == 2 and s.startswith('[A-Z]'): continue
        out.add(s.format(C=c, k=k, km1=k - 1))
    for a, b in itertools.permutations(DENSE, 2):
        for s in PAIRS: out.add(s.format(a=a, b=b))
    for c, s in itertools.product(DENSE, RANGES2): out.add(s.format(C=c))
    return sorted(out, key=sha)


def judge(p):
    src = emit(p)
    if not src or not esh.SH.search(src): return None
    ss = esh.sites(src)
    if not ss or len(ss) != 1: return None
    s = ss[0]
    f = {a: s.facts(r) for a, r in RATES.items()}
    ctx = any(o < 0 or o > s.d for o, _ in s.tests)
    return dict(p=p, k=s.d + 1, maxsh=s.k, f=f, ctx=ctx, wk=walk_kind(emit(p, ['--memfn=no-window-skip'])),
                key=search_key(src))


def _key(p):
    return search_key(emit(p))


# processes, not threads: the per-compile Python work holds the GIL (one core at 106 % in a first try, killed)
POOL = multiprocessing.get_context('fork').Pool


def main():
    os.makedirs(TMP, exist_ok=True)
    C = earlier3.Census(TREE)
    C.check()
    kf = os.path.join(OUT, 'seen_keys.txt')
    if os.path.exists(kf):
        exkeys = set(open(kf, encoding='latin-1').read().split('\n\x00\n')) - {''}
        npl = -1
    else:
        pl = sorted(s for s in C.S if pattern_like(s)); npl = len(pl)
        with POOL(THREADS) as tp:
            exkeys = {k for k in tp.imap_unordered(_key, pl, chunksize=256) if k}
        open(kf, 'w', encoding='latin-1').write('\n\x00\n'.join(sorted(exkeys)))
    print('census strings', len(C.S), 'pattern-like compiled', npl, 'search texts', len(exkeys))
    cand = candidates()
    drop = {'seen': 0, 'substring': 0}
    live = []
    for p in cand:
        if p in C.S: drop['seen'] += 1; continue
        live.append(p)
    print('candidates', len(cand), 'dropped as seen', drop['seen'], 'live', len(live))
    M = {s: [] for s in STRATA_M}; N = {s: [] for s in STRATA_N}
    keys, judged, dkey, other = set(exkeys), 0, 0, 0
    with POOL(THREADS) as tp:
        for i in range(0, len(live), 240):
            if all(len(v) >= N_M for v in M.values()) and all(len(v) >= N_N for v in N.values()): break
            for r in tp.map(judge, live[i:i + 240]):
                judged += 1
                if not r or not r['wk']: other += 1; continue
                if r['key'] in keys: dkey += 1; continue
                st = 'W' if r['f']['default']['M'] >= 0.5 else 'R'
                if r['k'] == 2:
                    cell = M[(st, 'tab' if r['wk'].startswith('table') else 'cmp')]
                    lim = N_M
                elif r['k'] >= 3:
                    cell = N['short' if r['k'] <= 8 else 'long']; lim = N_N
                else:
                    other += 1; continue
                if len(cell) >= lim: continue
                if C.has(r['p']): drop['substring'] += 1; continue  # asked of every row taken, never of all
                keys.add(r['key']); r['st'] = st; cell.append(r)
    print('judged', judged, 'no single D-hors site or unread walk', other, 'dropped by search text', dkey,
          'dropped as a substring of a census file', drop['substring'])
    rows = []

    def take(group, strata, n):
        order, q = [], {s: list(v) for s, v in strata.items()}
        while len(order) < n and any(q.values()):
            for s in strata:
                if q[s] and len(order) < n: order.append((s, q[s].pop(0)))
        for i, (s, r) in enumerate(order):
            f = r['f']
            rows.append((group, i + 1, s if isinstance(s, str) else '%s/%s' % s, r['k'], r['maxsh'],
                         '%.3f' % f['default']['e_fail'], '%.3f' % f['log']['e_fail'], '%.3f' % f['weblog']['e_fail'],
                         '%.3f' % f['default']['e_rate'], '%.3f' % f['default']['m_stop'], '%.3f' % f['default']['M'],
                         'y' if r['ctx'] else 'n', r['wk'], r['p']))
        return {s if isinstance(s, str) else '%s/%s' % s: len(v) for s, v in strata.items()}

    cm = take('M', M, N_M); cn = take('N', N, N_N)
    # the checks, on the frozen rows
    r67 = E2.git(TREE, 'show', E2.R67 + ':docs/dev/lanes/r67list_evidence/fresh3.tsv')
    f3 = {x for l in r67.splitlines() for x in E2.forms(l.split('\t')[3])} if r67 else None
    assert f3, 'fresh3.tsv not read'
    s3 = {x for f in ('esh_588.tsv', 'sample_588.tsv', 'pair_588.tsv')
          for l in open(os.path.join(TREE, 'docs/dev/lanes/s3_evidence', f), encoding='latin-1') for c in l.split('\t')
          for x in E2.forms(c)}
    r2 = {l.split('\t')[-1].encode('latin-1').decode('unicode_escape')
          for l in open(os.path.join(TREE, 'docs/dev/lanes/r68rev2_evidence/r68_pop.tsv'), encoding='latin-1')
          if l.startswith('r68b_')}
    clash = [r[-1] for r in rows if r[-1] in f3 or r[-1] in s3 or r[-1] in r2 or r[-1] in C.S or C.has(r[-1])]
    assert not clash, clash
    with open(os.path.join(OUT, 'r68a_pop.tsv'), 'w', encoding='latin-1') as f:
        f.write('# r68time_rule.md rev 3 (limit (a)) population, FROZEN with the rule; gen_pop3.py (r68rev3) at R-67 '
                'U1 7bc3ad695; census strings %d, search texts %d; no row in fresh3.tsv, job 588, rev 2\'s population, '
                'any seen string or any census file as a substring\n' % (len(C.S), len(exkeys)))
        f.write('id\tgroup\trank\tstratum\tk\tmax_sh\tEfail_default\tEfail_log\tEfail_weblog\tE_rate\tm_stop\tM\tcontext'
                '\tw_walk\tpattern_esc\n')
        for i, r in enumerate(rows):
            f.write('r68a_%03d\t%s\t%s\n' % (i, '\t'.join(str(x) for x in r[:-1]),
                                             r[-1].encode('unicode_escape').decode('latin-1')))
    print('M strata', cm, '| N strata', cn, '| rows', len(rows))


if __name__ == '__main__':
    main()
