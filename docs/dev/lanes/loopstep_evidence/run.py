"""loopstep: units, programs, checks, timing.   python3 -B run.py COMMAND ..   (env J: processes for the build commands; J4=1: only the byte-loop landmark walks, arms j2 j3 j4)
  pick CENSUSDIR                  -> units.tsv here: one row a distinct search function that a mend moves (groups off or default), its texts' words
  answers TREE OUT                every unit, one program with every form, every text from every start and every loop, against libpcre2
  build TREE OUT gcc|clang        the timed units (`timed` in units.tsv, and the 17), 16 code layouts each
  relink OUT CC y|z [ID,ID]     the same objects under another driver (y direct calls, z the twin first)
  time OUT gcc|clang [LAYOUTS [ID,ID]]    core 6, one process at a time, thread 14 watched   -> OUT/times.<cc>.tsv
Arms: ta today, tb the same under another name (the noise), t1..t4, j1..j3 (forms.py). Built on lane capnight's driver, patched below:
kind h = the text cut into subjects of 8 to 40 bytes, find-all in each; a program without groups checks the span only; utf8 texts may be cut anywhere."""
import collections, csv, hashlib, json, os, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import forms
ROOT = os.path.abspath(H + '/../../../..'); L = 16; NT = '/var/tmp/pcrec-pcrec/scratch/r68a/run-x86-gcc-O2-86e0f37e2/bundle/t/'; NAT = ('prose', 'log', 'source', 'records')
D4 = '/home/pcrec/projects/pcrec/worktrees/capu4d4/build/pcrec-harness'; FOX = (b'the quick brown fox jumps over lazy dogs and then it was gone into the wild ' * 60)[:4000]
NAMED = (('q1', '6142,626243', r'\p{Lowercase}+\p{Uppercase}'), ('q2', '61636462,616262', r'(?:a(?!b)|ab)(?:cd){0,3}b'))   # seen before: the premise
un = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1')
rows = lambda f: list(csv.DictReader(open(f, encoding='latin-1'), delimiter='\t', quoting=3))
def tool(*a, **k):
    q = subprocess.run(a, capture_output=True, timeout=600, **k)
    if q.returncode: raise RuntimeError('%s rc %d: %s' % (os.path.basename(a[0]), q.returncode, (q.stdout + q.stderr).decode('latin-1')[-400:]))
    return q.stdout.decode('latin-1')
def body(t):   # the function that holds the scan or the walk, without comments
    m = forms.FL.search(t) or re.search('size_t lmwalk_reach', t); a = t.rindex('\n{\n', 0, m.start()); a = t.rindex('\n', 0, a) + 1; return re.sub(r'//.*|/\*.*?\*/', '', t[a:t.index('\n}\n', a)], flags=re.S)
def pick(cen):
    os.environ.update(BASE='-', TRIAL='-', SCR='/nonexistent'); sys.path.insert(0, H + '/../capdesign_evidence'); sys.argv = ['losses.py', '', NT + 'prose']; import losses as X
    U = {}
    for r in rows(cen + '/census.tsv'):
        k = 'T' * (r['W'] != '0') or 'J' * (r['nj'] != '0')
        if not k: continue
        b = body(open(f"{cen}/c/{r['text']}.c", encoding='latin-1').read()); i = k + hashlib.sha256((r['enc'] + b).encode()).hexdigest()[:9]; h = hashlib.sha256((r['pattern_esc'] + r['enc'] + r['icase'] + r['set']).encode()).hexdigest()
        u = U.setdefault(i, dict(id=i, n_def=0, n_nocap=0, h='~')); u['n_' + r['set']] += 1
        if h < u['h']: u.update(h=h, set=r['set'], enc=r['enc'], icase=r['icase'], shape=r['shape'] if k == 'T' else ('byte-loop' if 'landmark_position' in r['loops'] else 'memchr'), W=r['W'], prefilter=r['prefilter'], pattern_esc=r['pattern_esc'])
    SUB = collections.defaultdict(list)   # the quoted subjects under each pattern line of the corpus
    import glob, codecs
    for f in glob.glob(ROOT + '/tests/**/*.rxt', recursive=True):
        p = None
        for l in open(f, encoding='latin-1'):
            m = re.match(r'\s*pattern(-esc)?\s+(.*?)\s*$', l)
            if m: p = m[2].encode('latin-1'); p = X.F.dec(m[2].strip('"')) if m[1] else p; continue
            if p: SUB[p] += [codecs.decode(q.encode('latin-1'), 'unicode_escape').encode('latin-1', 'ignore') for q in re.findall(r'"((?:[^"\\]|\\.)*)"', l) if not re.search(r'\\(?:x(?![0-9a-fA-F]{2})|[uUN])|\\$', q)]
    def words(u):
        pat, utf, fl = un(u['pattern_esc']), u['enc'] == 'utf8', 'i' * (u['icase'] == '1')
        try:
            P = X.oracle.Pcre2(pat, fl, utf, pat.count(b'(')); a, _, f = X.texts(P, pat, fl, utf)
            if not a:
                see = {}
                for t in SUB[pat] + [open(NT + n, 'rb').read()[:65536] for n in NAT]:
                    at = 0
                    while len(see) < 8 and (m := X.F.pmatch(P, t, at, 0)) and m[0][1] > m[0][0]: see.setdefault(t[max(0, m[0][0] - (m[0][0] > 0)):m[0][1] + 1], 0); at = m[0][1]
                a = sorted(see, key=lambda w: (len(w), w)); u['note'] = 'words from subjects' if a else 'none'
        except Exception as e: a, f = [], None; u['note'] = repr(e)[:60].replace('\t', ' ')
        return dict(u, fill=f.hex() if f else '-', words=','.join(w.hex() for w in a[:8] if len(w) <= 200) or '-')
    R = [words(u) for u in sorted(U.values(), key=lambda u: u['id'])]; n = 0
    for u in sorted(R, key=lambda u: u['id']):
        u['timed'] = 'y' if u['id'][0] == 'J' or n < 80 else 'n'; n += u['id'][0] == 'T'
    k = 'id timed set enc icase shape W prefilter n_def n_nocap fill words note pattern_esc'.split(); open(H + '/units.tsv', 'w', encoding='latin-1').write('\n'.join(['\t'.join(k)] + ['\t'.join(str(u.get(c, '-')) for c in k) for u in R]) + '\n')
    print('units', collections.Counter((u['id'][0], u['shape'], u['timed']) for u in R)); print('no words', sum(u['words'] == '-' for u in R), 'no fill', sum(u['fill'] == '-' for u in R), 'notes', collections.Counter(u.get('note') for u in R))
def drv(out):
    s = open(H + '/../capnight_evidence/drv.c').read()
    def r(a, b): nonlocal s; assert s.count(a) == 1, a; s = s.replace(a, b)
    r('static long unit(char kind,', '''#define PIECE(i) (on(t, z, b + 8 + (size_t)(i) * 7 % 33) - b)   /* a cut stands at a character's start */
UNIT u_h(int a, const unsigned char *t, size_t z, long k) { S *f = A[a].s; long h = 0; sp o[NC]; while (k--) for (size_t b = 0, i = 0, n; b + 44 <= z; b += n, i++) { const unsigned char *s = t + b; n = PIECE(i); for (size_t p = 0; p <= n && f(s, n, p, o) > 0; p = STEP(o)) h += o[0][1] + 1; } return h; }
static long unit(char kind,'''); r("switch (kind) { case 's'", "switch (kind) { case 'h': return u_h(a, s, n, k); case 's'")
    r('if (ng + 1 != NC) {', 'if (NC == 1) ng = 0; if (ng + 1 != NC) {'); r('(utf ? PCRE2_UTF : 0)', '(utf ? PCRE2_UTF | PCRE2_MATCH_INVALID_UTF : 0)'); r('buf[1 << 17]', 'buf[1 << 19]')
    r('sp o[NC]; long m = 0, calls = 0;', '''sp o[NC]; long m = 0, calls = 0;
    if (kind == 'h') { for (size_t b = 0, i = 0, z = n, e; b + 44 <= z; b += e, i++) { const char *nm = t; { const unsigned char *t = s; e = PIECE(i); } unsigned char *q = malloc(e); memcpy(q, s + b, e); m += check(nm, 'e', q, e, every); free(q); }
        long h = unit(kind, 0, s, n, 3); for (int a = 1; a < NA; a++) if (unit(kind, a, s, n, 3) != h) { printf("BAD %s %s: the caller's sum differs\\n", A[a].n, t); exit(3); } return m; }''')
    r('for (size_t p = 0; p <= n && every; p = after(s, n, p))', 'for (size_t p = 0; p <= n && every; p = utf && !p ? on(s, n, 1) : after(s, n, p))'); r('strchr("eclr", k)) for (size_t p = 0; p <= n && A[0]', 'strchr("eclr", k)) for (size_t p = 0; p <= n && A[0]')
    r('unsigned char *s = malloc(n + 1); memcpy(s, buf, n);', 'unsigned char *s = malloc(n ? n : 1); memcpy(s, buf, n);'); open(out + '/drv.c', 'w').write(s)
def direct(out):   # drv2.c: every arm has its own copy of each timed loop with a DIRECT call (one shared indirect call favours the arm it saw first)
    s = open(out + '/drv.c').read(); a = 'static long unit(char kind, int a,'; assert s.count(a) == 1; i = s.index(a); e = s.index('\n}\n', i) + 3
    new = """#define TM static long __attribute__((noinline, aligned(64)))
#define X(P) TM P##_ts(const unsigned char *s, size_t n, long k) { long h = 0; sp o[NC]; while (k--) if (P##_search(s, n, 0, o) > 0) h += o[0][1] + 1; return h; } \\
TM P##_te(const unsigned char *s, size_t n, long k) { long h = 0; sp o[NC]; while (k--) for (size_t p = 0; p <= n && P##_search(s, n, p, o) > 0; p = STEP(o)) h += o[0][1] + 1; return h; } \\
TM P##_th(const unsigned char *t, size_t z, long k) { long h = 0; sp o[NC]; while (k--) for (size_t b = 0, i = 0, n; b + 44 <= z; b += n, i++) { const unsigned char *s = t + b; n = PIECE(i); for (size_t p = 0; p <= n && P##_search(s, n, p, o) > 0; p = STEP(o)) h += o[0][1] + 1; } return h; }
#include "arms.h"
#undef X
typedef long TF(const unsigned char *, size_t, long);
#define X(P) { P##_ts, P##_te, P##_th },
static TF *const TT[][3] = {
#include "arms.h"
};
#undef X
static long unit(char kind, int a, const unsigned char *s, size_t n, long k) { return TT[a][kind == 's' ? 0 : kind == 'e' ? 1 : 2](s, n, k); }
"""
    open(out + '/drv2.c', 'w').write(s[:i] + new + s[e:])
def relink(out, cc, mode, only=None):   # mode y: drv2.c; mode z: drv.c with the twin named first. Same objects, same placements as x0..x15 -> y0.. / z0..
    if mode == 'y': direct(out)
    U = [u for u in units(True) if os.path.exists(f"{out}/{cc}/{u['id']}/args.json") and (not only or u['id'] in only.split(','))]
    def go(u):
        d = f"{out}/{cc}/{u['id']}"; m = json.load(open(d + '/args.json')); arms = re.findall(r'X\((\w+)\)', open(d + '/arms.h').read()); q = f'{d}/{mode}inc'; os.makedirs(q, exist_ok=True)
        o2 = ['tb', 'ta'] + arms[2:] if mode == 'z' else arms; open(q + '/arms.h', 'w').write(''.join('X(%s)\n' % a for a in o2))
        tool('gcc', '-O2', '-w', *(['-DUTF8'] if '8' in m['flags'] else []), '-I', q, '-I', d, '-c', out + ('/drv2.c' if mode == 'y' else '/drv.c'), '-o', q + '/drv.o')
        for j in range(L):
            R = random.Random('%s %d' % (u['id'], j)); o = arms[:]; R.shuffle(o); x = []
            for n, a in enumerate(arms): open(f'{q}/pad_{a}.s', 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (16 * ((j + n * (j // 4)) % 4) + 64 * R.randrange(256)))
            for a in o: x += [f'{q}/pad_{a}.s', f'{d}/{a}.o']
            tool('gcc', q + '/drv.o', *x, '-o', f'{d}/{mode}{j}', '-lpcre2-8', '-z', 'noexecstack')
        tool(f'{d}/{mode}0', 'check', m['flags'], m['pat'], '0', *m['args'])
    with ThreadPoolExecutor(int(os.environ.get('J', '8'))) as ex: n = len(list(ex.map(go, U)))
    print('relink', cc, mode, 'COMPLETE programs', n)
def texts(u, nat):
    fill = bytes.fromhex(u['fill']) if u['fill'] != '-' else None; ws = [bytes.fromhex(x) for x in u['words'].split(',')] if u['words'] != '-' else []; T = {}
    if nat:
        for n in NAT: T[n] = ('e', open(NT + n, 'rb').read()[:1 << (18 if u['id'][0] == 'p' else 17)])
    if fill: T['none'] = ('s', fill * 4096)
    T['fox'] = ('s', FOX); T['shfox'] = ('h', FOX); T['shmix'] = ('h', open(NT + 'short', 'rb').read()[:4096])
    if ws: d = (b''.join(w + (fill or b' ') for w in ws) * 4096)[:4096]; T['dense'] = ('e', d); T['shdense'] = ('h', d)
    if ws and not nat: R = random.Random(u['id']); dec = 'utf8' if u['enc'] == 'utf8' else 'latin-1'; c = sorted(set(b''.join(ws).decode(dec, 'ignore')) | set(' \n')); T['rnd'] = ('h', ''.join(R.choice(c) for _ in range(2048)).encode(dec)[:2048].decode(dec, 'ignore').encode(dec)); T['tail'] = ('e', b''.join((fill or b' ') * 3 + w.decode(dec, 'ignore')[:-1].encode(dec) for w in ws)[:400].decode(dec, 'ignore').encode(dec))
    if not nat: T = {n: (k, b[:1024 if k == 's' else 2048]) for n, (k, b) in T.items()}
    if u['enc'] == 'utf8': T = {n: (k, b.decode('utf8', 'ignore').encode()) for n, (k, b) in T.items()}
    return T
def program(d, u, cc, tree, nat, layouts, every):
    os.makedirs(d); pat = un(u['pattern_esc']); x17 = u['id'][0] == 'p'; k = u['id'][0]
    c = [D4, '--memfn=no-window-search'] if x17 else [tree + '/build/pcrec']; c += ['--no-captures'] * (u['set'] == 'nocap') + ['-i'] * (u['icase'] == '1') + ['-e', 'utf8'] * (u['enc'] == 'utf8')
    gen = lambda a: (tool(*c, '-p', a, '--features', 'all', '-o', f'{d}/{a}.c', '--pattern', pat), open(f'{d}/{a}.c', encoding='latin-1').read())[1]
    t = gen('ta'); fs = []
    if forms.FL.search(t): fs += ['T1', 'T2', 'T3', 'T4']
    if 'size_t lmwalk_reach' in t: fs += ['J1', 'J2', 'J3'] if re.search(r'\) landmark_position\+\+;', t) else ['J3']
    if os.environ.get('J4'): fs = ['J2', 'J3', 'J4'] if 'J2' in fs else []   # the byte loops only
    gen('tb'); arms = ['ta', 'tb']
    for f in fs:
        s = forms.F[f](gen(f.lower()))
        if s is None: continue
        open(f'{d}/{f.lower()}.c', 'w', encoding='latin-1').write(s); arms.append(f.lower())
    if len(arms) == 2: raise RuntimeError('no form applies')
    for a in arms: tool(cc, '-O2' if nat else '-O1', '-w', '-c', f'{d}/{a}.c', '-o', f'{d}/{a}.o')
    open(d + '/arms.h', 'w').write(''.join('X(%s)\n' % a for a in arms)); fl = ('i' * (u['icase'] == '1') + '8' * (u['enc'] == 'utf8')) or '-'
    tool('gcc', '-O2', '-w', *(['-DUTF8'] if '8' in fl else []), '-I', d, '-c', os.path.dirname(d) + '/../drv.c', '-o', d + '/drv.o')
    T = texts(u, nat); args = []
    for n, (kind, b) in T.items(): open(f'{d}/{n}.txt', 'wb').write(b); args += [n, kind, f'{d}/{n}.txt']
    for j in range(layouts):
        R = random.Random('%s %d' % (u['id'], j)); o = arms[:]; R.shuffle(o); x = []
        for n, a in enumerate(arms): open(f'{d}/pad_{a}.s', 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (16 * ((j + n * (j // 4)) % 4) + 64 * R.randrange(256)))
        for a in o: x += [f'{d}/pad_{a}.s', f'{d}/{a}.o']
        tool('gcc', d + '/drv.o', *x, '-o', f'{d}/x{j}', '-lpcre2-8', '-z', 'noexecstack')
    small = [y for z in range(0, len(args), 3) if args[z] not in NAT for y in args[z:z + 3]]; out = tool(d + '/x0', 'check', fl, pat.hex(), '0', *args)
    if every: tool(d + '/x0', 'check', fl, pat.hex(), '1', *small)
    json.dump(dict(flags=fl, pat=pat.hex(), args=args), open(d + '/args.json', 'w')); return ' '.join(arms[2:]) + ' | ' + ' '.join('%s:%s' % m for m in re.findall(r'(\w+) (\d+);', out))
def units(timed):
    R = rows(H + '/units.tsv'); R = [u for u in R if u['timed'] == 'y'] if timed else R
    if os.environ.get('J4'): R = [u for u in R if u['shape'] == 'byte-loop' and u['id'][0] == 'J']
    return R + [dict(r, set='def', enc='byte', icase='0') for r in rows(H + '/../grouprest_evidence/set17.tsv')] + [dict(id=i, set='def', enc='byte', icase='0', shape='named', fill='20', words=w, pattern_esc=q.replace('\\', '\\\\')) for i, w, q in NAMED]
def build(tree, out, cc, nat=True, layouts=L):
    os.makedirs(f'{out}/{cc}'); drv(out); red = 0; U = units(nat); C = collections.Counter()
    def go(u):
        try: return program(f"{out}/{cc}/{u['id']}", u, cc, tree, nat, layouts, True)
        except Exception as e: return 'RED ' + (str(e) or repr(e)).replace('\n', ' ')[:400]
    with ThreadPoolExecutor(int(os.environ.get('J', '8'))) as ex:
        for u, x in zip(U, ex.map(go, U)):
            print(cc, u['id'], u['pattern_esc'][:40], x, flush=True); red += x.startswith('RED'); C.update(x.split(' | ')[0].split() if '|' in x else [])
    print('build', cc, 'COMPLETE programs', len(U), 'red', red, dict(C)); return red
def busy(): v = [int(x) for l in open('/proc/stat') if l.startswith('cpu14 ') for x in l.split()[1:9]]; return sum(v) - v[3] - v[4], sum(v)
def timeit(out, cc, n=L, only=None, exe='x', skip='', tag=None):   # skip: texts left out, as fox,none
    d = f'{out}/{cc}'; ids = sorted(i for i in os.listdir(d) if os.path.exists(f'{d}/{i}/args.json') and (not only or i in only.split(','))); bad = void = 0; t0 = time.time()
    with open(f'{out}/{tag or ("premise" if only else "times")}.{cc}.tsv', 'w') as f:
        for j in range(int(n)):
            for go in range(3):
                b0 = busy(); T = ''
                for i in ids if j % 2 else ids[::-1]:
                    a = json.load(open(f'{d}/{i}/args.json')); a['args'] = [y for z in range(0, len(a['args']), 3) if a['args'][z] not in skip.split(',') for y in a['args'][z:z + 3]]; q = subprocess.run(['gnutimeout', '120', 'setarch', '-R', 'taskset', '-c', '6', f'{d}/{i}/{exe}{j}', 'time', a['flags'], a['pat'], str(j), '5', '2.5e5', *a['args']], capture_output=True, text=True)
                    bad += q.returncode != 0; T += ''.join(f'{i}\t{j}\t{l}\n' for l in q.stdout.splitlines())
                b1 = busy(); w = (b1[0] - b0[0]) / max(1, b1[1] - b0[1]); print(cc, 'layout', j, 'thread 14 busy %.3f' % w, '%.0f s' % (time.time() - t0), flush=True)
                if w <= .10: f.write(T); break
            else: void += 1; print('VOID layout', j)
    print('time', cc, 'COMPLETE programs', len(ids) * int(n), 'bad', bad, 'void', void); return bad + void
if __name__ == '__main__':
    a = sys.argv[1:]
    sys.exit(bool({'pick': pick, 'answers': lambda t, o: build(t, o, 'gcc', False, 1), 'build': build, 'time': timeit, 'relink': relink}[a[0]](*a[1:])))
