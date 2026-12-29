"""u2time: makes the bundle the census and the timing read (u2time_rule.md "Programs", "Texts").
  PCREC=build/pcrec TRACE=<a -DPCREC_CAND_TRACE build>/pcrec CC=gcc python3 -I u2time_bundle.py POP.tsv OUT [--no-texts] [--no-bench]
OUT/o/<id>.c   OLD: the default with --memfn=no-walk-vector (OLD2 is the same file built again)
OUT/n/<id>.c   NEW: the default. Same basename in both, so the only difference is the code (emit_sweep's -o trap).
OUT/rows.tsv   every row (the population and pcrec-bench's patterns): id src args band form d walks text_moved pattern_esc
OUT/t/         loopmend's natural texts and `short`, made exactly as loopmend's build.py makes them (git show 986adde73)
OUT/b/<id>/    the made texts: none, late, dense, near, freq.set, loopmend's rules, from OLD's walk (stop bytes) and the
               trace build's COVERSET (window sets); a text a pattern cannot have is missing
OUT/texts.tsv  id, the texts of each row whose text moved (the timing reads only censused machine-code movers of these)
`--no-texts` writes the C only (the census needs nothing else). The texts are loopmend's (lane/loopmend
docs/dev/lanes/loopmend_evidence/build.py), less `cold` (the wrapper changes no table: §7.1 names no cold text)."""
import ctypes, os, random, re, subprocess, sys
from multiprocessing import Pool
E = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(E + '/../../..'); sys.path.insert(0, E)
import u2time_lib as L
P = os.environ.get('PCREC', ROOT + '/build/pcrec'); TR = os.environ.get('TRACE', ''); CC = os.environ.get('CC', 'gcc')
POP, OUT = sys.argv[1], sys.argv[2]; TEXTS = '--no-texts' not in sys.argv; BENCH = '--no-bench' not in sys.argv
TMP = OUT + '/tmp'; BASE = '986adde73'
NAT = ('prose', 'log', 'source', 'records'); SENT = (b"the quick brown fox jumps over a lazy dog and " * 200)[:4096]
BAN = re.compile(rb'frank|dicostanzo|claude|pcrec@|/home/|/Users/|[\w.]+@[\w.]+\.\w+|192\.168|100\.69|duxevents', re.I)


def natural():
    """loopmend's build.py natural(), less `cold`"""
    N = 262144; git = lambda f: subprocess.run(['git', '-C', ROOT, 'show', BASE + ':' + f], capture_output=True, check=True).stdout
    def w(n, b):
        b = b''.join(l for l in b.splitlines(True) if not BAN.search(l)); assert len(b) >= N, (n, len(b)); open(f'{OUT}/t/{n}', 'wb').write(b[:N]); return b
    p = w('prose', b''.join(git('docs/spec/' + f) for f in ('match_api.md', 'tuning.md')))
    w('source', b''.join(git('memfn/src/' + f) for f in ('compose.c', 'finder.c', 'generic.c', 'formhash.c', 'window_ren.c', 'ofsskip.c', 'kit.h')))
    l = w('log', git('third_party/elastic-examples-apache-logs-bc53b584/apache_logs.txt')[300000:])
    r = w('records', git('third_party/ucd-16.0.0/UnicodeData.txt'))
    s = b''.join(b[k * 9000 + 500:k * 9000 + 560] for k in range(40) for b in (p, l, r))[:8192]
    open(f'{OUT}/t/short', 'wb').write(s)


CAPS = (ctypes.c_ssize_t * 8192)()


def matches(f, s):
    p = n = 0
    while p <= len(s) and f(s, len(s), p, CAPS) == 1:
        n += 1; p = CAPS[1] if CAPS[1] > CAPS[0] else CAPS[0] + 1
    return n


def sets(a, pat):
    r = subprocess.run([TR, '-p', 'rx', '--features', 'all', *L.args(a), '-o', f'{TMP}/{os.getpid()}.z.c', '--pattern', pat],
                       capture_output=True, env=dict(os.environ, PCREC_KIT_PROOF_TRACE='1'), timeout=120).stderr
    for l in r.split(b'\n'):
        if l.startswith(b'COVERSET\tcover\t'):
            f = l.split(b'\t')
            if len(f) > 4 and f[4]:
                return [{int(x, 16) for x in q.split(b',')} for q in f[4].split(b';')]
    return None


def made(row, pat, src):
    """loopmend's build.py one(), its texts part: the made texts of one row, from OLD's walk and the COVERSET"""
    i = row['id']; d = f'{OUT}/b/{i}'; os.makedirs(d, exist_ok=True); kept = []
    w = L.walk(src)
    if not w or not w['truth']:
        return kept
    so = f'{TMP}/{i}.so'
    subprocess.run([CC, '-O2', '-w', '-shared', '-fPIC', '-o', so, f'{OUT}/o/{i}.c'], check=True, timeout=300)
    g = ctypes.CDLL(so).rx_search; g.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_void_p]
    S = sets(row['args'], pat); stop = {x for x in range(256) if w['truth'][x]}; non = set(range(256)) - stop; rnd = random.Random(i)
    ok = lambda s: sorted(s & set(range(33, 127)) or s & set(range(32, 127)) or s)
    keep = lambda n, b: (open(f'{d}/{n}', 'wb').write(b), kept.append(n))
    if S and all(S):
        wit = lambda: bytes(rnd.choice(ok(s)) for s in S); sep = (b' ', b'-', b'a', b'\n', b'', b'1', b'x', b','); mc = lambda s: matches(g, s)
        cs = [(mc(b''.join(a + wit() + z for _ in range(40))), a, z) for a in sep + (b'0x', b'::') for z in sep + (b'h', b'(', b':', b'@')]
        best = max(cs, key=lambda c: c[0])[1:]
        alt = [b for b in b' eaozEZ0-.\n\x01\x7f\x80\xff' if b in non] or sorted(non)
        if alt:
            t = bytes(alt[0] if b in stop else b for b in SENT)
            if mc(t) == 0:
                keep('none', t)
                for _ in range(20):
                    l = t + best[0] + wit() + best[1]
                    if mc(l) == 1:
                        keep('late', l); break
        den = b''.join(best[0] + wit() + best[1] for _ in range(9000 // (len(S) + 2)))[:8192]
        if mc(den) > 20:
            keep('dense', den)
        o = w['d']; cand = []
        if len(S) > 1:
            for k in range(len(S) - 1, -1, -1):
                bad = [b for b in b'x-.a0 Z_\x01\xff' if b not in S[k]]
                if k != o and bad:
                    cand.append(b''.join((lambda x: x[:k] + bytes([bad[0]]) + x[k + 1:])(wit()) for _ in range(8192 // len(S))))
        for a in sep + (b'0x',):
            for z in sep:
                cand.append(b''.join(a + wit() + z for _ in range(8192 // (len(S) + len(a + z))))[:8192])
        fails = lambda t: sum(b in stop for b in t)
        cand = [t for t in cand if fails(t) >= len(t) // 8 and mc(t) * 20 < fails(t)]
        if cand:
            keep('near', max(cand, key=fails))
    if non and stop:
        keep('freq.set', bytes([min(len(ok(stop)), 255)]) + bytes(ok(stop)[:255]) + bytes(ok(non)))
    return kept


def one(row):
    i = row['id']; pat = L.unesc(row['pattern_esc']); o, n = f'{OUT}/o/{i}.c', f'{OUT}/n/{i}.c'
    ro = L.compile_c(P, row['args'], pat, o, ['--memfn=no-walk-vector'])[0]; rn = L.compile_c(P, row['args'], pat, n)[0]
    if ro or rn:
        return dict(row, text_moved='refused'), None
    src = open(o, encoding='latin-1').read(); mv = src != open(n, encoding='latin-1').read()
    if row['src'] == 'bench':
        w = L.walk(src); b = None
        if w:
            bt = f'{TMP}/{i}.band.c'
            if not L.compile_c(P, row['args'], pat, bt, ['--memfn=no-walk-vector', '--memfn=no-byte-table'])[0]:
                bw = L.walk(open(bt, encoding='latin-1').read()); b = bw['cmps'] if bw else None
        row = dict(row, band=L.band(b) if w else '?', form=w['form'] if w else '-', d=str(w['d']) if w else '-', walks=str(w['n']) if w else '0')
    row = dict(row, text_moved='y' if mv else 'n')
    if not mv or not TEXTS:
        return row, None
    T = ['t/' + x for x in NAT + ('short',)] + made(row, pat, src)
    return row, ' '.join(T)


def main():
    for x in ('t', 'o', 'n', 'b', 'tmp'):
        os.makedirs(f'{OUT}/{x}', exist_ok=True)
    R = L.read_pop(POP)
    broot, B = L.bench_rows(ROOT) if BENCH else ('(not read: --no-bench)', [])
    R += [dict(id='b%04d' % k, src='bench', args='-', band='?', form='-', d='-', walks='0', moved='?', pattern_esc=L.esc(p)) for k, (_, p) in enumerate(B)]
    if TEXTS:
        if not TR or not os.access(TR, os.X_OK):
            sys.exit('u2time_bundle: TRACE (a -DPCREC_CAND_TRACE pcrec) is needed for the texts')
        natural()
    with Pool(int(os.environ.get('J', '4'))) as p:
        X = p.map(one, R, chunksize=4)
    cols = ('id', 'src', 'args', 'band', 'form', 'd', 'walks', 'text_moved', 'pattern_esc')
    with open(OUT + '/rows.tsv', 'w', encoding='latin-1') as f:
        f.write('\t'.join(cols) + '\n')
        for r, _ in X:
            f.write('\t'.join(r[c] for c in cols) + '\n')
    with open(OUT + '/texts.tsv', 'w') as f:
        for r, t in X:
            if t:
                f.write(f"{r['id']}\t{t}\n")
    c = lambda k, v: sum(r[k] == v for r, _ in X)
    print('u2time_bundle bench root %s: %d patterns' % (broot, len(B)))
    print('u2time_bundle COMPLETE rows %d text_moved %d same %d refused %d texted %d' % (
        len(X), c('text_moved', 'y'), c('text_moved', 'n'), c('text_moved', 'refused'), sum(1 for _, t in X if t)))


if __name__ == '__main__':
    main()
