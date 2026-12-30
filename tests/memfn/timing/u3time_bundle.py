"""u3time: makes the bundle the census and the timing read (u3time_rule.md "Programs", "Texts").
  PCREC=build/pcrec TARGETS="x86-64 x86-64-v3" CC=gcc J=16 python3 -I -B u3time_bundle.py POP.tsv OUT [--no-texts] [--no-bench]
OUT/o/<id>.c        OFF: the default artifact (-fno-memfn-simd), today's inline walk (REPORTED)
OUT/y-<T>/<id>.c    THE YARDSTICK at T, JUDGED (review r424 MEASURE-2; main's words, R-8): T WITHOUT the rows, -fmemfn-simd=T
                    --memfn=no-walk-vector, today's loop (D239: the loop the default ships, compiled at T) with the file's target
                    pragma held constant, so the rows are the one variable; Y2 is the same file built again
OUT/n-<T>/<id>.c    ON at target T: the same argv plus -fmemfn-simd=T
OUT/f/<id>.c        FUNC: OFF plus §0.5 (b) with no level rendered (u2p_census.func_text: the function, its floor, the pair), with
                    OFF's header beside it (r424 MEASURE-1: the text includes "<id>.h")
OUT/rows.tsv        every row: the population's columns, then tok_<T> per target (ON's MEMFN_FORMS value, `-` if refused)
OUT/t/              the natural texts (prose, log, source, records) and short15, short63, short255, from 986adde73
OUT/b/<id>/         the made texts of a row (none, dense, near, alt, gap8, gap24, gap100), from OFF's walk and the COVERSET
OUT/texts.tsv       id, the texts of each row some target's ON names a walk token for
It prints, per text, how many texted rows have it and how many miss it (a text a pattern cannot have is missing, counted:
r424 MEASURE-5), and ends `u3time_bundle COMPLETE ..`; a yardstick that names a walk token ends it 1.
Every arm file has the same basename in its own directory (emit_sweep's -o trap). `--no-texts` writes the C only."""
import ctypes, os, random, re, shutil, subprocess, sys
from multiprocessing import Pool
E = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(E + '/../../..'); sys.path.insert(0, E)
import u2time_lib as L
import u2p_census as U2P
P = os.environ.get('PCREC', ROOT + '/build/pcrec'); TR = os.environ.get('TRACE', ''); CC = os.environ.get('CC', 'gcc')
TG = os.environ.get('TARGETS', 'x86-64 x86-64-v3').split()
POP, OUT = sys.argv[1], sys.argv[2]; TEXTS = '--no-texts' not in sys.argv; BENCH = '--no-bench' not in sys.argv
TMP = OUT + '/tmp'; BASE = '986adde73'
NAT = ('prose', 'log', 'source', 'records'); SHORT = ('short15', 'short63', 'short255')
MADE = ('none', 'dense', 'near', 'alt', 'gap8', 'gap24', 'gap100')   # made() writes these where a row can have them
BAN = re.compile(rb'frank|dicostanzo|claude|pcrec@|/home/|/Users/|[\w.]+@[\w.]+\.\w+|192\.168|100\.69|duxevents', re.I)
FORMS = re.compile(r'#define \w+_MEMFN_FORMS "([^"]*)"')
WTOK = re.compile(r'walk-vector@([a-z0-9+]+)')
# main's yardstick (R-8): `walk-vector` denied at T, which denies every walk level with it (registry.md §6¶8a); every other
# form T renders, and the target's pragma, stay
YDENY = '--memfn=no-walk-vector'


def natural():
    """u2time's natural texts (loopmend's build.py), and the three short-call texts cut from them"""
    N = 262144; git = lambda f: subprocess.run(['git', '-C', ROOT, 'show', BASE + ':' + f], capture_output=True, check=True).stdout
    def w(n, b):
        b = b''.join(l for l in b.splitlines(True) if not BAN.search(l)); assert len(b) >= N, (n, len(b)); open(f'{OUT}/t/{n}', 'wb').write(b[:N]); return b
    p = w('prose', b''.join(git('docs/spec/' + f) for f in ('match_api.md', 'tuning.md')))
    w('source', b''.join(git('memfn/src/' + f) for f in ('compose.c', 'finder.c', 'generic.c', 'formhash.c', 'window_ren.c', 'ofsskip.c', 'kit.h')))
    l = w('log', git('third_party/elastic-examples-apache-logs-bc53b584/apache_logs.txt')[300000:])
    r = w('records', git('third_party/ucd-16.0.0/UnicodeData.txt'))
    mix = b''.join(b[k * 4000:k * 4000 + 1000] for k in range(60) for b in (p, l, r))
    for n in SHORT:                    # the driver cuts 256 subjects of its band's lengths, one after another
        open(f'{OUT}/t/{n}', 'wb').write(mix[:65536])


CAPS = (ctypes.c_ssize_t * 8192)()


def matches(f, s):
    p = n = 0
    while p <= len(s) and f(s, len(s), p, CAPS) == 1:
        n += 1; p = CAPS[1] if CAPS[1] > CAPS[0] else CAPS[0] + 1
    return n


def made(row, pat, src):
    """the made texts of one row from OFF's walk (its stop bytes) and the COVERSET (u2time's rules for none, dense, near;
    alt and the gaps are §7.2's: stops alternating with non-stops, and one stop every 8, 24, 100 bytes, no match)"""
    i = row['id']; d = f'{OUT}/b/{i}'; os.makedirs(d, exist_ok=True); kept = []
    w = L.walk(src)
    if not w or not w['truth']:
        return kept
    so = f'{TMP}/{i}.so'
    subprocess.run([CC, '-O2', '-w', '-shared', '-fPIC', '-o', so, f'{OUT}/o/{i}.c'], check=True, timeout=300)
    g = ctypes.CDLL(so).rx_search; g.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_void_p]
    mc = lambda s: matches(g, s)
    stop = sorted(x for x in range(256) if w['truth'][x]); non = sorted(set(range(256)) - set(stop)); rnd = random.Random(i)
    if not stop or not non:
        return kept
    pick = lambda s: [b for b in s if 33 <= b < 127] or s
    keep = lambda n, b: (open(f'{d}/{n}', 'wb').write(b), kept.append(n))
    base = bytes(rnd.choice(pick(non)) for _ in range(65536))
    if mc(base) == 0:
        keep('none', base)
    for n, k in (('gap8', 8), ('gap24', 24), ('gap100', 100)):
        t = bytearray(base)
        for j in range(k - 1, len(t), k):
            t[j] = rnd.choice(pick(stop))
        if mc(bytes(t)) == 0:
            keep(n, bytes(t))
    t = bytes(rnd.choice(pick(stop)) if j % 2 else rnd.choice(pick(non)) for j in range(65536))
    if mc(t) * 20 < len(t) // 2:
        keep('alt', t)
    S = U2P_sets(row['args'], pat)
    if S and all(S):
        ok = lambda s: sorted(s & set(range(33, 127)) or s)
        wit = lambda: bytes(rnd.choice(ok(s)) for s in S)
        den = b''.join(b' ' + wit() + b' ' for _ in range(9000 // (len(S) + 2)))[:8192]
        if mc(den) > 20:
            keep('dense', den)
        o = w['d']; cand = []
        for k in range(len(S) - 1, -1, -1):
            bad = [b for b in b'x-.a0 Z_\x01\xff' if b not in S[k]]
            if k != o and bad:
                cand.append(b''.join((lambda x: x[:k] + bytes([bad[0]]) + x[k + 1:])(wit()) + b' ' for _ in range(8192 // (len(S) + 1))))
        fails = lambda t: sum(w['truth'][b] for b in t)
        cand = [t for t in cand if fails(t) >= len(t) // 8 and mc(t) * 20 < fails(t)]
        if cand:
            keep('near', max(cand, key=fails))
    return kept


def U2P_sets(a, pat):
    """the window's sets from the trace build's COVERSET line (u2time's sets()), or None"""
    if not TR:
        return None
    r = subprocess.run([TR, '-p', 'rx', '--features', 'all', *L.args(a), '-o', f'{TMP}/{os.getpid()}.z.c', '--pattern', pat],
                       capture_output=True, env=dict(os.environ, PCREC_KIT_PROOF_TRACE='1'), timeout=120).stderr
    for l in r.split(b'\n'):
        if l.startswith(b'COVERSET\tcover\t'):
            f = l.split(b'\t')
            if len(f) > 4 and f[4]:
                return [{int(x, 16) for x in q.split(b',')} for q in f[4].split(b';')]
    return None


def one(row):
    i = row['id']; pat = L.unesc(row['pattern_esc']); o = f'{OUT}/o/{i}.c'
    if L.compile_c(P, row['args'], pat, o)[0]:
        return dict(row, **{'tok_' + t: '-' for t in TG}), None
    src = open(o, encoding='latin-1').read(); toks = {}; ybad = []
    for t in TG:
        y = f'{OUT}/y-{t}/{i}.c'
        if L.compile_c(P, row['args'], pat, y, ['-fmemfn-simd=' + t, YDENY])[0]:
            ybad.append(t + ':refused')
        else:
            m = FORMS.search(open(y, encoding='latin-1').read())
            if not m or WTOK.search(m.group(1)):
                ybad.append(t + ':walk-token')
        n = f'{OUT}/n-{t}/{i}.c'
        if L.compile_c(P, row['args'], pat, n, ['-fmemfn-simd=' + t])[0]:
            toks[t] = '-'; continue
        m = FORMS.search(open(n, encoding='latin-1').read()); v = m.group(1) if m else '?'
        wt = WTOK.search(v); toks[t] = 'walk-vector@' + wt.group(1) if wt else 'none'
    ft = U2P.func_text(src)
    if ft is not None:
        open(f'{OUT}/f/{i}.c', 'w', encoding='latin-1').write(ft)
        if os.path.exists(o[:-2] + '.h'):
            shutil.copyfile(o[:-2] + '.h', f'{OUT}/f/{i}.h')
    if row['src'] == 'bench':
        w = L.walk(src)
        row = dict(row, band=L.band(w['cmps']) if w else '?', form=w['form'] if w else '-', d=str(w['d']) if w else '-',
                   walks=str(w['n']) if w else '0')
    row = dict(row, **{'tok_' + t: toks[t] for t in TG}, ybad=' '.join(ybad))
    if not TEXTS or ft is None or not any(v.startswith('walk-vector@') for v in toks.values()):
        return row, None
    return row, ' '.join(['t/' + x for x in NAT + SHORT] + made(row, pat, src))


def main():
    for x in ['t', 'o', 'f', 'b', 'tmp'] + ['n-' + t for t in TG] + ['y-' + t for t in TG]:
        os.makedirs(f'{OUT}/{x}', exist_ok=True)
    R = L.read_pop(POP)
    broot, B = L.bench_rows(ROOT) if BENCH else ('(not read: --no-bench)', [])
    R += [dict(id='b%04d' % k, src='bench', args='-', band='?', form='-', d='-', walks='0', moved='?', pattern_esc=L.esc(p),
               cls='bench', shape='-') for k, (_, p) in enumerate(B)]
    if TEXTS:
        if not TR or not os.access(TR, os.X_OK):
            sys.exit('u3time_bundle: TRACE (a -DPCREC_CAND_TRACE pcrec) is needed for the texts')
        natural()
    with Pool(int(os.environ.get('J', '4'))) as p:
        X = p.map(one, R, chunksize=4)
    cols = ('id', 'src', 'args', 'band', 'form', 'd', 'walks', 'cls', 'shape', 'pattern_esc') + tuple('tok_' + t for t in TG)
    with open(OUT + '/rows.tsv', 'w', encoding='latin-1') as f:
        f.write('\t'.join(cols) + '\n')
        for r, _ in X:
            f.write('\t'.join(r.get(c, '-') for c in cols) + '\n')
    with open(OUT + '/texts.tsv', 'w') as f:
        for r, t in X:
            if t:
                f.write(f"{r['id']}\t{t}\n")
    print('u3time_bundle bench root %s: %d patterns' % (broot, len(B)))
    for t in TG:
        c = {}
        for r, _ in X:
            c[r['tok_' + t]] = c.get(r['tok_' + t], 0) + 1
        print('u3time_bundle target %s: %s' % (t, ' '.join('%s %d' % kv for kv in sorted(c.items()))))
    tx = [t.split() for _, t in X if t]; names = sorted(set(NAT + SHORT + MADE) | {n.split('/')[-1] for ts in tx for n in ts})
    for n in names:
        h = sum(1 for ts in tx if any(x.split('/')[-1] == n for x in ts))
        print('u3time_bundle text %-9s rows %d missing %d' % (n, h, len(tx) - h))
    yb = [(r['id'], r['ybad']) for r, _ in X if r.get('ybad')]
    for i, w in yb[:10]:
        print('u3time_bundle YARDSTICK BAD %s %s' % (i, w))
    print('u3time_bundle COMPLETE rows %d texted %d yardstick_bad %d' % (len(X), len(tx), len(yb)))
    sys.exit(1 if yb else 0)


if __name__ == '__main__':
    main()
