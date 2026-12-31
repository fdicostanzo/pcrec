"""r70 movers: every (corpus pattern, arm) whose default text differs from `--memfn=no-walk-rotated`, the R-70
movers, listed by arm.  python3 -I movers.py PCREC ROOT OUT.tsv [JOBS [ARM,ARM..]]
Arms: byte, utf8, nocap byte, nocap utf8, -i byte, -i utf8 (the per-arm census of r70_report.md), and (r444 TIMING-1)
nocap -i byte, nocap -i utf8: the groups-off x -i arms the first census left out. ARM,ARM.. runs only those arms (the
r70fix lane ran `ncicbyte,ncicutf8` and appended its rows to the first six arms' file); the corpus is
emit_sweep's distinct corpus patterns (enumerate_corpus + distinct_patterns), the c-default stream.
Columns: id (J + sha256 of `arm TAB pattern`, 10 hex), arm, set, enc, icase, pattern_esc (units.tsv's own five columns
after id and arm, so jumpsall.sh / answers.sh read it with the arm column cut)."""
import hashlib, os, sys
from concurrent.futures import ThreadPoolExecutor

ARMS = [('byte', 'def', 'byte', 0), ('utf8', 'def', 'utf8', 0), ('ncbyte', 'nocap', 'byte', 0),
        ('ncutf8', 'nocap', 'utf8', 0), ('icbyte', 'def', 'byte', 1), ('icutf8', 'def', 'utf8', 1),
        ('ncicbyte', 'nocap', 'byte', 1), ('ncicutf8', 'nocap', 'utf8', 1)]


def flags(st, enc, ic):
    return (['--no-captures'] if st == 'nocap' else []) + (['-e', 'utf8'] if enc == 'utf8' else []) + (['-i'] if ic else [])


def main(pcrec, root, out, jobs=8, only=None):
    arms = [a for a in ARMS if not only or a[0] in only.split(',')]
    assert arms and (not only or len(arms) == len(only.split(','))), 'unknown arm in %r' % only
    sys.path.insert(0, os.path.join(root, 'scripts'))
    import emit_sweep as es
    pats = es.distinct_patterns(es.enumerate_corpus(pcrec, root, 60), 1)

    def one(job):
        arm, st, enc, ic, p = job
        f = flags(st, enc, ic)
        a = es.compile_stream_c(pcrec, p, 60, engine=None, extra=f)
        b = es.compile_stream_c(pcrec, p, 60, engine=None, extra=f + ['--memfn=no-walk-rotated'])
        return job if (a[0] and b[0] and a[1] != b[1]) else None

    work = [(a, st, enc, ic, p) for a, st, enc, ic in arms for p in pats]
    with ThreadPoolExecutor(jobs) as ex:
        hits = [h for h in ex.map(one, work) if h]
    with open(out, 'w') as fo:
        fo.write('id\tarm\tset\tenc\ticase\tpattern_esc\n')
        for arm, st, enc, ic, p in hits:
            pb = p if isinstance(p, bytes) else p.encode('latin-1')
            rid = 'M' + hashlib.sha256(arm.encode() + b'\t' + pb).hexdigest()[:10]
            fo.write('%s\t%s\t%s\t%s\t%d\t%s\n' % (rid, arm, st, enc, ic, pb.decode('latin-1').encode('unicode_escape').decode('latin-1')))
    n = {}
    for h in hits:
        n[h[0]] = n.get(h[0], 0) + 1
    print('movers: %d patterns, %d (pattern, arm) rows: %s -> %s sha256 %s' % (
        len(pats), len(hits), ' '.join('%s=%d' % (a[0], n.get(a[0], 0)) for a in arms), out,
        hashlib.sha256(open(out, 'rb').read()).hexdigest()))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], *(int(x) for x in sys.argv[4:5]), *sys.argv[5:6])
