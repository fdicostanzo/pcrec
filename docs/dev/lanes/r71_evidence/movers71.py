"""r71 movers71: the LEVER's movers by arm, checked against R-70's (R-71 brief: "the lever's movers must equal exactly
R-70's rotated population, with the same patterns").  python3 -I movers71.py PCREC ROOT OUT.tsv [JOBS]
For every arm of R-70's movers.py (all eight: byte, utf8, groups off byte/utf8, -i byte/utf8, groups off -i byte/utf8) and
every distinct corpus pattern (emit_sweep's enumerate_corpus + distinct_patterns, the c-default stream, as R-70), the
DEFAULT text is compiled against `--memfn=walk-rotated`; a mover is a pair both compile and whose texts differ. For each
mover it also checks (the census rule): the lever's text holds the exp1 line exactly once, and written back plain it equals
the default byte for byte; and the deny `--memfn=no-walk-rotated` equals the default. OUT.tsv is movers.tsv's own format
(ids computed by R-70's rule, so the same (arm, pattern) gets the same id). Prints the per-arm counts, the set comparison
with r70_evidence/movers.tsv, and the census/deny failures."""
import csv, hashlib, importlib.util, os, re, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('mv70', os.path.join(HERE, '..', 'r70_evidence', 'movers.py'))
MV = importlib.util.module_from_spec(_s); _s.loader.exec_module(MV)
ROT = re.compile(r'^( *)if \(__builtin_expect\((.*), 1\)\) do ([A-Za-z_]\w*)\+\+; while \(\2\);$', re.M)


def main(pcrec, root, out, jobs=6):
    sys.path.insert(0, os.path.join(root, 'scripts'))
    import emit_sweep as es
    pats = es.distinct_patterns(es.enumerate_corpus(pcrec, root, 60), 1)

    def one(job):
        arm, st, enc, ic, p = job
        f = MV.flags(st, enc, ic)
        a = es.compile_stream_c(pcrec, p, 60, engine=None, extra=f)
        b = es.compile_stream_c(pcrec, p, 60, engine=None, extra=f + ['--memfn=walk-rotated'])
        if not (a[0] and b[0] and a[1] != b[1]):
            return None
        ta = a[1].decode('latin-1') if isinstance(a[1], bytes) else a[1]
        tb = b[1].decode('latin-1') if isinstance(b[1], bytes) else b[1]
        d = es.compile_stream_c(pcrec, p, 60, engine=None, extra=f + ['--memfn=no-walk-rotated'])
        bad = []
        if len(ROT.findall(tb)) != 1: bad.append('rot=%d' % len(ROT.findall(tb)))
        if ROT.sub(r'\1while (\2) \3++;', tb) != ta: bad.append('writeback!=default')
        if not d[0] or d[1] != a[1]: bad.append('deny!=default')
        return job, bad

    work = [(a, st, enc, ic, p) for a, st, enc, ic in MV.ARMS for p in pats]
    with ThreadPoolExecutor(jobs) as ex:
        hits = [h for h in ex.map(one, work) if h]
    rows = []
    with open(out, 'w') as fo:
        fo.write('id\tarm\tset\tenc\ticase\tpattern_esc\n')
        for (arm, st, enc, ic, p), _ in hits:
            pb = p if isinstance(p, bytes) else p.encode('latin-1')
            rid = 'M' + hashlib.sha256(arm.encode() + b'\t' + pb).hexdigest()[:10]
            r = (rid, arm, st, enc, str(ic), pb.decode('latin-1').encode('unicode_escape').decode('latin-1'))
            rows.append(r); fo.write('\t'.join(r) + '\n')
    n = {}
    for (h, _) in hits: n[h[0]] = n.get(h[0], 0) + 1
    print('movers71: %d patterns, %d (pattern, arm) rows: %s -> %s sha256 %s' % (
        len(pats), len(hits), ' '.join('%s=%d' % (a[0], n.get(a[0], 0)) for a in MV.ARMS), out,
        hashlib.sha256(open(out, 'rb').read()).hexdigest()))
    bad = [(h, b) for h, b in hits if b]
    print('movers71: census failures %d%s' % (len(bad), ''.join('\n  %s %r %s' % (h[0], h[4], ' '.join(b)) for h, b in bad[:20])))
    r70 = list(csv.DictReader(open(os.path.join(HERE, '..', 'r70_evidence', 'movers.tsv'), encoding='latin-1'), delimiter='\t', quoting=3))
    A = {(r['arm'], r['pattern_esc']) for r in r70}; B = {(r[1], r[5]) for r in rows}
    ida = {r['id'] for r in r70}; idb = {r[0] for r in rows}
    print('movers71: vs R-70 movers.tsv (%d rows): same %d, only R-70 %d, only lever %d; ids equal %s' % (
        len(A), len(A & B), len(A - B), len(B - A), ida == idb))
    for x in sorted(A - B)[:10]: print('  only R-70: %s %s' % x)
    for x in sorted(B - A)[:10]: print('  only lever: %s %s' % x)
    return 0 if (A == B and not bad) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3], *(int(x) for x in sys.argv[4:5])))
