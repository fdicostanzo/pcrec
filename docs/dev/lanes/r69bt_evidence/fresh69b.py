"""python3 -I fresh69b.py list|check|smoke OUT: R-69 VERSION 2's ONE population, BOTH site classes (main's r69bt_rulings.md item 4;
lane r69bt). A SMALL DERIVED SCRIPT: it imports the two FROZEN draws by path, r69list's fresh69.py (sha256 fefa0eab...) and r69zero's
fresh69z.py (sha256 4df0a29e...), checks both hashes (exit 4 on any other), and changes ONLY what this population needs; the
exclusion lists, the loop and stop-set reading, classify(), wt_of(), the frequency buckets, the scratch STOP and the check are
theirs, called, not copied. The diff, item by item (each is marked `# DIFF n` below):
  1. the shapes: BOTH draws' shapes for every class, drawn with one sampler: fresh69.py's PLAIN (3 a class) and GROUPED (3), which
     give w > d, and fresh69z.py's ONE_P (2), TEST_P (2), ONE_G (1) and TEST_G (1), which give w = d = 0.
  2. the seeds: classes(seed=6921), the shape sampler random.Random(6921), the order key b'R-69 v2 draw B 2027 r69bt'
     (fresh69.py: 69 and b'R-69 draw B 2027'; fresh69z.py: 6911 and b'R-69 draw Z 2027 R-11').
  3. the class filter: a row is kept when its OLD text (--memfn=no-walk-vector) reads d = 0 AND w = 0 (class `z`, the second
     population's) or w > d (class `wd`, the first population's, whose draw kept any d and w: its 2 rows with w = d = 2 have no
     class here). Any other reading (w = d > 0, w < d, unread) is dropped.
  4. the columns: fresh69z.py's twelve (`wt` read from the OLD text for EVERY row, both classes) and a thirteenth, `cls` (z|wd).
     The first eleven are fresh69.py's, in its order, so its check reads the file unchanged.
  5. the strata and the pick: one pool per (class, stratum), QUOTA below; fresh69.py's pick() rules in each pool (sha256 order, a
     third a frequency bucket, half by args, a stop set at most twice a pool) and fresh69z.py's half-and-half `wt` cap in the z
     pools only; a loop text at most once in the WHOLE list (both classes). table and five are 10 a class (nulls, never judged).
  6. the exclusions: fresh69z.py's lists (fresh69.py's plus the first draw `r69`) PLUS the second draw (named list `r69z`:
     r69zero_evidence/fresh69z.tsv at 4cf7165ee, its patterns compiled for loop texts and stop sets like every named list), and
     REFS gains r69zero=4cf7165ee (the second draw, its jobs, texts and reader) and r69zwhy=f364bdeba (r69zwhy's causes and
     listings, this lane's cut) for the catch-all.
  7. the output: fresh69b.tsv beside this file, ids b0000..; `check` re-reads every row's class and wt, runs fresh69.py's whole
     check on it, then plants the first draw's g0000 AND the second draw's z0000 and must catch each by pattern, loop text and stop
     set (CHECKB PASS).
  8. `smoke OUT` (the Mac, no exclusions, one candidate in 8 by its sha256): classify and pick only, written to OUT, never to fresh69b.tsv; it
     shows the code runs and what the classes hold. It is not the draw.
Env: PCREC (REQUIRED: O's pcrec, a build of c51bc6c0a27c; its sha256 is printed), REPO (default: this checkout), TMP."""
import collections, hashlib, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LANES = os.path.dirname(HERE)
os.environ.setdefault('TMP', '/var/tmp/pcrec-pcrec/scratch/r69bt')   # before fresh69z.py's setdefault, so fresh69.py reads it
if 'PCREC' not in os.environ:
    sys.exit('fresh69b: set PCREC to O\'s pcrec (a build of c51bc6c0a27c)')
sys.path.insert(0, os.path.join(LANES, 'r69zero_evidence'))
import fresh69z as Z          # noqa: E402  the frozen second draw (it imports the frozen first, fresh69.py, as Z.F)
F, L = Z.F, Z.L
from multiprocessing import Pool   # noqa: E402

FRESH69_SHA256 = 'fefa0eab3fd27b9ac476cfc03b1c532ef380981e1f5e9641283d1c5b71964a36'
FRESH69Z_SHA256 = '4df0a29e7879e7ddd71e9a17b53ca8ce8ac73066380b2214608b13b9432f1f32'
F.REFS['r69zero'] = '4cf7165ee'                                                 # DIFF 6
F.REFS['r69zwhy'] = 'f364bdeba'                                                 # DIFF 6
SEED, KEY = 6921, b'R-69 v2 draw B 2027 r69bt'                                  # DIFF 2
OUTF = HERE + '/fresh69b.tsv'                                                   # DIFF 7
CLS = ('wd', 'z')
QUOTA = dict(c1=30, c2=30, c3=30, c4=30, table=10, five=10)                     # DIFF 5: a class; 280 rows at most


def candidates(every=1):
    """DIFF 1: fresh69.py's corpus part, unchanged, then every class with BOTH draws' shapes from one sampler (seed: DIFF 2)"""
    C, seen_p = [], set()
    for sha, f in sorted((sh, pa) for sh, pa in F.tree(F.REFS['main'], 'tests') if pa.endswith('.rxt')):
        for l in F.blobs([sha])[sha].split(b'\n'):
            if l.startswith(b'pattern '):
                p = l[8:].rstrip(b'\r')
                if p not in seen_p:
                    seen_p.add(p)
                    C.append(('corpus', p))
    r = random.Random(SEED)
    for cl in F.classes(seed=SEED):
        for shapes in (r.sample(F.PLAIN, 3), r.sample(F.GROUPED, 3), r.sample(Z.ONE_P, 2), r.sample(Z.TEST_P, 2),
                       r.sample(Z.ONE_G, 1), r.sample(Z.TEST_G, 1)):
            for s in shapes:
                p = s.replace('%a', cl).encode('latin-1')
                if p not in seen_p:
                    seen_p.add(p)
                    C.append(('made', p))
    # the smoke's subset is by the pattern's sha256, not by position: a stride over the 12 shapes a class would pick a few shapes only
    return C if every == 1 else [c for c in C if hashlib.sha256(c[1]).digest()[0] % every == 0]


def cls_of(d, w):
    """DIFF 3: z when d = w = 0, wd when w > d, else None"""
    if not isinstance(d, int) or not isinstance(w, int):
        return None
    return 'z' if d == 0 and w == 0 else 'wd' if w > d else None


def classify(c):
    """fresh69.py's classify(), then DIFF 3 (the class) and DIFF 4 (wt, fresh69z.py's wt_of, for every row)"""
    r = F.classify(c)
    if not r:
        return None
    r['cls'] = cls_of(r['d'], r['w'])
    if not r['cls']:
        return None
    old = F.emit(r['p'], r['args'], 'no-walk-vector')
    r['wt'] = old and Z.wt_of(old)
    return r if r['wt'] else None


def pick(rows, sh):
    """DIFF 5: fresh69.py's pick() rules in each (class, stratum) pool, fresh69z.py's wt cap in the z pools; one loop text once"""
    for r in rows:
        f = sum(s for s, t in zip(sh, r['stop']) if t)
        r['share'] = 100 * f
        r['bucket'] = 'rare' if f < 0.02 else 'mid' if f <= 0.15 else 'common'
    rows.sort(key=lambda r: (hashlib.sha256(KEY + b'\t' + r['p'] + b'\t' + r['args'].encode('ascii')).hexdigest(), r['p']))
    out, used_loop = [], set()
    for k in CLS:
        for st, q in QUOTA.items():
            pool = [r for r in rows if r['stratum'] == st and r['cls'] == k]
            nstop, got = collections.Counter(), []
            h = (q + 1) // 2
            t = h if k == 'z' else q
            caps = [dict(b=(q + 2) // 3, a=h, t=t), dict(b=q, a=h, t=t), dict(b=q, a=q, t=q)]
            for cap in caps:
                for r in pool:
                    if len(got) >= q:
                        break
                    if r in got or r['loop'] in used_loop or nstop[r['stop']] >= 2:
                        continue
                    if (sum(x['bucket'] == r['bucket'] for x in got) >= cap['b'] or sum(x['args'] == r['args'] for x in got) >= cap['a']
                            or sum(x['wt'] == r['wt'] for x in got) >= cap['t']):
                        continue
                    got.append(r)
                    used_loop.add(r['loop'])
                    nstop[r['stop']] += 1
            out += got
    return out


_named_lists = F.named_lists   # fresh69z.py's (fresh69.py's plus `r69`)


def named_lists():
    """DIFF 6: fresh69z.py's lists plus the second draw"""
    N = _named_lists()
    N['r69z'] = F.col(F.show('r69zero', 'docs/dev/lanes/r69zero_evidence/fresh69z.tsv'), 3)
    return N


F.named_lists = named_lists   # seen() and main_check's lists read it through the module


def write(out, path):
    with open(path, 'w', encoding='latin-1') as f:
        for i, r in enumerate(out):
            f.write('b%04d\t%s\t%d\t%s\t%s\t%s\t%s\t%.2f\t%s\t%s\t%d\t%s\t%s\n' % (i, r['src'], r['cmps'], L.esc(r['p']), r['args'], r['stratum'],
                    r['bucket'], r['share'], r['d'], r['w'], r['bits'], r['wt'], r['cls']))
    for k in ('cls', 'stratum', 'args', 'bucket', 'src', 'bits', 'wt'):
        print(k, sorted(collections.Counter(r[k] for r in out).items()))
    print('cls x stratum', sorted(collections.Counter((r['cls'], r['stratum']) for r in out).items()))
    print('cls x stratum x wt', sorted(collections.Counter((r['cls'], r['stratum'], r['wt']) for r in out).items()))
    print('cls wd: (d, w)', sorted(collections.Counter((r['d'], r['w']) for r in out if r['cls'] == 'wd').items()))
    print('short pools:', [(k, st, q, n) for k in CLS for st, q in QUOTA.items()
                           for n in [sum(r['stratum'] == st and r['cls'] == k for r in out)] if n < q])
    print('picked', len(out))


def classify_all(C):
    with Pool(8) as q:
        return [r for r in q.map(classify, C, chunksize=8) if r]


def avail(R):
    return sorted(collections.Counter((r['cls'], r['stratum'], r['wt']) for r in R).items())


def main_list():
    N, allpats, K, oldT = F.seen()
    seenT = set(oldT).union(*(t for t, _ in K.values()))
    seenS = set().union(*(s for _, s in K.values()))
    C = [(s, p) for s, p in candidates() if p not in allpats]
    print('seen strings', len(allpats), 'seen loop texts', len(seenT), 'seen stop sets', len(seenS), 'candidates', len(C), flush=True)
    R = classify_all(C)
    n0 = len(R)
    R = [r for r in R if r['loop'] not in seenT and r['stop'] not in seenS]
    print('z or wd with one byte walk', n0, 'new loop text and new stop set', len(R), flush=True)
    print('available', avail(R))
    write(pick(R, F.shares()), OUTF)
    return 0


def main_smoke(path):
    C = candidates(every=8)
    R = classify_all(C)
    print('SMOKE (no exclusions, one candidate in 8 by sha256; not the draw): candidates', len(C), 'z or wd with one byte walk', len(R))
    print('available', avail(R))
    write(pick(R, F.shares()), path)
    return 0


def main_check():
    """DIFF 7: the class re-read, fresh69.py's main_check() on fresh69b.tsv (it reads HERE/fresh69.tsv by name, so it is pointed
    here and the file renamed for its run), then the two plants"""
    rows = [l.rstrip('\n').split('\t') for l in open(OUTF, encoding='latin-1')]
    bad = 0
    for r in rows:
        old = F.emit(L.unesc(r[3]), r[4], 'no-walk-vector')
        w, wv = L.walk(old), F.window_w(old)
        k = w and cls_of(w['d'], wv)
        if not w or k != r[12] or str(w['d']) != r[8] or str(wv) != r[9] or Z.wt_of(old) != r[11]:
            print('CLASS MISMATCH', r[0], r[3], 'd', w and w['d'], 'w', wv, 'cls', k, 'wt', Z.wt_of(old), 'listed', r[8], r[9], r[12], r[11])
            bad += 1
    print('class re-read: %d rows, %d not their listed class (z: d = w = 0; wd: w > d), d, w or wt' % (len(rows), bad))
    memo, seen0 = [], F.seen
    F.seen = lambda: memo[0] if memo else memo.append(seen0()) or memo[0]   # computed once, read again by the plants below
    here, F.HERE = F.HERE, HERE
    os.replace(OUTF, HERE + '/fresh69.tsv')      # main_check opens HERE/fresh69.tsv; the file is renamed back below
    try:
        rc = F.main_check()
    finally:
        os.replace(HERE + '/fresh69.tsv', OUTF)
        F.HERE, F.seen = here, seen0
    N, allpats, K, oldT = memo[0]
    stops = set().union(*(s for _, s in K.values()))
    for ref, path in (('r69job', 'docs/dev/lanes/r69list_evidence/fresh69.tsv'), ('r69zero', 'docs/dev/lanes/r69zero_evidence/fresh69z.tsv')):
        first = F.show_text(ref, path).split('\n', 1)[0].split('\t')
        x = L.unesc(first[3])
        _, xt, xs = F.known_loops_of(x)
        for what, ok in (('pattern', x in allpats), ('loop text', bool(xt) and xt <= F.seenT_all(K, oldT)), ('stop set', bool(xs) and xs <= stops)):
            print('plant: %s\'s %s put into this list is caught by %s: %s' % (path.rsplit('/', 1)[1], first[0], what, 'CAUGHT' if ok else 'MISSED'))
            bad += not ok
    print('CHECKB', 'PASS' if not rc and not bad else 'FAIL')
    return 1 if rc or bad else 0


if __name__ == '__main__':
    hs = {n: hashlib.sha256(open(m.__file__, 'rb').read()).hexdigest() for n, m in (('fresh69.py', F), ('fresh69z.py', Z))}
    print('fresh69b: PCREC %s sha256 %s; %s' % (os.environ['PCREC'], hashlib.sha256(open(os.environ['PCREC'], 'rb').read()).hexdigest(),
          '; '.join('%s sha256 %s' % kv for kv in hs.items())))
    if hs != {'fresh69.py': FRESH69_SHA256, 'fresh69z.py': FRESH69Z_SHA256}:
        print('fresh69b: a frozen draw script is NOT the frozen one')
        sys.exit(4)
    os.makedirs(os.environ['TMP'], exist_ok=True)
    if sys.argv[1] == 'smoke':
        sys.exit(main_smoke(sys.argv[2]))
    if not F.scratch_counts():
        sys.exit(3)
    sys.exit(main_check() if sys.argv[1] == 'check' else main_list())
