"""python3 -I fresh69.py list|check: the FROZEN population of docs/dev/lanes/r69time_rule.md (lane r69list; walk_bound.md rev 3 s3.2).
fresh3.py (lane r67list) with ONLY the hunks s3.2 names; `diff fresh3.py fresh69.py` is the list of them.
list   writes fresh69.tsv: id, src, cmps, pattern_esc, args (`-` default flags | --no-captures), stratum (c1..c4|table|five),
       freq bucket of the stop set (rare|mid|common), its share of the sample bytes in percent, and d w bits (s3.2).
       Reads no time, counts no work.
check  re-reads every excluded list, rebuilds the loop texts, prints one line a list: entries, pattern overlaps, loop-text
       overlaps with fresh3.tsv. Exit 0 only when every overlap is 0, every list has entries, and the plants are caught.
The walk is read from today's emitted text: `_WV(` in the default artifact, and the loop of `--memfn=no-walk-vector` (the
inline spelling); the written compares of a table site come from `no-walk-vector,no-byte-table`. Env: REPO, PCREC, TMP."""
import collections, glob, gzip, hashlib, io, itertools, os, random, re, subprocess, sys, tokenize
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get('REPO', os.path.abspath(HERE + '/../../../..'))
MAIN = '/home/pcrec/projects/pcrec'
PCREC = os.environ.get('PCREC', REPO + '/build/pcrec')
TMP = os.environ.get('TMP', '/var/tmp/pcrec-pcrec/scratch/r69list')
BENCH = '/home/pcrec/projects/pcrec-bench/bench'
SCR = '/var/tmp/pcrec-pcrec/scratch'
sys.path.insert(0, REPO + '/tests/memfn/timing')
import u2time_lib as L

# the refs whose evidence and kit files are read, pinned
REFS = dict(main='c51bc6c0a27c', r67design_d1='8790619974e5', r68design='e8d72c96fac5', loopmend='ceb8b4381406',
            loopmend_mac='20a0d69a6fa5', u2time='6ca3c31b9592', capu4d4='af1d06e556b1', capnight='a7c2614adcfb',
            loopwhy='522004c2e734',
            r67design='09465a29e700', r69design='b100ce22b87e', r69why='a0458d58682e', r447='c03b369acab8',
            r447add='828b6fc71')   # r447add: the commit that adds fixind_rev2.md (c03b369ac does not hold it; s3.2 names it)

# ---------------------------------------------------------------- the loop, read from the emitted C
H = r'rx_mf\d+_'
CMPLOOP = re.compile(r'for \(;;\) \{ while \((?P<b>(?P<h>%s)c(?: [+-] \d+)? < (?P=h)n) && !\((?P<e>.*?)\)\) (?P=h)c\+\+; '
                     r'(?P<rest>if \(!\((?P=h)c(?: \+ \d+)? < (?P=h)n\)\) break; if .*? \{ (?P=h)f = 1; break; \}) (?P=h)c\+\+; \} (?=(?P=h)f \? )' % H)
TABLOOP = re.compile(r'for \(;;\) \{ \{ size_t (?P<h>%s)k = (?P=h)c; while \((?P=h)k(?: [+-] \d+)? < (?P=h)n && !(?P=h)st\[(?P=h)s\[(?P=h)k(?: [+-] \d+)?\]\]\) (?P=h)k\+\+; (?P=h)c = (?P=h)k; \} '
                     r'(?P<rest>if \(!\((?P=h)c(?: \+ \d+)? < (?P=h)n\)\) break; if .*? \{ (?P=h)f = 1; break; \}) (?P=h)c\+\+; \} (?=(?P=h)f \? )' % H)


def loops(text):
    """every byte loop of an OLD artifact, handle stripped (the machine code's spelling, not the site's name)"""
    return {re.sub(H, '', m[0]) for rx in (CMPLOOP, TABLOOP) for m in rx.finditer(text)}


def emit(pat, args, memfn=None):
    o = '%s/e%d.c' % (TMP, os.getpid())
    try:
        os.unlink(o)
    except FileNotFoundError:
        pass
    try:
        rc = L.compile_c(PCREC, args, pat, o, ['--memfn=' + memfn] if memfn else [], timeout=20)[0]
        if rc:
            return None
        return open(o, encoding='latin-1').read()
    except Exception:
        return None


def known_loops_of(pat):
    """(pat, loop texts, stop truth tables) over both argument modes"""
    T, S = set(), set()
    for a in ('-', '--no-captures'):
        src = emit(pat, a, 'no-walk-vector')
        if src is None:
            continue
        T |= loops(src)
        w = L.walk(src)
        if w and w['truth']:
            S.add(bytes(w['truth']))
    return pat, T, S


# ---------------------------------------------------------------- what is already seen
def git(*a, inp=None):
    return subprocess.run(['git', '-C', REPO, *a], input=inp, capture_output=True, check=True).stdout


def tree(ref, *paths):
    out = []
    for l in git('ls-tree', '-r', ref, '--', *paths).decode('utf-8', 'replace').splitlines():
        meta, path = l.split('\t', 1)
        out.append((meta.split()[2], path))
    return out


def blobs(shas):
    r = git('cat-file', '--batch', inp=('\n'.join(shas) + '\n').encode())
    f, out = io.BytesIO(r), {}
    for s in shas:
        n = int(f.readline().split()[2])
        out[s] = f.read(n)
        f.read(1)
    return out


def pylits(b):
    out = []
    try:
        for t in tokenize.tokenize(io.BytesIO(b).readline):
            if t.type == tokenize.STRING:
                try:
                    v = eval(t.string, {})
                except Exception:
                    continue
                out.append(v if isinstance(v, bytes) else v.encode('utf-8'))
    except Exception:
        pass
    return out


def strings(path, b):
    """every string of a file that could be a pattern: lines, tab fields, backtick spans, python literals, each also unescaped"""
    if path.endswith('.gz') and not path.endswith('.tar.gz'):
        try:
            b = gzip.decompress(b)
        except Exception:
            return set()
        path = path[:-3]
    if b'\0' in b[:4096] or len(b) > 8_000_000:
        return set()
    raw = list(pylits(b)) if path.endswith('.py') else []
    for l in b.split(b'\n'):
        l = l.rstrip(b'\r')
        raw.append(l)
        if l.startswith(b'pattern '):
            raw.append(l[8:])
        if b'\t' in l:
            raw.extend(l.split(b'\t'))
        if b'`' in l:
            raw.extend(re.findall(rb'`([^`]+)`', l))
    out = set()
    for x in raw:
        x = x.strip(b' ') if x != b' ' else x
        if not x or len(x) > 600 or b'\n' in x or b'\0' in x:
            continue
        out.add(x)
        if b'\\' in x:
            try:
                out.add(L.unesc(x.decode('latin-1')))
            except Exception:
                pass
    return out


def col(text, i=None, name=None, lax=False):
    """pattern column of a tsv: by index, or by the header's name; `#` lines skipped; unescaped"""
    rows = [l.split(b'\t') for l in text.split(b'\n') if l and not l.startswith(b'#')]
    if name:
        i = rows[0].index(name.encode())
        rows = rows[1:]
    out = set()
    for r in rows:
        if len(r) > i and r[i]:
            try:
                out.add(L.unesc(r[i].decode('latin-1')))
            except UnicodeError:
                if not lax:          # a named list is read whole or not at all; the catch-all keeps the raw text
                    raise
                out.add(r[i])
    return out


def show(ref, path):
    return git('show', '%s:%s' % (REFS[ref], path))


def show_text(ref, path):
    return show(ref, path).decode('latin-1')


def seenT_all(K, oldT):
    return set(oldT).union(*(t for t, _ in K.values()))


def read(p):
    return open(p, 'rb').read()


def named_lists():
    """name -> set of patterns (bytes). Each list the brief names, read by its own columns."""
    D = 'docs/dev/lanes/'
    N = collections.OrderedDict()
    N['fresh'] = col(show('main', D + 'loopwhy_evidence/fresh.tsv'), 3)
    N['fresh2'] = col(show('main', D + 'loopwhy_evidence/fresh2.tsv'), 3)
    N['r68_pop'] = col(show('r68design', D + 'r68design_evidence/r68_pop.tsv'), name='pattern_esc')
    N['findwhy'] = col(show('main', D + 'findwhy_evidence/pop.tsv'), name='pattern_esc')
    s = col(show('main', D + 'loopmend_evidence/sel.tsv'), name='pattern')
    for sha, p in tree(REFS['loopmend'], D + 'loopmend_evidence'):
        if p.endswith('.tsv'):
            b = blobs([sha])[sha]
            head = b.split(b'\n', 1)[0].split(b'\t')
            for nm in (b'pattern', b'pattern_esc'):
                if nm in head:
                    s |= col(b, name=nm.decode())
    N['loopmend'] = s
    s = col(read(SCR + '/loopwhy/tm/u2time_pop.tsv'), name='pattern_esc') | col(read(SCR + '/u2time/run-e280d2219/bundle/rows.tsv'), name='pattern_esc')
    N['u2time'] = s | col(show('u2time', 'tests/memfn/timing/u2time_pop.tsv'), name='pattern_esc')
    N['bench'] = {p for _, p in L.bench_rows(MAIN)[1]}
    s = set()
    for sha, p in tree(REFS['capu4d4'], D + 'capnight_evidence') + tree(REFS['main'], D + 'capnight_evidence'):
        b = blobs([sha])[sha]
        if p.endswith('.gz'):
            b = gzip.decompress(b)
            p = p[:-3]
        if p.endswith('.tsv'):
            rows = b.split(b'\n')
            head = next((r.split(b'\t') for r in rows if r and not r.startswith(b'#')), [])
            if b'pattern_esc' in head:
                s |= col(b, name='pattern_esc')
        elif p.endswith('.txt') and p.endswith('timeset.txt'):
            s |= {L.unesc(m[1].decode('latin-1')) for m in re.finditer(rb'F [0-9.]+ (.*)', b)}
    N['capnight'] = s
    s = set()
    for ref, path in (('r67design', 'docs/design/memfn/walk_loop.md'), ('r68design', 'docs/dev/lanes/r68time_rule.md'),
                      ('main', 'docs/dev/lanes/loopwhy_rule.md'), ('main', 'docs/dev/lanes/loopwhy_report.md'),
                      ('main', 'memfn/docs/requests.md')):
        s |= strings('x.md', show(ref, path))
    N['design'] = s
    N['r67'] = col(show('r69design', D + 'r67list_evidence/fresh3.tsv'), 3)
    s = set()
    for ref in ('r447', 'r447add'):
        for sha, p in tree(REFS[ref], 'docs/dev/reviews'):
            if '2027-01-01-r447-memfn-walkbound-design' in p:
                s |= strings(p, blobs([sha])[sha])
    N['r447'] = s
    s = strings('x.md', show('r69design', 'docs/design/memfn/walk_bound.md'))
    s |= strings('x.md', git('show', '%s:%s' % (REFS['r69why'], D + 'r69why_report.md')))
    s |= strings('x.md', git('show', '%s:%s' % (REFS['r69why'], D + 'r69why_evidence/cause.md')))
    N['r69design'] = s
    return N


def pattern_fields(path, b):
    """the strings of a file that are declared patterns: a tsv column headed pattern/pattern_esc, `pattern ` lines,
    python literals (the lists the lanes' own makers hold); the only strings whose LOOP TEXT is rebuilt"""
    if path.endswith('.gz'):
        try:
            b = gzip.decompress(b)
        except Exception:
            return set()
        path = path[:-3]
    out = set()
    if path.endswith('.tsv'):
        head = next((l.split(b'\t') for l in b.split(b'\n') if l and not l.startswith(b'#')), [])
        for nm in ('pattern', 'pattern_esc'):
            if nm.encode() in head:
                out |= col(b, name=nm, lax=True)
    elif path.endswith('.py'):
        out |= {x for x in pylits(b) if 0 < len(x) <= 120 and b'\n' not in x and b'\0' not in x}
    for l in b.split(b'\n'):
        if l.startswith(b'pattern '):
            out.add(l[8:].rstrip(b'\r'))
    return out


def catch_all():
    """(every string of every *_evidence file and kit file on the pinned refs and the scratch lists, the declared patterns)"""
    want = {}
    for ref in REFS.values():
        for sha, p in tree(ref, 'memfn', 'tests/memfn', 'docs/dev/lanes', 'docs/design/memfn'):
            if (p.startswith(('memfn/', 'tests/memfn/', 'docs/design/memfn/')) or '_evidence/' in p) and 'r67list' not in p and 'r69list' not in p:
                want[sha] = p
    out, pats = set(), set()
    B = blobs(list(want))
    for sha, p in want.items():
        out |= strings(p, B[sha])
        pats |= pattern_fields(p, B[sha])
    for f in glob.glob(SCR + '/loopwhy/*.tsv'):
        out |= strings(f, read(f))
    return out, pats


def old_artifacts():
    """loop texts of the artifacts already timed: loopwhy's and u2time's own .c files"""
    T = set()
    for g in (SCR + '/loopwhy/fresh*/o/*.c', SCR + '/u2time/run-e280d2219/bundle/o/*.c'):
        for f in glob.glob(g):
            T |= loops(open(f, encoding='latin-1').read())
    return T


DESIGNLIKE = ('design', 'r447', 'r69design')


def seen():
    N = named_lists()
    for nm in DESIGNLIKE:
        N[nm] = {p for p in N[nm] if len(p) <= 120}
    strs, decl = catch_all()
    compiled = set().union(decl, *(v for k, v in N.items() if k not in DESIGNLIKE),
                           *({p for p in N[k] if any(c in p for c in b'[\\')} for k in DESIGNLIKE))
    compiled = {p for p in compiled if b'\0' not in p and b'\n' not in p}
    allpats = set().union(strs, compiled, *N.values())
    print('strings', len(allpats), 'compiled for loop text', len(compiled), flush=True)
    empty = (set(), set())
    K = collections.defaultdict(lambda: empty)
    with Pool(8) as q:
        K.update({p: (t, s) for p, t, s in q.imap_unordered(known_loops_of, sorted(compiled), chunksize=64)})
    return N, allpats, K, old_artifacts()


# ---------------------------------------------------------------- candidates
def esc_cls(b):
    ch = chr(b)
    if ch in '\\]^-[':
        return '\\' + ch
    return ch if 33 <= b < 127 else '\\x%02x' % b


def klass(iv):
    return '[' + ''.join(esc_cls(a) if a == b else esc_cls(a) + '-' + esc_cls(b) for a, b in iv) + ']'


def classes(seed=69):
    """random sets of 1..6 intervals: singletons, ranges, open-ended ranges, over text letters, punctuation, controls, high bytes"""
    r = random.Random(seed)
    pools = [list(range(97, 123)), list(range(65, 91)), list(range(48, 58)), [c for c in range(33, 48)] + list(range(58, 65)) + list(range(91, 97)) + list(range(123, 127)),
             list(range(1, 32)), list(range(128, 256)), [32, 10, 9, 101, 116, 97, 111, 105, 110, 115, 114]]
    out = []
    for _ in range(2500):
        k = r.choice((1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6))
        iv = []
        for _ in range(k):
            p = r.choice(pools)
            a = r.choice(p)
            if r.random() < 0.4:
                b = min(a + r.choice((2, 3, 5, 9)), max(p))
                iv.append((a, max(a, b)))
            else:
                iv.append((a, a))
        iv = sorted(set(iv))
        if r.random() < 0.06:
            iv = [(r.choice((128, 160, 192, 224, 240)), 255)]
        out.append(klass(iv))
    # one written compare: every single byte, and every range open at one end
    out += [klass([(c, c)]) for c in range(256)]
    out += [klass([(c, 255)]) for c in range(1, 255)] + [klass([(0, c)]) for c in range(1, 255)]
    return list(dict.fromkeys(out))


# new shapes (none is in fresh.py's two lists); %a is the class, the other letters are fixed
PLAIN = ['%a[A-Z]{2}', '%a{3}[0-9]', '\\b%a[A-Z]', '%a[0-9]{2}\\b', '%a(?=[0-9a-z])', '(?<![0-9A-Z])%a[a-z]', '%a.{2}%a',
         '%a{7}', '%a\\d{3}', '%a[ \\t][A-Z]', '%a{2}[a-z]\\b', '[0-9]{2}%a', '[a-z]%a[0-9]', '%a[^a-z0-9]{3}',
         '(?m)^%a[a-z]{2}', '%a{4}(?![A-Za-z])', '\\B%a[0-9]{2}', '%a\\.%a', '%a[aeiou]{2}', '[A-Z]{2}%a{2}']
GROUPED = ['(%a)[a-z]{2}', '(?:%a){2}([0-9])', '(%a[0-9])\\B', '\\b(%a{3})\\b', '(%a)([A-Z])', '(?<![a-z])(%a{2})[0-9]',
           '(%a)\\s(\\w)', '((%a)%a)[^0-9]', '(%a{5})(?=\\W)', '[a-z](%a)[a-z]', '(%a)(?::)(\\d)', '(?m)(%a{2})$']


def candidates():
    C = []
    seen_p = set()
    for sha, f in sorted((sh, pa) for sh, pa in tree(REFS['main'], 'tests') if pa.endswith('.rxt')):
        for l in blobs([sha])[sha].split(b'\n'):
            if l.startswith(b'pattern '):
                p = l[8:].rstrip(b'\r')
                if p not in seen_p:
                    seen_p.add(p)
                    C.append(('corpus', p))
    r = random.Random(69)
    for cl in classes():
        for args, shapes in (('p', r.sample(PLAIN, 3)), ('g', r.sample(GROUPED, 3))):
            for s in shapes:
                p = s.replace('%a', cl).encode('latin-1')
                if p not in seen_p:
                    seen_p.add(p)
                    C.append(('made', p))
    return C


SAMPLE_REF = ('docs/spec/match_api.md', 'docs/spec/limits.md', 'docs/testing.md', 'third_party/ucd-16.0.0/UnicodeData.txt',
              'third_party/elastic-examples-apache-logs-bc53b584/apache_logs.txt')


def shares():
    """byte shares of a mixed sample at the main pin: prose, log, records in equal parts (the frequency bucket only)"""
    n = 200_000
    tot = collections.Counter()
    for parts in (SAMPLE_REF[:3], SAMPLE_REF[3:4], SAMPLE_REF[4:]):
        b = b''.join(show('main', f) for f in parts)[:n]
        tot.update(b)
    s = sum(tot.values())
    return [tot[i] / s for i in range(256)]


WBOUND = re.compile(r'if \(!\((?P<h>%s)c(?: \+ (?P<k>\d+))? < (?P=h)n\)\) break;' % H)


def window_w(text):
    """w of the FIRST byte loop of an OLD text: the bound the loop tests after its walk (`c < n` gives 0, `c + K < n` gives K); None if unread"""
    ms = sorted((m for rx in (CMPLOOP, TABLOOP) for m in rx.finditer(text)), key=lambda m: m.start())
    if not ms:
        return None
    b = WBOUND.search(ms[0]['rest'])
    return int(b['k'] or 0) if b else None


def bit_class(cmps, truth):
    """R-67's former bit-test class (s3.2): 3 or 4 written compares AND the stop set's members or its non-members within one 64-value span"""
    if cmps not in (3, 4):
        return 0
    for want in (1, 0):
        v = [i for i, t in enumerate(truth) if t == want]
        if v and v[-1] - v[0] < 64:
            return 1
    return 0


def classify(c):
    """(src, pattern) -> row dict or None. A candidate is built with its args: a made plain shape by default flags, a made
    grouped shape and a corpus pattern with capture groups by --no-captures."""
    src, p = c
    args = '--no-captures' if re.search(rb'(?<!\\)\((?!\?[:=!<>#])', p) else '-'
    new = emit(p, args)
    if new is None or '_WV(' not in new:
        return None
    old = emit(p, args, 'no-walk-vector')
    if old is None:
        return None
    w = L.walk(old)
    T = loops(old)
    if not w or w['n'] != 1 or len(T) != 1 or not w['truth']:
        return None
    if w['form'] == 'tab':
        plain = emit(p, args, 'no-walk-vector,no-byte-table')
        v = plain and L.walk(plain)
        if not v or v['form'] != 'cmp' or v['cmps'] < 6:
            return None
        cmps, stratum = v['cmps'], 'table'
    else:
        cmps = w['cmps']
        if cmps > 5:
            return None
        stratum = 'five' if cmps == 5 else 'c%d' % cmps
    wv = window_w(old)
    return dict(src=src, p=p, args=args, cmps=cmps, stratum=stratum, loop=next(iter(T)), stop=bytes(w['truth']),
                d=w['d'] if w.get('d') is not None else '-', w='-' if wv is None else wv, bits=bit_class(cmps, w['truth']))


QUOTA = dict(c1=30, c2=30, c3=30, c4=30, table=60, five=10)


def pick(rows, sh):
    """by sha256 order; a third of each stratum a frequency bucket where the bucket has them; half a half by args where both
    have them; a stop set at most twice a stratum; a loop text once"""
    for r in rows:
        f = sum(s for s, t in zip(sh, r['stop']) if t)
        r['share'] = 100 * f
        r['bucket'] = 'rare' if f < 0.02 else 'mid' if f <= 0.15 else 'common'
    rows.sort(key=lambda r: (hashlib.sha256(b'R-69 draw B 2027' + b'\t' + r['p'] + b'\t' + r['args'].encode('ascii')).hexdigest(), r['p']))
    out, used_loop = [], set()
    for st, q in QUOTA.items():
        pool = [r for r in rows if r['stratum'] == st]
        nstop, got = collections.Counter(), []
        caps = [dict(b=(q + 2) // 3, a=(q + 1) // 2), dict(b=q, a=(q + 1) // 2), dict(b=q, a=q)]   # strict, then relaxed
        for cap in caps:
            for r in pool:
                if len(got) >= q:
                    break
                if r in got or r['loop'] in used_loop or nstop[r['stop']] >= 2:
                    continue
                if sum(x['bucket'] == r['bucket'] for x in got) >= cap['b'] or sum(x['args'] == r['args'] for x in got) >= cap['a']:
                    continue
                got.append(r)
                used_loop.add(r['loop'])
                nstop[r['stop']] += 1
        out += got
    return out


def main_list():
    N, allpats, K, oldT = seen()
    seenT = set(oldT).union(*(t for t, _ in K.values()))
    seenS = set().union(*(s for _, s in K.values()))
    C = [(s, p) for s, p in candidates() if p not in allpats]
    print('seen strings', len(allpats), 'seen loop texts', len(seenT), 'seen stop sets', len(seenS), 'candidates', len(C), flush=True)
    with Pool(8) as q:
        R = [r for r in q.map(classify, C, chunksize=8) if r]
    n0 = len(R)
    R = [r for r in R if r['loop'] not in seenT and r['stop'] not in seenS]
    print('with one byte walk', n0, 'new loop text and new stop set', len(R), flush=True)
    print('available', sorted(collections.Counter(r['stratum'] for r in R).items()))
    out = pick(R, shares())
    with open(HERE + '/fresh69.tsv', 'w', encoding='latin-1') as f:
        for i, r in enumerate(out):
            f.write('g%04d\t%s\t%d\t%s\t%s\t%s\t%s\t%.2f\t%s\t%s\t%d\n' % (i, r['src'], r['cmps'], L.esc(r['p']), r['args'], r['stratum'], r['bucket'], r['share'], r['d'], r['w'], r['bits']))
    for k in ('stratum', 'args', 'bucket', 'src', 'bits'):
        print(k, sorted(collections.Counter(r[k] for r in out).items()))
    print('d or w unread (-):', sum(r['d'] == '-' or r['w'] == '-' for r in out))
    print('short strata:', [(st, q, sum(r['stratum'] == st for r in out)) for st, q in QUOTA.items() if sum(r['stratum'] == st for r in out) < q])
    print('picked', len(out))


def main_check():
    rows = [l.rstrip('\n').split('\t') for l in open(HERE + '/fresh69.tsv', encoding='latin-1')]
    print('rows with d or w unread (-): %d of %d' % (sum('-' in (r[8], r[9]) for r in rows), len(rows)))
    mine = {L.unesc(r[3]) for r in rows}
    my_loops, my_stops = {}, set()
    for r in rows:
        old = emit(L.unesc(r[3]), r[4], 'no-walk-vector')
        T = loops(old)
        assert len(T) == 1, r
        my_loops[r[0]] = next(iter(T))
        my_stops.add(bytes(L.walk(old)['truth']))
    N, allpats, K, oldT = seen()
    bad = 0

    def line(name, pats, loopset):
        p = len(mine & pats)
        t = sum(v in loopset for v in my_loops.values())
        print('%-22s entries %6d | with a loop text %4d | pattern overlaps %d | loop-text overlaps %d' % (name, len(pats), len(loopset), p, t))
        return p + t + (not pats)

    for name, pats in N.items():
        bad += line(name, pats, set().union(set(), *(K[p][0] for p in pats if p in K)))
    bad += line('all evidence + memfn', allpats, set().union(*(t for t, _ in K.values())))
    print('%-22s loop texts %d | loop-text overlaps %d' % ('timed .c artifacts', len(oldT), sum(v in oldT for v in my_loops.values())))
    bad += sum(v in oldT for v in my_loops.values()) + (not oldT)
    stops = set().union(*(s for _, s in K.values()))
    print('stop sets seen %d | stop-set overlaps %d' % (len(stops), len(my_stops & stops)))
    bad += len(my_stops & stops)
    print('own duplicates: pattern %d, loop text %d' % (len(rows) - len(mine), len(rows) - len(set(my_loops.values()))))
    bad += len(rows) - len(mine) + len(rows) - len(set(my_loops.values()))
    # the control: a pattern of a named list, planted into the population, must be seen by both comparisons
    plant = caught = 0
    for name, pats in N.items():
        for p in sorted(pats):
            if p in K and K[p][0]:
                plant += 1
                _, t, _ = known_loops_of(p)
                caught += (p in pats) and bool(t & set().union(*(K[q][0] for q in pats if q in K)))
                break
    print('plants: %d lists have a loop text, %d planted patterns caught' % (plant, caught))
    bad += plant - caught + (plant == 0)
    # R-67's nine r69why ids (and every fresh3 row): excluded by pattern, by loop text and by stop set
    f3 = [l.rstrip('\n').split('\t') for l in show_text('r69design', 'docs/dev/lanes/r67list_evidence/fresh3.tsv').splitlines()]
    nine = [r for r in f3 if r[0] in ('g0018', 'g0023', 'g0033', 'g0034', 'g0038', 'g0042', 'g0049', 'g0059', 'g0075')]
    pn = [L.unesc(r[3]) for r in nine]
    kn = [known_loops_of(p) for p in pn]
    print('r67 list: %d patterns; r69why\'s nine ids: %d in the exclusion strings, %d by loop text, %d by stop set' % (
        len(f3), sum(p in allpats for p in pn), sum(bool(t) and t <= seenT_all(K, oldT) for _, t, _ in kn), sum(bool(s) and s <= stops for _, _, s in kn)))
    bad += len(nine) != 9 or not all(p in allpats for p in pn)
    x = L.unesc(f3[0][3])
    _, xt, xs = known_loops_of(x)
    plants = (('pattern', x in allpats), ('loop text', bool(xt) and xt <= seenT_all(K, oldT)), ('stop set', bool(xs) and xs <= stops))
    for what, ok in plants:
        print('plant: one row of fresh3.tsv put into the drawn list is caught by %s: %s' % (what, 'CAUGHT' if ok else 'MISSED'))
        bad += not ok
    bad += plant < 10
    print('CHECK', 'PASS' if not bad else 'FAIL %d' % bad)
    return 1 if bad else 0


SCRATCH = (SCR + '/loopwhy/tm/u2time_pop.tsv', SCR + '/u2time/run-e280d2219/bundle/rows.tsv', SCR + '/loopwhy/*.tsv',
           SCR + '/loopwhy/fresh*/o/*.c', SCR + '/u2time/run-e280d2219/bundle/o/*.c')


def scratch_counts():
    """print each scratch dependency's entry count; True when every one has entries"""
    ok = True
    for g in SCRATCH:
        n = len(glob.glob(g))
        print('scratch %-72s entries %d' % (g, n))
        ok &= n > 0
    if not ok:
        print('STOP: a scratch dependency is missing or empty; the list is never drawn against a shrunk exclusion set (finding to main)')
    return ok


if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True)
    if not scratch_counts():
        sys.exit(3)
    sys.exit(main_check() if sys.argv[1] == 'check' else main_list())
