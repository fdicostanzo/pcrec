"""r68a: the texts and the bundle of R-68 (a)'s timing (docs/dev/lanes/r68time_rule.md rev 3.1, FROZEN at 8243307c3).
No time is read here. All inputs by environment, set by r68a_job.sh.

  python3 -I -B r68a_prep.py texts REPO OUTDIR   the natural texts (prose, log, source, records) and `short`, NEW stretches
                                                 (below), from ONE pinned commit; prints `name bytes sha256`; the job checks
                                                 the lines against r68a_texts.sha256 (pinned; "listed by sha256")
  python3 -I -B r68a_prep.py bundle              OUT/rows.tsv (written by the job) -> OUT/c/{H,W,H2,Wd}/ID.c, OUT/bundle/o/ID.c,
                                                 OUT/bundle/b/ID/* (the made texts), OUT/texts.tsv, OUT/bundle/texts_sha.tsv
  env: OUT, TOOLS (u2time_bundle.py, u2time_lib.py by blob), REPO, PU PU2 (the U1a build twice), HU HU2 (their pcrec-harness),
       PTRACE (a -DPCREC_CAND_TRACE build of the U1a commit), CC, J.

THE PROGRAMS (the rule's "Programs"): every row is built `-p rx --features all ARGS`, ARGS `--no-captures` (the fixed point's
group arm `fp_g`: groups, by the harness build with `--harness=vm-free-search`, main's reading):
  H   PU  ARGS --memfn=no-skip-floor   (D-hors from two positions: today's text)
  W   PU  ARGS                         (the U1a build's own text: D-hors from three positions)
  H2  PU2 ARGS --memfn=no-skip-floor   (H built again, from a second build tree of the same commit: the null)
  Wd  PU  ARGS --memfn=no-window-skip  (the census's check W == Wd at an M row; never timed)
  o   PU  ARGS --memfn=no-window-skip --memfn=no-walk-vector   (the made texts' input: the row below D-hors in the plain
      spelling u2time_lib.walk reads; at an M row it is W's walk, at an N row the walk its window would take)
Same basename in every arm directory, so the texts differ only in their code (emit_sweep's -o trap).

THE TEXTS (the rule's "Texts"): natural, 256 KB each, NEW stretches (none used by loopmend/u2time [986adde73: match_api.md +
tuning.md, the seven memfn/src files, apache_logs from 300000, UnicodeData from 0], loopwhy [limits, rxt_format, measures,
APPROACH, testing; src/ir + src/parse; apache_logs from 600000; UnicodeData from 1100000], r67list / R-67's job [dec1063a3:
docs/guide + docs/design/memfn; src/gen; apache_logs from 0; UnicodeData from 1600000]; capnight times made texts only), from
the same sources at PIN:
  prose    docs/spec/*.md other than those five and CLAUDE.md, sorted, BAN-filtered lines, the first 262144 bytes
  source   src/opt/*.c then src/facts/*.c, sorted, BAN-filtered, the first 262144 bytes
  records  UnicodeData.txt from the first line start at or after 500000 (the stretch [500000, 1100000) is unused), 262144 bytes
  log      apache_logs.txt has NO unused 256 KB stretch (1,000,000 bytes, three 262144-byte stretches taken): the log text
           is the UNUSED bytes [262144, 300000) + [the end of loopmend's stretch, 600000) + [862144, 1000000), each cut to
           whole lines, concatenated: shorter than 256 KB (its length is printed and pinned). A rule deviation, stated.
  short    256 subjects of 8 to 40 bytes cut in the driver from 8192 bytes taken across the four (texts3.py's shape)
Made texts: u2time_bundle.made() (blob 782e6176f1fd; loopmend's rules: none, late, dense, freq.set; a text a pattern cannot
have is missing and counted), and **near as the rule defines it for (a)**: failing windows packed, one window byte then a
breaker: (w b) repeated to 8192 bytes, w a byte the walk stops on that the window's first position accepts, b a byte no
window position accepts and the walk does not stop on, the text holding no match (else `near` is missing). loopmend's own
`near` (made() writes one) is replaced."""
import hashlib, os, re, subprocess, sys

PIN, N = '4c57fae73', 262144
BAN = re.compile(rb'frank|dicostanzo|claude|pcrec@|/home/|/Users/|[\w.]+@[\w.]+\.\w+|192\.168|100\.69|duxevents', re.I)
def git(repo, *a):
    return subprocess.run(['git', '-C', repo, *a], capture_output=True, check=True, timeout=300).stdout


def make_texts(repo):
    cat = lambda *ps: b''.join(git(repo, 'show', PIN + ':' + p) for p in ps)
    ls = lambda d, suf: sorted(p for p in git(repo, 'ls-tree', '-r', '--name-only', PIN, '--', d).decode().split() if p.endswith(suf))
    filt = lambda b: b''.join(l for l in b.splitlines(True) if not BAN.search(l))
    used_spec = {'docs/spec/' + x for x in ('match_api.md', 'tuning.md', 'limits.md', 'rxt_format.md', 'measures.md', 'CLAUDE.md')}
    T = {}
    pf = [p for p in ls('docs/spec', '.md') if p not in used_spec and p.count('/') == 2]
    sf = ls('src/opt', '.c') + ls('src/facts', '.c')
    T['prose'] = filt(cat(*pf))[:N]
    T['source'] = filt(cat(*sf))[:N]
    u = git(repo, 'show', PIN + ':third_party/ucd-16.0.0/UnicodeData.txt')
    a = u.index(b'\n', 500000 - 1) + 1
    T['records'] = filt(u[a:a + 2 * N])[:N]
    _, rhi = raw_extent(u, a, True)
    lg = git(repo, 'show', PIN + ':third_party/elastic-examples-apache-logs-bc53b584/apache_logs.txt')
    # loopmend's stretch: apache_logs[300000:], BAN-filtered lines, its first 262144 bytes: find the raw end it consumed
    raw, kept = 300000, 0
    for l in lg[300000:].splitlines(True):
        raw += len(l)
        if not BAN.search(l):
            kept += len(l)
            if kept >= N:
                break
    free = [(262144, 300000), (raw, 600000), (862144, len(lg))]
    parts = []
    for lo, hi in free:
        s = lg[lo:hi]
        if lo:
            s = s[s.index(b'\n') + 1:]
        s = s[:s.rindex(b'\n') + 1]
        parts.append(filt(s))
    T['log'] = b''.join(parts)[:N]
    free = [(lo, hi) for lo, hi in free]
    for n in ('prose', 'source', 'records'):
        assert len(T[n]) == N, (n, len(T[n]))
    T['short'] = b''.join(T[n][k * 6000 + 400:k * 6000 + 460] for k in range(36) for n in ('prose', 'log', 'records', 'source'))[:8192]
    assert len(T['short']) == 8192
    free = [(lo + (0 if not lo else lg[lo:hi].index(b'\n') + 1), lo + lg[lo:hi].rindex(b'\n') + 1) for lo, hi in free]
    prov = dict(prose=('docs/spec (%d files)' % len(pf), pf), source=('src/opt + src/facts (%d files)' % len(sf), sf),
                records=(UCDF, [(a, rhi)]), log=(LOGF, free))
    return T, prov


def texts():
    repo, out = sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True)
    T, prov = make_texts(repo)
    for n, b in T.items():
        open(os.path.join(out, n), 'wb').write(b)
        print(n, len(b), hashlib.sha256(b).hexdigest())
    if len(sys.argv) > 4:   # the manifest's DEVIATION record (R-4, R-5), written before any data
        mine = dict(log=prov['log'][1], records=prov['records'][1], prose=set(prov['prose'][1]), source=set(prov['source'][1]))
        with open(sys.argv[4], 'w') as f:
            f.write('TEXTS at %s (NEW stretches; r68time_rule.md "Texts"); figures are per byte (a call for short): no text is weighed by its size, each is one ratio in its mean (R-5)\n' % PIN)
            for n in ('prose', 'source', 'records', 'log'):
                src, st_ = prov[n]
                where = ' '.join('[%d, %d)' % x for x in st_) if n in ('log', 'records') else src + ': ' + ' '.join(st_) + ' (BAN-filtered lines, the first 262144 bytes)'
                f.write('text %s bytes %d sha256 %s from %s %s\n' % (n, len(T[n]), hashlib.sha256(T[n]).hexdigest(),
                                                                  src if n in ('log', 'records') else '', where))
            f.write('text short bytes %d sha256 %s from the four, 60-byte cuts (256 subjects of 8 to 40 bytes in the driver)\n' % (
                len(T['short']), hashlib.sha256(T['short']).hexdigest()))
            f.write('DEVIATION log: %d bytes, not 262144: %s holds 1,000,000 bytes and the earlier lanes took three stretches of it, so the '
                    'log is its three UNUSED stretches, each cut to whole lines, BAN-filtered, joined (ACCEPTED: R-4, the kit manager; R-5, main)\n' % (len(T['log']), LOGF))
            f.write('OVERLAP CHECK (the earlier lanes\' stretches read from their committed code; raw byte offsets for log and records, '
                    'file names for prose and source):\n')
            for l in overlap(repo, mine):
                f.write('  ' + l + '\n')
        print('# manifest: ' + sys.argv[4])


# --------------------------------------------------------------------------------------------- the texts' DEVIATION record
# R-4 / R-5 (the kit manager, main): the 207,323-byte log is ACCEPTED as a DEVIATION from the rule's 256 KB; the manifest,
# written before any data, records each natural text's bytes and source stretches, the reason, and the overlap check stated
# as exactly what it is. The earlier lanes' stretches are READ FROM THEIR COMMITTED CODE (a regex over the file at its
# commit; a regex that finds nothing is `not compared: <why>`, never assumed):
EARLIER = (   # lane, repo path of the code that made its texts, the commit to read it at, the commit its texts were cut from
    ('loopmend', 'docs/dev/lanes/loopmend_evidence/build.py', '8243307c3', '986adde73'),
    ('u2time', 'tests/memfn/timing/u2time_bundle.py', '6ca3c31b9', '986adde73'),
    ('loopwhy', 'docs/dev/lanes/loopwhy_evidence/fresh.py', '8243307c3', '70d92ca80'),
    ('r67list', 'docs/dev/lanes/r67list_evidence/texts3.py', '8243307c3', 'dec1063a3'),
)
LOGF = 'third_party/elastic-examples-apache-logs-bc53b584/apache_logs.txt'
UCDF = 'third_party/ucd-16.0.0/UnicodeData.txt'


def earlier_stretches(repo):
    """{lane: {'log': (lo, hi) raw, 'records': (lo, hi) raw, 'prose': set(files), 'source': set(globs/files)} or why}"""
    out = {}
    for lane, path, at, cut in EARLIER:
        try:
            code = git(repo, 'show', at + ':' + path).decode('latin-1')
        except subprocess.CalledProcessError:
            out[lane] = 'not compared: %s not at %s' % (path, at); continue
        d = {'cut': cut, 'filter': 'BAN' in code and "BAN.search" in code}
        if lane == 'r67list':
            m = re.search(r"log=\(cat\('%s'\), (\d+)\)" % re.escape(LOGF), code)
            n = re.search(r"records=\(cat\('%s'\), (\d+)\)" % re.escape(UCDF), code)
            pr = re.search(r"prose=\(cat\(\*under\('([^']+)', '\.md'\), \*under\('([^']+)', '\.md'\)\)", code)
            so = re.search(r"source=\(cat\(\*under\('([^']+)', '\.c'\)\)", code)
            d['filter'] = False
            if m: d['log'] = int(m[1])
            if n: d['records'] = int(n[1])
            if pr: d['prose'] = {pr[1] + '/', pr[2] + '/'}
            if so: d['source'] = {so[1] + '/'}
        elif lane == 'loopwhy':
            m = re.search(r"apache_logs\.txt'\)\[(\d+):\]", code); n = re.search(r"UnicodeData\.txt'\)\[(\d+):\]", code)
            pr = re.search(r"'prose':rd\(([^)]*)\)", code); so = re.search(r"'source':rd\(([^)]*)\)", code)
            if m: d['log'] = int(m[1])
            if n: d['records'] = int(n[1])
            if pr: d['prose'] = set(re.findall(r"'([^']+)'", pr[1]))
            if so: d['source'] = {x.replace('*.c', '') for x in re.findall(r"'([^']+)'", so[1])}
        else:   # loopmend's build.py, u2time_bundle.py (the same natural())
            m = re.search(r"apache_logs\.txt'\)\[(\d+):\]", code)
            n = re.search(r"UnicodeData\.txt'\)\)", code)
            pr = re.search(r"'prose', b''\.join\(git\('(docs/spec/)' \+ f\) for f in \(([^)]*)\)\)|'prose',b''\.join\(git\('(docs/spec/)'\+f\) for f in\(([^)]*)\)\)", code)
            so = re.search(r"'source', b''\.join\(git\('(memfn/src/)' \+ f\) for f in \(([^)]*)\)\)|'source',b''\.join\(git\('(memfn/src/)'\+f\) for f in\(([^)]*)\)\)", code)
            if m: d['log'] = int(m[1])
            if n: d['records'] = 0
            if pr:
                base, fs = (pr[1], pr[2]) if pr[1] else (pr[3], pr[4]); d['prose'] = {base + f for f in re.findall(r"'([^']+)'", fs)}
            if so:
                base, fs = (so[1], so[2]) if so[1] else (so[3], so[4]); d['source'] = {base + f for f in re.findall(r"'([^']+)'", fs)}
        out[lane] = d
    return out


def raw_extent(b, lo, filt):
    """the raw byte range [lo, hi) a text of N bytes cut from b[lo:] consumed (BAN-filtered lines when `filt`)"""
    if not filt:
        return lo, min(len(b), lo + N)
    raw, kept = lo, 0
    for l in b[lo:].splitlines(True):
        raw += len(l)
        if not BAN.search(l):
            kept += len(l)
            if kept >= N:
                break
    return lo, raw


def overlap(repo, mine):
    """lines: per earlier lane and text kind, `overlap: none`, the overlapping ranges, or `not compared: <why>`"""
    E = earlier_stretches(repo); L = []
    blob = lambda c, f: git(repo, 'rev-parse', '%s:%s' % (c, f)).decode().strip()
    for lane, d in E.items():
        if isinstance(d, str):
            L.append('%s: %s' % (lane, d)); continue
        for kind, f in (('log', LOGF), ('records', UCDF)):
            if kind not in d:
                L.append('%s %s: not compared: its offset not found in its code' % (lane, kind)); continue
            try:
                same = blob(d['cut'], f) == blob(PIN, f)
            except subprocess.CalledProcessError:
                L.append('%s %s: not compared: %s not readable at %s' % (lane, kind, f, d['cut'])); continue
            if not same:
                L.append('%s %s: not compared: %s differs between %s and %s' % (lane, kind, f, d['cut'], PIN)); continue
            b = git(repo, 'show', PIN + ':' + f)
            lo, hi = raw_extent(b, d[kind], d['filter'] and kind == 'log' or (d['filter'] and kind == 'records'))
            hit = [(max(lo, a), min(hi, z)) for a, z in mine[kind] if max(lo, a) < min(hi, z)]
            L.append('%s %s: its stretch [%d, %d) of %s; ours %s: %s' % (
                lane, kind, lo, hi, f, ' '.join('[%d, %d)' % x for x in mine[kind]),
                'overlap: none' if not hit else 'overlap: ' + ' '.join('[%d, %d)' % x for x in hit)))
        for kind in ('prose', 'source'):
            if kind not in d:
                L.append('%s %s: not compared: its files not found in its code' % (lane, kind)); continue
            hit = sorted(x for x in mine[kind] if any(x == y or (y.endswith('/') and x.startswith(y)) for y in d[kind]))
            L.append('%s %s: its files %s; ours %d files under %s: %s' % (
                lane, kind, ' '.join(sorted(d[kind])), len(mine[kind]), ' '.join(sorted({os.path.dirname(x) + '/' for x in mine[kind]})),
                'overlap: none (no file in common)' if not hit else 'overlap: ' + ' '.join(hit)))
    return L


# ---------------------------------------------------------------------------------------------------------------- bundle
def rows():
    L = [l.rstrip('\n').split('\t') for l in open(os.environ['OUT'] + '/rows.tsv', encoding='latin-1') if l.strip()]
    return [dict(zip(L[0], x)) for x in L[1:]]


def arm_cmds(r):
    E = os.environ
    args = [] if r['args'] == '-' else r['args'].split()
    h = r['builder'] == 'harness'
    P, P2 = (E['HU'], E['HU2']) if h else (E['PU'], E['PU2'])
    hx = ['--harness=vm-free-search'] if h else []
    return {'H': (P, hx + args + ['--memfn=no-skip-floor']), 'W': (P, hx + args), 'H2': (P2, hx + args + ['--memfn=no-skip-floor']),
            'Wd': (P, hx + args + ['--memfn=no-window-skip'])}


def compile_row(r):
    import u2time_lib as L
    pat = L.unesc(r['pattern_esc']); bad = []; out = os.environ['OUT']
    for a, (p, x) in arm_cmds(r).items():
        rc, err = run_pcrec(p, x, pat, f"{out}/c/{a}/{r['id']}.c")
        if rc:
            bad.append(a)
    if r['texts_of'] == r['id']:
        rc, _ = run_pcrec(os.environ['PU'], ([] if r['args'] == '-' else r['args'].split()) +
                          ['--memfn=no-window-skip', '--memfn=no-walk-vector'], pat, f"{out}/bundle/o/{r['id']}.c")
        if rc:
            bad.append('o')
    return r['id'], bad


def run_pcrec(p, extra, pat, o):
    try:
        q = subprocess.run([p, '-p', 'rx', '--features', 'all', *extra, '-o', o, '--pattern', pat], capture_output=True, timeout=120)
    except subprocess.TimeoutExpired:
        return 124, b'timeout'
    return q.returncode, q.stderr


def near_a(i, pat, args):
    """the rule's `near` for (a): (w b) packed; None where the pattern cannot have it"""
    import u2time_bundle as BU, u2time_lib as L
    out = os.environ['OUT'] + '/bundle'
    src = open(f'{out}/o/{i}.c', encoding='latin-1').read()
    w = L.walk(src)
    if not w or not w['truth']:
        return None
    S = BU.sets(args, pat)
    if not S or not all(S):
        return None
    stop = {x for x in range(256) if w['truth'][x]}
    allpos = set().union(*S)
    ws = sorted(x for x in stop & S[0] if 33 <= x < 127) or sorted(stop & S[0])
    pref = list(b' -.,;:\n') + list(range(33, 127)) + list(range(256))
    bs = [x for x in pref if x not in allpos and x not in stop]
    if not ws or not bs:
        return None
    import ctypes
    so = f'{out}/tmp/{i}.near.so'
    subprocess.run([os.environ.get('CC', 'gcc'), '-O2', '-w', '-shared', '-fPIC', '-I', f'{out}/o', '-o', so, f'{out}/o/{i}.c'],
                   check=True, timeout=300)
    g = ctypes.CDLL(so).rx_search; g.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_void_p]
    for wb in ws[:8]:
        for bb in bs[:8]:
            t = bytes([wb, bb]) * 4096
            if BU.matches(g, t) == 0:
                return t
    return None


def made_row(r):
    import u2time_bundle as BU, u2time_lib as L
    i = r['id']; out = os.environ['OUT'] + '/bundle'
    pat = L.unesc(r['pattern_esc'])
    kept = BU.made(dict(id=i, args=r['args'] if r['args'] != '-' else '-'), pat, open(f'{out}/o/{i}.c', encoding='latin-1').read())
    kept = [k for k in kept if k != 'near']
    nb = near_a(i, pat, r['args'])
    d = f'{out}/b/{i}'
    if os.path.exists(f'{d}/near'):
        os.remove(f'{d}/near')
    if nb is not None:
        os.makedirs(d, exist_ok=True); open(f'{d}/near', 'wb').write(nb); kept.append('near')
    return i, ['t/' + x for x in ('prose', 'log', 'source', 'records', 'short')] + kept


def bundle():
    import multiprocessing
    from multiprocessing import Pool
    multiprocessing.set_start_method('fork', force=True)
    E = os.environ; OUT = E['OUT']; sys.path.insert(0, E['TOOLS'])
    for x in ('c/H', 'c/W', 'c/H2', 'c/Wd', 'bundle/o', 'bundle/t', 'bundle/b', 'bundle/tmp'):
        os.makedirs(f'{OUT}/{x}', exist_ok=True)
    R = rows(); J = int(E.get('J', '4'))
    with Pool(J) as p:
        C = p.map(compile_row, R, chunksize=2)
    refused = {i: b for i, b in C if b}
    for i, b in sorted(refused.items()):
        print('FINDING', i, 'pcrec refused or failed:', ' '.join(b))
    os.environ['TRACE'] = E['PTRACE']; os.environ['PCREC'] = E['PU']
    sys.argv = ['u2time_bundle', 'x', OUT + '/bundle']
    import u2time_bundle  # noqa: F401  (module state: OUT, TMP, TR, CC)
    src = [r for r in R if r['texts_of'] == r['id'] and r['id'] not in refused]
    with Pool(J) as p:
        M = dict(p.map(made_row, src, chunksize=1))
    with open(OUT + '/texts.tsv', 'w') as f:
        for r in R:
            t = M.get(r['texts_of'])
            if t and r['id'] not in refused:
                # a row whose texts are another's (fp_g: fp_n's) reads that row's made texts
                f.write(r['id'] + '\t' + ' '.join(x if x.startswith('t/') else '../' + r['texts_of'] + '/' + x for x in t) + '\n')
    cnt = {}
    for t in M.values():
        for x in t[5:]:
            cnt[x] = cnt.get(x, 0) + 1
    with open(OUT + '/bundle/texts_sha.tsv', 'w') as f:
        for dp, _, fs in sorted(os.walk(OUT + '/bundle/b')):
            for fn in sorted(fs):
                p = os.path.join(dp, fn)
                f.write('%s\t%d\t%s\n' % (os.path.relpath(p, OUT + '/bundle'), os.path.getsize(p), hashlib.sha256(open(p, 'rb').read()).hexdigest()))
        for fn in sorted(os.listdir(OUT + '/bundle/t')):
            p = OUT + '/bundle/t/' + fn
            f.write('t/%s\t%d\t%s\n' % (fn, os.path.getsize(p), hashlib.sha256(open(p, 'rb').read()).hexdigest()))
    print('r68a_bundle COMPLETE rows %d refused %d made texts (%s)' % (len(R), len(refused), ' '.join('%s %d' % kv for kv in sorted(cnt.items()))))


# ------------------------------------------------------------------------------------------------------------------- rows
def mkrows():
    """OUT/rows.tsv: the population's 96 rows (M, N), the fixed point twice (fp_g: groups on the DFA by the harness build;
    fp_n: --no-captures) and the corpus report's moved patterns (moved.tsv, set `moved`; `\\b(\\w\\w)\\b` is fp_n), every one
    `--no-captures` but fp_g. R68A_SMOKE_ROWS=N (the job's --smoke only): the first N of each M stratum and of N, the fixed
    point, one corpus pattern."""
    E = os.environ; OUT = E['OUT']
    L = [l.rstrip('\n').split('\t') for l in open(E['POP'], encoding='latin-1') if l.strip() and not l.startswith('#')]
    pop = [dict(zip(L[0], x)) for x in L[1:]]
    cut = int(E.get('R68A_SMOKE_ROWS', '0'))
    if cut:
        keep = []
        for g, s in [('M', x) for x in ('W/tab', 'R/tab', 'W/cmp', 'R/cmp')] + [('N', 'short'), ('N', 'long')]:
            keep += sorted((r for r in pop if r['group'] == g and r['stratum'] == s), key=lambda r: int(r['rank']))[:cut]
        pop = keep
    fp = '\\\\b(\\\\w\\\\w)\\\\b'
    out = [dict(id=r['id'], kind=r['group'], stratum=r['stratum'], rank=r['rank'], sites='0', builder='pcrec', args='--no-captures',
                texts_of=r['id'], pattern_esc=r['pattern_esc'], w_walk=r['w_walk']) for r in pop]
    mv = [l.rstrip('\n').split('\t') for l in open(E['MOVED'], encoding='latin-1')]
    hdr = mv[1] if mv[0][0].startswith('#') else mv[0]
    mv = [dict(zip(hdr, x)) for x in mv if x and x[0] == 'moved']
    pats = {}
    for r in mv:
        pats.setdefault(r['pattern'], [0, r['W_row']])[0] += 1
    out.append(dict(id='fp_g', kind='FP', stratum='-', rank='0', sites='0', builder='harness', args='-', texts_of='fp_n',
                    pattern_esc=fp, w_walk='table'))
    out.append(dict(id='fp_n', kind='FP', stratum='-', rank='0', sites=str(pats.get(fp, [0])[0]), builder='pcrec', args='--no-captures',
                    texts_of='fp_n', pattern_esc=fp, w_walk='table'))
    k = 0
    for p, (n, w) in sorted(pats.items()):
        if p == fp:
            continue
        k += 1
        if cut and k > 1:
            continue
        out.append(dict(id='cr_%d' % k, kind='CR', stratum='-', rank='0', sites=str(n), builder='pcrec', args='--no-captures',
                        texts_of='cr_%d' % k, pattern_esc=p, w_walk=w))
    cols = ('id', 'kind', 'stratum', 'rank', 'sites', 'builder', 'args', 'texts_of', 'pattern_esc', 'w_walk')
    with open(OUT + '/rows.tsv', 'w', encoding='latin-1') as f:
        f.write('\t'.join(cols) + '\n')
        for r in out:
            f.write('\t'.join(r[c] for c in cols) + '\n')
    print('r68a_rows: %d rows (M %d, N %d, fixed point 2, corpus report %d patterns / %d sites with fp_n)' % (
        len(out), sum(r['kind'] == 'M' for r in out), sum(r['kind'] == 'N' for r in out), sum(r['kind'] == 'CR' for r in out),
        sum(int(r['sites']) for r in out if r['kind'] in ('CR', 'FP'))))


def sizes():
    """OUT/sizes-LEG.tsv: mark F's bytes, the code and constant sections of H's and W's shared objects (placement 0)"""
    import re as _re
    OUT = os.environ['OUT']; lg = sys.argv[2]
    rows_ = [l.split('\t')[0] for l in open(OUT + '/rows.tsv') if l.strip()][1:]
    def sz(p):
        t = subprocess.run(['objdump', '-h', p], capture_output=True, text=True, timeout=120).stdout
        n = 0
        for l in t.splitlines():
            f = l.split()
            if len(f) > 3 and _re.fullmatch(r'\d+', f[0]) and _re.search(r'(^|\.|_)(text|rodata|const|cstring)$', f[1]):
                n += int(f[2], 16)
        return n
    with open('%s/sizes-%s.tsv' % (OUT, lg), 'w') as f:
        f.write('id\tH_bytes\tW_bytes\n')
        for i in rows_:
            h, w = '%s/so/%s/%s.H.0.so' % (OUT, lg, i), '%s/so/%s/%s.W.0.so' % (OUT, lg, i)
            if os.path.exists(h) and os.path.exists(w):
                f.write('%s\t%d\t%d\n' % (i, sz(h), sz(w)))


if __name__ == '__main__':
    {'texts': texts, 'bundle': bundle, 'rows': mkrows, 'sizes': sizes}[sys.argv[1]]()
