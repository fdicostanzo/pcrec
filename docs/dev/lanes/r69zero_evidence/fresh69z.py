"""python3 -I fresh69z.py list|check|smoke OUT: R-69's SECOND population, the w = d = 0 class (main's ruling R-11 item 2; lane r69zero).
A SMALL DERIVED SCRIPT: it imports r69list's FROZEN fresh69.py (sha256 fefa0eab..., beside it in ../r69list_evidence/) and changes ONLY
what this population needs; everything else (the exclusion lists, the loop and stop-set reading, classify(), the frequency buckets,
the scratch STOP) is fresh69.py's own code, called, not copied. The diff, item by item (each is marked `# DIFF n` below):
  1. the shapes: ONE-POSITION shapes only (fresh69.py's PLAIN and GROUPED all have two positions or more, so they can never give
     w = d = 0; r69shape_report.md). Two kinds: `one`, whose window test is the text `(1)` (the stop byte IS the match), and `test`,
     a real test of the bytes beside the stop (a word boundary, `$`, a look-around) that still reads no byte AFTER the window start
     beyond its own guard, so the bound stays `c < n` (w = 0).
  2. the seeds: classes(seed=6911) (fresh69.py: 69), the shape sampler random.Random(6911), the order key
     b'R-69 draw Z 2027 R-11' (fresh69.py: b'R-69 draw B 2027').
  3. the class filter: a row is kept only when its OLD text (--memfn=no-walk-vector) reads d = 0 AND w = 0 (fresh69.py keeps any d, w).
  4. a twelfth column `wt` (one|test), read from the OLD text at draw time: `one` when the loop's window test is `if (1) {`.
  5. the pick: fresh69.py's pick() with one more cap, half a stratum `one` and half `test` where both exist (strict and second
     rounds; the relaxed round fills from either).
  6. the exclusions: fresh69.py's lists PLUS the first draw (named list `r69`: r69list_evidence/fresh69.tsv at c587adfb4, its
     patterns compiled for loop texts and stop sets like every named list), and REFS gains r69job=c587adfb4 (the first draw, the
     r69job and r69shape evidence, c67losers.tsv) for the catch-all.
  7. the output: fresh69z.tsv beside this file, ids z0000.. (fresh69.py: g0000..); `check` re-reads it and also re-reads d, w, wt.
  8. `smoke OUT` (the Mac, no exclusions): candidates, classify and pick only, written to OUT, never to fresh69z.tsv; it shows what
     the class holds. It is not the draw.
Env: PCREC (REQUIRED: O's pcrec, a build of c51bc6c0a27c; its sha256 is printed), REPO (default: this checkout), TMP."""
import collections, hashlib, os, random, re, sys
import multiprocessing
multiprocessing.set_start_method('fork', force=True)   # the Mac's default is spawn, which re-runs this file

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('TMP', '/var/tmp/pcrec-pcrec/scratch/r69zero')
if 'PCREC' not in os.environ:
    sys.exit('fresh69z: set PCREC to O\'s pcrec (a build of c51bc6c0a27c)')
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'r69list_evidence'))
import fresh69 as F          # noqa: E402  the frozen first draw's code
from multiprocessing import Pool   # noqa: E402
L = F.L

FRESH69_SHA256 = 'fefa0eab3fd27b9ac476cfc03b1c532ef380981e1f5e9641283d1c5b71964a36'
F.REFS['r69job'] = 'c587adfb4'                                                  # DIFF 6
SEED, KEY = 6911, b'R-69 draw Z 2027 R-11'                                      # DIFF 2
OUTF = HERE + '/fresh69z.tsv'                                                   # DIFF 7

# DIFF 1: one-position shapes; %a is the class, the other letters are fixed. Each was read on O's text (the Mac, r69zero):
# d = 0 and w = 0 for a two-sided class; a shape that gives another w for some class is dropped by the filter (DIFF 3).
ONE_P = ['%a', '(?:%a)', '%a+?', '%a|Q', '(?i)%a', '%a{1}', '%a(?=)', '(?:%a|%a)', '%a(?<!y)', '(?U)%a+', '(?s)%a|\\n']
TEST_P = ['%a\\b', '\\b%a', '(?m)%a$', '%a(?!x)', '%a(?![0-9])', '(?<![a-z])%a', '\\B%a', '%a(?!\\w)', '(?<!\\d)%a']
ONE_G = ['(%a)', '(%a)|Q', '((?:%a))', '(%a)+?']
TEST_G = ['(%a)\\b', '\\b(%a)', '(?m)(%a)$', '(%a)(?![A-Z])']


def candidates():
    """fresh69.py's candidates() with the shapes of DIFF 1 and the seed of DIFF 2 (the corpus part is its own, unchanged)"""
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
        for shapes in (r.sample(ONE_P, 2), r.sample(TEST_P, 2), r.sample(ONE_G, 1), r.sample(TEST_G, 1)):
            for s in shapes:
                p = s.replace('%a', cl).encode('latin-1')
                if p not in seen_p:
                    seen_p.add(p)
                    C.append(('made', p))
    return C


def wt_of(old):
    """DIFF 4: `one` when the first byte loop's window test is the text (1), else `test`"""
    ms = sorted((m for rx in (F.CMPLOOP, F.TABLOOP) for m in rx.finditer(old)), key=lambda m: m.start())
    return None if not ms else 'one' if ms[0]['rest'].split(') {', 1)[0].endswith('if (1') else 'test'


def classify(c):
    """fresh69.py's classify(), then DIFF 3 (d = w = 0 only) and DIFF 4 (wt)"""
    r = F.classify(c)
    if not r or r['d'] != 0 or r['w'] != 0:
        return None
    old = F.emit(r['p'], r['args'], 'no-walk-vector')
    r['wt'] = old and wt_of(old)
    return r if r['wt'] else None


def pick(rows, sh):
    """fresh69.py's pick() (sha256 order; a third of a stratum a frequency bucket, half by args, a stop set at most twice, a loop
    text once) with DIFF 5: at most half a stratum of one wt in the strict and second rounds"""
    for r in rows:
        f = sum(s for s, t in zip(sh, r['stop']) if t)
        r['share'] = 100 * f
        r['bucket'] = 'rare' if f < 0.02 else 'mid' if f <= 0.15 else 'common'
    rows.sort(key=lambda r: (hashlib.sha256(KEY + b'\t' + r['p'] + b'\t' + r['args'].encode('ascii')).hexdigest(), r['p']))
    out, used_loop = [], set()
    for st, q in F.QUOTA.items():
        pool = [r for r in rows if r['stratum'] == st]
        nstop, got = collections.Counter(), []
        h = (q + 1) // 2
        caps = [dict(b=(q + 2) // 3, a=h, t=h), dict(b=q, a=h, t=h), dict(b=q, a=q, t=q)]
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


_named_lists = F.named_lists


def named_lists():
    """DIFF 6: fresh69.py's lists plus the first draw"""
    N = _named_lists()
    N['r69'] = F.col(F.show('r69job', 'docs/dev/lanes/r69list_evidence/fresh69.tsv'), 3)
    return N


F.named_lists = named_lists   # seen() and main_check's lists read it through the module


def write(out, path):
    with open(path, 'w', encoding='latin-1') as f:
        for i, r in enumerate(out):
            f.write('z%04d\t%s\t%d\t%s\t%s\t%s\t%s\t%.2f\t%s\t%s\t%d\t%s\n' % (i, r['src'], r['cmps'], L.esc(r['p']), r['args'], r['stratum'],
                    r['bucket'], r['share'], r['d'], r['w'], r['bits'], r['wt']))
    for k in ('stratum', 'args', 'bucket', 'src', 'bits', 'wt'):
        print(k, sorted(collections.Counter(r[k] for r in out).items()))
    print('stratum x wt', sorted(collections.Counter((r['stratum'], r['wt']) for r in out).items()))
    print('short strata:', [(st, q, sum(r['stratum'] == st for r in out)) for st, q in F.QUOTA.items() if sum(r['stratum'] == st for r in out) < q])
    print('picked', len(out))


def classify_all(C):
    with Pool(8) as q:
        return [r for r in q.map(classify, C, chunksize=8) if r]


def main_list():
    N, allpats, K, oldT = F.seen()
    seenT = set(oldT).union(*(t for t, _ in K.values()))
    seenS = set().union(*(s for _, s in K.values()))
    C = [(s, p) for s, p in candidates() if p not in allpats]
    print('seen strings', len(allpats), 'seen loop texts', len(seenT), 'seen stop sets', len(seenS), 'candidates', len(C), flush=True)
    R = classify_all(C)
    n0 = len(R)
    R = [r for r in R if r['loop'] not in seenT and r['stop'] not in seenS]
    print('w = d = 0 with one byte walk', n0, 'new loop text and new stop set', len(R), flush=True)
    print('available', sorted(collections.Counter((r['stratum'], r['wt']) for r in R).items()))
    write(pick(R, F.shares()), OUTF)
    return 0


def main_smoke(path):
    C = candidates()
    R = classify_all(C)
    print('SMOKE (no exclusions; not the draw): candidates', len(C), 'w = d = 0 with one byte walk', len(R))
    print('available', sorted(collections.Counter((r['stratum'], r['wt']) for r in R).items()))
    write(pick(R, F.shares()), path)
    return 0


def main_check():
    """fresh69.py's main_check() on fresh69z.tsv (it reads HERE/fresh69.tsv by name, so it is pointed here), then DIFF 7's re-read"""
    rows = [l.rstrip('\n').split('\t') for l in open(OUTF, encoding='latin-1')]
    bad = 0
    for r in rows:
        old = F.emit(L.unesc(r[3]), r[4], 'no-walk-vector')
        w, wv = L.walk(old), F.window_w(old)
        if not w or w['d'] != 0 or wv != 0 or r[8] != '0' or r[9] != '0' or wt_of(old) != r[11]:
            print('CLASS MISMATCH', r[0], r[3], 'd', w and w['d'], 'w', wv, 'wt', wt_of(old), 'listed', r[8], r[9], r[11])
            bad += 1
    print('class re-read: %d rows, %d not w = d = 0 or not their listed wt' % (len(rows), bad))
    memo, seen0 = [], F.seen
    F.seen = lambda: memo[0] if memo else memo.append(seen0()) or memo[0]   # computed once, read again by the plant below
    here, F.HERE = F.HERE, HERE
    os.replace(OUTF, HERE + '/fresh69.tsv')      # main_check opens HERE/fresh69.tsv; the file is renamed back below
    try:
        rc = F.main_check()
    finally:
        os.replace(HERE + '/fresh69.tsv', OUTF)
        F.HERE, F.seen = here, seen0
    # DIFF 6's control: one row of the FIRST draw (fresh69.tsv's g0000), put into this list, is caught by all three comparisons
    N, allpats, K, oldT = memo[0]
    x = L.unesc(F.show_text('r69job', 'docs/dev/lanes/r69list_evidence/fresh69.tsv').split('\n', 1)[0].split('\t')[3])
    _, xt, xs = F.known_loops_of(x)
    stops = set().union(*(s for _, s in K.values()))
    for what, ok in (('pattern', x in allpats), ('loop text', bool(xt) and xt <= F.seenT_all(K, oldT)), ('stop set', bool(xs) and xs <= stops)):
        print('plant: the first draw\'s g0000 put into this list is caught by %s: %s' % (what, 'CAUGHT' if ok else 'MISSED'))
        bad += not ok
    print('CHECKZ', 'PASS' if not rc and not bad else 'FAIL')
    return 1 if rc or bad else 0


if __name__ == '__main__':
    print('fresh69z: PCREC %s sha256 %s; fresh69.py sha256 %s (%s)' % (
        os.environ['PCREC'], hashlib.sha256(open(os.environ['PCREC'], 'rb').read()).hexdigest(),
        hashlib.sha256(open(F.__file__, 'rb').read()).hexdigest(),
        'the frozen one' if hashlib.sha256(open(F.__file__, 'rb').read()).hexdigest() == FRESH69_SHA256 else 'NOT THE FROZEN ONE'))
    if hashlib.sha256(open(F.__file__, 'rb').read()).hexdigest() != FRESH69_SHA256:
        sys.exit(4)
    os.makedirs(os.environ['TMP'], exist_ok=True)
    if sys.argv[1] == 'smoke':
        sys.exit(main_smoke(sys.argv[2]))
    if not F.scratch_counts():
        sys.exit(3)
    sys.exit(main_check() if sys.argv[1] == 'check' else main_list())
