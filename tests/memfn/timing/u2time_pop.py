"""u2time: writes the committed population u2time_pop.tsv (u2time_rule.md "Population"). Run once, on any box (text only).
  python3 -I tests/memfn/timing/u2time_pop.py PCREC OUT.tsv
PCREC is the U2 tip's build/pcrec. Rows: id, src, args, band, form, d, walks, pattern_esc.
  corpus   the c-default byte movers of r64u2_evidence/sweep_tip/default.movers (distinct patterns; argv as emit_sweep's c-default)
  corpus8  the same at `-e utf8` (utf8.movers)
  named    R-64's six and main's eight (9 distinct), --no-captures
  new      a generated list: classes of every written-compare band x window shapes (one-position, near-miss), --no-captures,
           not in findwhy's 143 (r64cut a1_census.tsv), loopmend's 150 (lane/loopmend sel.tsv) or the corpus; the first
           NPER of each (band, shape) by sha256 of the pattern. Kept only where OLD's text and NEW's differ (a walk site).
The bench patterns are not here: the job reads pcrec-bench (read-only) on its box, u2time_bundle.py."""
import ast, hashlib, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u2time_lib as L

ROOT = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../..')
EV = ROOT + '/docs/dev/lanes/r64u2_evidence/sweep_tip'
NPER = 6
NAMED = [r'\d{8}', r'\b(\w\w)\b', r'([.!?])\s', r'([[:upper:]]{2})\b', r'\b(\d{4})\b', r'[A-Za-z0-9]',   # R-64's six
         r'\d{16}', r'([^a-z ])', r'[aeiou0-9_]{2}[A-Z]']                                             # main's eight, the rest
CLASSES = ['[#]', '[q]', '[%]', '[xy]', '[#@]', '[a-f]', '[0-9]', '[<>]', '[;:]', '[a-cx]', '[0-9_]', '[ab0-9]', '[.!?]',
           '[a-z0]', '[(){}]', '[A-Fa-f]', '[0-9a-f]', '[A-Z_]', '[$%&]', '[aeiou]', '[0-9A-Fa-f]', '[a-zA-Z_]', '[+*/=-]',
           '[aeiouy]', '[A-Za-z0-9]', '[\\[\\]{}()]', '[a-z0-9_.-]', '[0-9A-Za-z_]', '[aeiouAEIOU]', '[bcdfg]', '[aeiou0-9]',
           '[.,;:!?]', '[bcdfghjk]', '[a-ex-z0-4]', '[\\x00-\\x08\\x7f]', '[!#$%&*+/=?^]', '[a-ce-gi-km-o]', '[0-2a-cA-C_]',
           '[\\]\\[(){}<>]', '[aceg-ikmoqsuwy]', '[\\da-f:]', '[@%#&*^~|]', '[AEIOUaeiou0-9_]', '[b-df-hj-np-tv-z]',
           '[\\x00-/]', '[\\x80-\\xff]', '[~-\\xff]', '[\\x00-\\x1f]', '[{-\\xff]', '[a-ce-gi-km-oq-s]',
           '[02468aceAEIOU_]', '[\\x01\\x03\\x05\\x07\\x09\\x0b]', '[ac-eg-ik-mo-qs-u]']
SHAPES = {'one': ['%s', '(?:%s)'], 'near': ['%s[0-9]{2}', '%s[A-Z][a-z]', '%s{3}', '%sx[0-9]', '%s(?=[0-9])']}


def movers(f):
    out = []
    for l in open(f, encoding='utf-8'):
        if l.startswith('#'):
            continue
        k = l.rstrip('\n').split('\t')[2]
        for tag in (':pattern:', ':pattern-esc:'):
            if tag in k:
                p = ast.literal_eval(k.split(tag, 1)[1])
                if p not in out:
                    out.append(p)
                break
    return out


def known():
    s = set()
    for l in list(open(ROOT + '/docs/dev/lanes/r64cut_evidence/a1_census.tsv', encoding='latin-1'))[1:]:
        s.add(L.unesc(l.rstrip('\n').split('\t')[-1]))
    r = subprocess.run(['git', '-C', ROOT, 'show', 'origin/lane/loopmend:docs/dev/lanes/loopmend_evidence/sel.tsv'],
                       capture_output=True)
    for l in r.stdout.decode('latin-1').splitlines()[1:]:
        s.add(L.unesc(l.split('\t')[-1]))
    return s, len(r.stdout) > 0


def probe(P, T, a, pat):
    """(old text, new text, band-text walk) or None where pcrec refuses"""
    o, n, b = T + '/o/x.c', T + '/n/x.c', T + '/b/x.c'
    if L.compile_c(P, a, pat, o, ['--memfn=no-walk-vector'])[0] or L.compile_c(P, a, pat, n)[0] \
            or L.compile_c(P, a, pat, b, ['--memfn=no-walk-vector', '--memfn=no-byte-table'])[0]:
        return None
    return open(o, encoding='latin-1').read(), open(n, encoding='latin-1').read(), L.walk(open(b, encoding='latin-1').read())


def main():
    P, OUT = sys.argv[1], sys.argv[2]
    T = tempfile.mkdtemp(prefix='u2pop.', dir=os.environ.get('TMPDIR'))
    for x in 'onb':
        os.makedirs(T + '/' + x)
    rows, seen = [], set()

    def add(src, a, pat, need_move):
        r = probe(P, T, a, pat)
        if r is None:
            return 'refused'
        old, new, bw = r
        if need_move and old == new:
            return 'same'
        w = L.walk(old)
        rows.append(dict(id='%s%04d' % (src[0] + ('8' if src == 'corpus8' else ''), len(rows)), src=src, args=a,
                         band=L.band(bw['cmps']) if bw else '?', form=w['form'] if w else '-', d=str(w['d']) if w else '-',
                         walks=str(w['n']) if w else '0', moved='y' if old != new else 'n', pat=L.esc(pat)))
        seen.add(pat)
        return 'ok'
    cnt = {}
    for src, f, a in (('corpus', 'default.movers', '-'), ('corpus8', 'utf8.movers', '-e utf8')):
        for p in movers(EV + '/' + f):
            k = add(src, a, p, False)
            cnt[src, k] = cnt.get((src, k), 0) + 1
    for p in NAMED:
        k = add('named', '--no-captures', p.encode(), False)
        cnt['named', k] = cnt.get(('named', k), 0) + 1
    ex, lm = known()
    if not lm:
        sys.exit('u2time_pop: lane/loopmend sel.tsv is not readable: the exclusion is not complete')
    pool = {}
    for c in CLASSES:
        for sh, fs in SHAPES.items():
            for f in fs:
                p = (f % c).encode()
                if p in ex or p in seen:
                    continue
                r = probe(P, T, '--no-captures', p)
                if r is None or r[0] == r[1] or not r[2]:
                    continue
                pool.setdefault((L.band(r[2]['cmps']), sh), []).append(p)
    for k in sorted(pool):
        for p in sorted(pool[k], key=lambda x: hashlib.sha256(x).hexdigest())[:NPER]:
            add('new', '--no-captures', p, True)
            cnt['new', k] = cnt.get(('new', k), 0) + 1
    with open(OUT, 'w', encoding='latin-1') as o:
        o.write('id\tsrc\targs\tband\tform\td\twalks\tmoved\tpattern_esc\n')
        for r in rows:
            o.write('\t'.join(r[x] for x in
                              ('id', 'src', 'args', 'band', 'form', 'd', 'walks', 'moved', 'pat')) + '\n')
    for k in sorted(cnt, key=str):
        print('u2time_pop', *k, cnt[k])
    print('u2time_pop COMPLETE rows %d' % len(rows))


if __name__ == '__main__':
    main()
