"""r68rev2 (design evidence, COUNTS only): R-D252c's shape for limit (b), made BY TEXT from pcrec's own artifacts.

The shape (the kit's default for rev 2 unless the numbers show it worse than the 4-5 form): ONE row at every R-67 WL
site whose walk writes LOW <= n <= BOUND compares (3 to 8: below 3 no candidate limit of the rule exists, so the
table there could never be read; R-D252c's "always" measured with LOW 1 first: +1,598 bytes a site at n = 1, 2); the text holds BOTH stop tests (the compares and the 256-byte table) and the
count as a number, and the macro's own preprocessor lines hold each compiler's limit:

    #define <UP>_MF<k>_WN n
    #if defined(__GNUC__) && !defined(__clang__)
    #define <UP>_MF<k>_WTAB (<UP>_MF<k>_WN >= 4)
    #else
    #define <UP>_MF<k>_WTAB (<UP>_MF<k>_WN >= 6)
    #endif
    #if <UP>_MF<k>_WTAB
    static const unsigned char <h>st[256] = { .. };
    #define <UP>_MF<k>_WV(S, N, C) <R-62's table walk>
    #else
    #define <UP>_MF<k>_WV(S, N, C) <B-walk's compares>
    #endif
    #define <UP>_MF<k>_WT(S, N, C) <R-67's window test>
    #if defined(__GNUC__) && !defined(__clang__) && <UP>_MF<k>_WTAB
    #define <UP>_MF<k>_WL(S, N, C, F) <R-67's one loop, stop <h>st[*<h>p]>
    #elif defined(__GNUC__) && !defined(__clang__)              (only where n <= 4: R-67's own band)
    #define <UP>_MF<k>_WL(S, N, C, F) <R-67's one loop, stop the compares on *<h>p>
    #else
    #define <UP>_MF<k>_WL(S, N, C, F) <today's loop, naming WV>
    #endif

Above BOUND the table alone is written (R-62's and R-67's text as today). The 4-5 form (R-D252b's example) for the
comparison: the same block at n = 4, 5 only, without the `#else` table choice (clang always the compares there).

Per corpus artifact (byte corpus, no flags, `-p rx --features all`, captures as default): D today's text, R = R-67's text
(r67design's census.py `r67(src, 'Qs')`, read from origin/lane/memfn-r67 at R67SHA), B the shape, F the 4-5 form.
Reported: bytes (comment-excluded is not cut here: a byte count of the whole file, and of the lines outside table
initialisers, the code cap's measure) added by B and F over R per site and per artifact; the largest artifacts (the caps);
then, over a sample (every artifact with a site at n = 3, 4, 5, 6 and EVERY-th of the rest): gcc-16 and Apple clang
(arm64, x86-64) at `-O2 -std=gnu11 -Wall -Wextra -Werror -c`: clean; clang `-E -P` tokens of B equal R's (clang's code is
today's); gcc tokens of B equal R's where n <= 3 or n >= 6 (the kit's own table text there is the control of this
maker: at n >= 6 R reads the kit's table) and differ at 4, 5 (the movers).

python3 -I -B bothform.py PCREC TREE PATS.tsv OUTDIR [EVERY]  -> OUTDIR/bothform.tsv, a summary on stdout
"""
import os, re, subprocess, sys, tempfile, statistics
from concurrent.futures import ThreadPoolExecutor

PCREC, TREE, PATS, OUT = sys.argv[1:5]
EVERY = int(sys.argv[5]) if len(sys.argv) > 5 else 10
LOW, BOUND, G_LIM, K_LIM = 3, 8, 4, 6  # the row's site facts (LOW..BOUND compares) and the macro's two limits
R67SHA = '8790619974e5d42725fecd289e6725aabd2d727c'
os.makedirs(OUT, exist_ok=True)
_c = subprocess.run(['git', '-C', TREE, 'show', R67SHA + ':docs/dev/lanes/r67design_evidence/census.py'],
                    capture_output=True, text=True, check=True).stdout
_c = re.sub(r"^WT = .*$", "WT = %r" % TREE, _c, flags=re.M)
sys.path[:0] = [TREE + '/tests/memfn/timing', TREE + '/docs/dev/lanes/loopwhy_evidence']
CEN = {}
exec(compile(_c, 'r67design_evidence/census.py@' + R67SHA[:9], 'exec'), CEN)
r67 = CEN['r67']
GCCIF = '#if defined(__GNUC__) && !defined(__clang__)'
WVC = re.compile(r'^#define (?P<up>\w+)_MF(?P<k>\d+)_WV\((?P<s>\w+), (?P<n>\w+), (?P<c>\w+)\) while \((?P=c)(?P<d>(?: [+-] \d+)?) < (?P=n) && !\((?P<e>.*)\)\) (?P=c)\+\+; \n', re.M)
TOK = re.compile(r'[A-Za-z_]\w*|\d+\w*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|->|\+\+|--|<<=|>>=|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^]=|\S')
CC = {'gcc': ['gcc-16'], 'arm': ['/usr/bin/clang'], 'x86': ['/usr/bin/clang', '-target', 'x86_64-apple-macos']}


HDR = {}
XOPT = os.environ.get('R68_XOPT', '').split()  # e.g. the cap witnesses' `--window-search-width=4095`


def emit(pat, extra=()):
    with tempfile.TemporaryDirectory() as d:
        o = os.path.join(d, 'a.c')
        try:
            r = subprocess.run([PCREC, '-p', 'rx', '--features', 'all', *XOPT, *extra, '-o', o, '--pattern', pat], capture_output=True, timeout=60)
        except (ValueError, subprocess.TimeoutExpired): return None
        if r.returncode != 0 or not os.path.exists(o): return None
        h = os.path.join(d, 'a.h')
        HDR[pat, tuple(extra)] = open(h, encoding='latin-1').read() if os.path.exists(h) else ''
        return open(o, encoding='latin-1').read()


def shape(src_nobt, mode):
    """(text, [n per site]) or None: B (mode 'B') or F ('F') made from the compares text's R-67 form"""
    R, sites, skip = r67(src_nobt, 'Qs')
    if skip or not sites: return None
    ns, pos = [], 0
    while True:
        m = WVC.search(R, pos)
        if not m: break
        up, k, S, N, C, d, e = m['up'], m['k'], m['s'], m['n'], m['c'], m['d'], m['e']
        h = C[:-1]; n = len(re.findall(r'<=|>=|==', e))
        ns.append(n)
        wl = '%s_MF%s_WL' % (up, k)
        bi = R.find(GCCIF + '\n#define %s(' % wl, m.end())
        if bi < 0: return None
        ge = R.find('\n#else\n', bi); ee = R.find('\n#endif\n', ge)
        gcc_line, else_line = R[bi + len(GCCIF) + 1:ge], R[ge + 7:ee]
        t = e.replace('%s[%s%s]' % (S, C, d), 'B').replace('&&', ' and ').replace('||', ' or ')
        st = [1 if eval(t, {}, {'B': b}) else 0 for b in range(256)]
        tab = 'static const unsigned char %sst[256] = { %s };\n' % (h, ', '.join(map(str, st)))
        tbody = '{ size_t %sk = %s; while (%sk%s < %s && !%sst[%s[%sk%s]]) %sk++; %s = %sk; } ' % (h, C, h, d, N, h, S, h, d, h, C, h)
        twv = '#define %s_MF%s_WV(%s, %s, %s) %s\n' % (up, k, S, N, C, tbody)
        P = h + 'p'
        g_tab = re.sub(r'__builtin_expect\(!\((.*?)\), 1\)', lambda x: '__builtin_expect(!(%sst[*%s]), 1)' % (h, P), gcc_line, count=1)
        if n > BOUND or n < LOW or (mode == 'F' and n not in (4, 5)):
            if n >= 6:  # the table alone, as today (R-62's WV, R-67's table arm)
                blk = tab + twv
                R = R[:m.start()] + blk + R[m.end():]
                R = R.replace(gcc_line, g_tab, 1)
                pos = m.start() + len(blk)
            else:
                pos = m.end()
            continue
        wn, wtab = '%s_MF%s_WN' % (up, k), '%s_MF%s_WTAB' % (up, k)
        if mode == 'B':
            head = ('#define %s %d\n%s\n#define %s (%s >= %d)\n#else\n#define %s (%s >= %d)\n#endif\n#if %s\n%s%s#else\n%s#endif\n'
                    % (wn, n, GCCIF, wtab, wn, G_LIM, wtab, wn, K_LIM, wtab, tab, twv, m[0]))
        else:
            head = '#define %s %d\n%s\n#define %s (%s >= %d)\n#else\n#define %s 0\n#endif\n#if %s\n%s#endif\n%s' % (
                wn, n, GCCIF, wtab, wn, G_LIM, wtab, wtab, tab, m[0])
        R = R[:m.start()] + head + R[m.end():]
        pos = m.start() + len(head)
        bi = R.find(GCCIF + '\n#define %s(' % wl, pos)
        ge = R.find('\n#else\n', bi); ee = R.find('\n#endif\n', ge)
        if n <= 4:
            mid = '%s && %s\n%s\n#elif defined(__GNUC__) && !defined(__clang__)\n%s\n#else\n%s\n#endif' % (GCCIF, wtab, g_tab, gcc_line, else_line)
        else:
            mid = '%s && %s\n%s\n#else\n%s\n#endif' % (GCCIF, wtab, g_tab, else_line)
        R = R[:bi] + mid + R[ee + 7:]
    return R, ns


def code_bytes(t):
    return len(t) - sum(len(l) + 1 for l in t.split('\n') if re.match(r'static const unsigned char \w+\[\d+\] = \{', l))


def toks(cc, path, extra=()):
    r = subprocess.run(CC[cc] + list(extra) + ['-std=gnu11', '-E', '-P', path], capture_output=True)
    return TOK.findall(r.stdout.decode('latin-1')) if r.returncode == 0 else None


def compile_ok(cc, path):
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(CC[cc] + ['-O2', '-std=gnu11', '-Wall', '-Wextra', '-Werror', '-c', '-o', d + '/a.o', path], capture_output=True)
        return r.returncode == 0, r.stderr.decode('latin-1')[:200]


def unesc(s):
    """the .rxt escape vocabulary (hors_census.py's reader): \\t \\n \\r \\\\; anything else stays as written"""
    out, i = [], 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            out.append({'\\': '\\', 't': '\t', 'n': '\n', 'r': '\r'}.get(s[i + 1], '\\' + s[i + 1])); i += 2
        else:
            out.append(s[i]); i += 1
    return ''.join(out)


def one(row):
    pat, fl = row
    if fl: return None
    p = unesc(pat)
    if p is None: return None
    d = emit(p)
    if not d or '_WV(' not in d: return None
    nb = emit(p, ['--memfn=no-byte-table'])
    R, sites, skip = r67(d, 'Qs')
    if skip or not sites: return None
    b, f = shape(nb, 'B'), shape(nb, 'F')
    if not b or not f: return ('SKIP', pat)
    return (pat, d, R, b[0], f[0], b[1], HDR[p, ()])


def check(x):
    pat, D, R, B, F, ns, hdr = x
    with tempfile.TemporaryDirectory() as dd:
        open(dd + '/a.h', 'w', encoding='latin-1').write(hdr)
        for nm, t in (('R', R), ('B', B), ('F', F)): open('%s/%s.c' % (dd, nm), 'w', encoding='latin-1').write(t)
        res = {}
        for cc in CC:
            okB, eB = compile_ok(cc, dd + '/B.c'); okF, _ = compile_ok(cc, dd + '/F.c'); okR, _ = compile_ok(cc, dd + '/R.c')
            res['clean_' + cc] = 'yes' if okB and okF else ('R-too' if not okR else 'NO ' + eB.replace('\n', ' ')[:120])
            tr, tb, tf = toks(cc, dd + '/R.c'), toks(cc, dd + '/B.c'), toks(cc, dd + '/F.c')
            res['tokB_' + cc] = 'eq' if tr == tb else 'diff'
            res['tokF_' + cc] = 'eq' if tr == tf else 'diff'
    return res


def main():
    rows = [tuple((l.rstrip('\n').split('\t') + [''])[:2]) for l in open(PATS, encoding='latin-1')]
    with ThreadPoolExecutor(8) as ex:
        got = [x for x in ex.map(one, rows) if x]
    skips = [x for x in got if x[0] == 'SKIP']; got = [x for x in got if x[0] != 'SKIP']
    per_site_b, per_site_f, art = [], [], []
    for pat, D, R, B, F, ns, hdr in got:
        art.append((len(B) - len(R), len(F) - len(R), len(R), code_bytes(B) - code_bytes(R), code_bytes(R), ns, pat))
    by_n = {}
    for a in art:
        for n in a[5]: by_n[n] = by_n.get(n, 0) + 1
    # sample for compiles: every artifact with a site at 3..6, and EVERY-th of the rest
    samp = [x for i, x in enumerate(got) if any(3 <= n <= 6 for n in x[5]) or i % EVERY == 0]
    with ThreadPoolExecutor(6) as ex:
        chk = list(ex.map(check, samp))
    with open(os.path.join(OUT, 'bothform.tsv'), 'w', encoding='latin-1') as o:
        o.write('pattern\tsites_n\tR_bytes\tB_added\tF_added\tR_code\tB_code_added\n')
        for a in art: o.write('%s\t%s\t%d\t%d\t%d\t%d\t%d\n' % (a[6], ','.join(map(str, a[5])), a[2], a[0], a[1], a[4], a[3]))
    one_site = [a for a in art if len(a[5]) == 1]
    print('artifacts with a WL site', len(art), '(skipped by the maker %d)' % len(skips), '| sites by compares', dict(sorted(by_n.items())))
    for nm, i in (('B', 0), ('F', 1)):
        v = sorted(a[i] for a in art); pc = sorted(100.0 * a[i] / a[2] for a in art)
        print('%s added a artifact: median %d worst %d bytes; median %.1f %% worst %.1f %% of R' % (nm, statistics.median(v), v[-1], statistics.median(pc), pc[-1]))
        for n in sorted(by_n):
            s = sorted(a[i] for a in one_site if a[5] == [n])
            if s: print('  %s one-site artifacts at n=%d: %d, added median %d worst %d' % (nm, n, len(s), statistics.median(s), s[-1]))
    big = sorted(art, key=lambda a: -a[2])[:3]
    for a in big: print('largest R %d bytes (code %d), B adds %d (code %d): %s' % (a[2], a[4], a[0], a[3], a[6][:60]))
    cv = sorted(a[3] for a in art); print('B code bytes added: median %d worst %d' % (statistics.median(cv), cv[-1]))
    from collections import Counter
    for k in sorted(chk[0]): print(k, dict(Counter(c[k] if not c[k].startswith('NO') else 'NO' for c in chk)))
    bad = [(samp[i][0], c) for i, c in enumerate(chk) if any(v.startswith('NO') for v in c.values())]
    for b in bad[:5]: print('UNCLEAN', b)
    # the maker's control and the movers, by site band
    for nm in ('gcc', 'arm', 'x86'):
        cnt = Counter()
        for i, c in enumerate(chk):
            ns = samp[i][5]; band = 'mover(4-5)' if any(n in (4, 5) for n in ns) else 'other'
            cnt[(band, c['tokB_' + nm])] += 1
        print('tokens B vs R', nm, dict(cnt))
    print('sample compiled', len(samp))


main()
