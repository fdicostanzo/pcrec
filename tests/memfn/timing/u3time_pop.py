"""u3time: writes the population (u3time_rule.md "Population"), new patterns only.
  PCREC=build/pcrec python3 -I -B u3time_pop.py OUT.tsv
Stop-set CLASSES the walk's levels split on (walk_vector.md §4.2): eq3 (three scattered bytes: w16 and w32 EQ-OR), eq4 and eq6
(past EQ-OR: w16 ranges or w32 truffle), r1..r4 (one to four ranges, w16's range form), r5 (R_MAX + 1: w16 declines), dense
(over 128 members) and high (members in 128..255). SHAPES: one-position windows `C`, `(?:C)`; near-miss windows `C[0-9]{2}`,
`C[A-Z][a-z]`, `C{3}`, `Cx[0-9]`, `C(?=[0-9])`; d > 0 `[a-z]{2}C`. Per (class, shape) the candidates are 16 seeded sets; a
candidate is KEPT where the default artifact's walk tests exactly C's bytes (the window search may walk another position:
then the row is not a row of this class), and the first 6 kept by sha256 of the pattern are the rows. A pattern in
u2time_pop.tsv or anywhere in the .rxt corpus (as text) is not taken. Then R-64's six and main's eight (u2time_pop.tsv's 9
`named` rows, class `named`), which the design names (§7.2). Prints the counts; the TSV is u2time_lib.read_pop's
shape: id src args band form d walks moved pattern_esc (src `new`, class and shape in `args`-free columns `cls`, `shape`)."""
import glob, hashlib, os, random, subprocess, sys
E = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(E + '/../../..'); sys.path.insert(0, E)
import u2time_lib as L
P = os.environ.get('PCREC', ROOT + '/build/pcrec')
SHAPES = (('one', '%s'), ('one-nc', '(?:%s)'), ('near-dd', '%s[0-9]{2}'), ('near-Aa', '%s[A-Z][a-z]'), ('near-rep', '%s{3}'),
          ('near-x', '%sx[0-9]'), ('near-la', '%s(?=[0-9])'), ('d2', '[a-z]{2}%s'))
PUNCT = [b for b in b'!"#$%&\'*+,-./:;<=>?@[\\]^_`{|}~']


def cls_sets(c, rnd):
    """one seeded candidate set of class c: (bytes set, the class's text in a pattern)"""
    def esc(b):
        return '\\x%02x' % b
    def rng(a, z):
        return esc(a) + '-' + esc(z)
    if c in ('eq3', 'eq4', 'eq6'):
        k = int(c[2]); s = sorted(rnd.sample(PUNCT + list(b'QJZXqjzx'), k))
        return set(s), '[' + ''.join(esc(b) for b in s) + ']'
    if c[0] == 'r':
        k = int(c[1]); lo = rnd.choice((33, 40, 48, 65, 97)); s = set(); parts = []
        for _ in range(k):
            w = rnd.randint(3, 5); a = lo; z = min(a + w - 1, 126); s |= set(range(a, z + 1)); parts.append(rng(a, z)); lo = z + rnd.randint(3, 6)
            if lo > 120:
                break
        return (s, '[' + ''.join(parts) + ']') if len(parts) == k else (None, None)
    if c == 'dense':
        out = set(rnd.sample(range(32, 127), rnd.randint(4, 12))) | {10}
        return set(range(256)) - out, '[^' + ''.join(esc(b) for b in sorted(out)) + ']'
    if c == 'high':
        a = rnd.randint(128, 200); z = a + rnd.randint(3, 20); b = rnd.randint(z + 4, 250)
        return set(range(a, z + 1)) | {b}, '[' + rng(a, z) + esc(b) + ']'
    raise ValueError(c)


CLASSES = ('eq3', 'eq4', 'eq6', 'r1', 'r2', 'r3', 'r4', 'r5', 'dense', 'high')


def taken():
    t = {L.unesc(r['pattern_esc']) for r in L.read_pop(E + '/u2time_pop.tsv')}
    corpus = b''.join(open(f, 'rb').read() for f in glob.glob(ROOT + '/tests/**/*.rxt', recursive=True))
    return t, corpus


def main():
    out = sys.argv[1]; T, corpus = taken(); tmp = os.environ.get('TMPDIR', '/var/tmp') + '/u3pop.%d.c' % os.getpid()
    rows = []; n = 0
    for c in CLASSES:
        for sh, fmt in SHAPES:
            rnd = random.Random('u3time %s %s' % (c, sh)); kept = []
            for _ in range(16):
                s, txt = cls_sets(c, rnd)
                if s is None:
                    continue
                pat = (fmt % txt).encode('latin-1')
                if pat in T or pat in corpus:
                    continue
                if L.compile_c(P, '--no-captures', pat, tmp)[0]:
                    continue
                w = L.walk(open(tmp, encoding='latin-1').read())
                if not w or not w['truth'] or {x for x in range(256) if w['truth'][x]} != s:
                    continue
                if w['form'] == 'tab':      # the band is B-walk's compare count: the text with --memfn=no-byte-table too
                    if L.compile_c(P, '--no-captures', pat, tmp, ['--memfn=no-byte-table'])[0]:
                        continue
                    bw = L.walk(open(tmp, encoding='latin-1').read()); w = dict(w, cmps=bw['cmps'] if bw else None)
                kept.append((hashlib.sha256(pat).hexdigest(), pat, w))
            kept = sorted({k[0]: k for k in kept}.values())[:6]
            for _, pat, w in kept:
                n += 1
                rows.append(dict(id='u%04d' % n, src='new', args='--no-captures', band=L.band(w['cmps']), form=w['form'], d=str(w['d']),
                                 walks=str(w['n']), moved='?', pattern_esc=L.esc(pat), cls=c, shape=sh))
            print('u3time_pop %-5s %-8s kept %d' % (c, sh, len(kept)))
    for r in L.read_pop(E + '/u2time_pop.tsv'):     # R-64's six and main's eight (9 distinct): u2time's `named` rows, as they are
        if r['src'] == 'named':
            n += 1; rows.append(dict(r, id='u%04d' % n, moved='?', cls='named', shape='-'))
    print('u3time_pop named rows %d' % sum(r['cls'] == 'named' for r in rows))
    cols = ('id', 'src', 'args', 'band', 'form', 'd', 'walks', 'moved', 'pattern_esc', 'cls', 'shape')
    with open(out, 'w', encoding='latin-1') as f:
        f.write('\t'.join(cols) + '\n' + ''.join('\t'.join(r[k] for k in cols) + '\n' for r in rows))
    print('u3time_pop COMPLETE rows %d' % len(rows))


if __name__ == '__main__':
    main()
