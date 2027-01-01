"""r71t: R-71's timing job, the WRITER (docs/dev/lanes/r71time_rule.md; the reader is r71t_read.py). DERIVED from R-70's
r70t.py (docs/dev/lanes/r70_evidence/time/; `diff` the two files): the same driver, texts, placements and timed path; the
arms are R-71's (the old text against exp1, the lever), the population is R-70's 556 rows plus R-71's 128 fresh rows, and
the stub variable is R71T_STUB.

  python3 -I r71t.py units                       -> pop.tsv here: R-70's frozen 556 rows VERBATIM (its pop.tsv, fill and
                                                    words included), then the 128 fresh rows (../fresh71.tsv,
                                                    ../fresh71_i.tsv, gen_pop71.py), each with its fill and words
  python3 -I r71t.py texts OUT                   the natural texts (r67list's texts3.py, its pinned commit) into OUT/t/
  python3 -I r71t.py build OUT CC [LAYOUTS [IDS]]  one leg's programs: per row the arms ta (B, the default: the old
                                                    text), tb (B2, the default again: the null) and tn (E, exp1: the
                                                    lever `--memfn=walk-rotated`), the census (B's text is E's with the
                                                    rotated line written back; E holds it exactly once),
                                                    the answers (every arm against libpcre2), LAYOUTS code placements
  python3 -I r71t.py time OUT CC [LAYOUTS]       the timed path -> OUT/CC/times.tsv, OUT/CC/shared.txt, OUT/CC/leg.txt
  python3 -I r71t.py stubtime OUT CC [LAYOUTS]   the timed path with R71T_STUB's figures (the reader's selftest only)
  python3 -I r71t.py wall OUT CC                 R-5: the timed path in full, ONLY its wall seconds printed; the figures go
                                                    to OUT/CC/wall_times.tsv, which nothing reads (the job deletes it)

Every arm has its own copy of each timed loop and is called DIRECTLY (loopstep amendment 1; the driver is loopstep's
drv2.c, lane capnight's drv.c patched; ported here to the Mac: no cycle counter off Linux, so a Mac figure is 0 and the
Mac runs only `wall`). R71T_STUB (the reader's selftest only): cycles a byte by arm, text and layout
(`ta=1.0,tb=1.0,tn=1.0,tn@prose=1.5,tn@prose@0=1.5`; a later matching entry wins).
A leg is one compiler. Each leg writes its own dir; shared.txt holds ONLY the fields both legs must agree on."""
import csv, hashlib, json, os, platform, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

H = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(H); LANES = os.path.dirname(E)
ROOT = os.path.abspath(os.path.join(LANES, '../../..')); sys.path.insert(0, os.path.join(LANES, 'loopstep_evidence'))
import run as LS   # loopstep's run.py: its drv() and direct() (capnight's driver, patched), never its paths
LINUX = platform.system() == 'Linux'; L = 16; NAT = ('prose', 'log', 'source', 'records')
TEXTS = NAT + ('none', 'dense', 'shfox', 'shmix', 'shdense')   # the judged texts (the rule's "Texts"); `fox` is left out
FOX = LS.FOX
ROT = re.compile(r'^( *)if \(__builtin_expect\((.*), 1\)\) do (landmark_position)\+\+; while \(\2\);$', re.M)   # exp1
POPF = os.path.join(H, 'pop.tsv'); POP70 = os.path.join(LANES, 'r70_evidence/time/pop.tsv'); LEVER = '--memfn=walk-rotated'
RULE = os.path.join(LANES, 'r71time_rule.md')
un = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1')
rows = lambda f: list(csv.DictReader(open(f, encoding='latin-1'), delimiter='\t', quoting=3))
sha = lambda b: hashlib.sha256(b).hexdigest()
PCRE_I = [] if LINUX else ['-I/opt/homebrew/include']; PCRE_L = ['-lpcre2-8'] + ([] if LINUX else ['-L/opt/homebrew/lib'])
TIMEOUT = 'gnutimeout' if LINUX and subprocess.run(['sh', '-c', 'command -v gnutimeout'], capture_output=True).returncode == 0 else 'timeout'


def tool(*a, **k):
    q = subprocess.run(a, capture_output=True, timeout=900, **k)
    if q.returncode:
        raise RuntimeError('%s rc %d: %s' % (os.path.basename(a[0]), q.returncode, (q.stdout + q.stderr).decode('latin-1')[-400:]))
    return q.stdout.decode('latin-1')


def pcre2():
    import importlib.util
    os.environ.setdefault('PCREC_PCRE2_PATH', '' if LINUX else '/opt/homebrew/lib/libpcre2-8.dylib')
    if not os.environ['PCREC_PCRE2_PATH']: del os.environ['PCREC_PCRE2_PATH']
    s = importlib.util.spec_from_file_location('p2', os.path.join(ROOT, 'docs/design/eng_brep_measurements/probes/pcre2_ctypes.py'))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


# ---- the population ------------------------------------------------------------------------------------------------
def fill_words(p2, pat, icase, utf8, nat):
    """fill: the first of loopstep's bytes the pattern does not match in 64 of it; words: up to 8 distinct non-empty
    matches (<= 200 bytes) found in the natural texts' first 64 KB, shortest first; if there are none, matches in up to 4000
    random strings of 64 bytes seeded by the pattern (7 in 10 bytes from the pattern's own bytes and its a-z ranges, the rest
    printable ASCII, tab, newline; two UTF-8 letters at utf8)"""
    o = (0x00000008 if icase else 0) | (p2.PCRE2_UTF if utf8 else 0)
    rx = p2.Compiled(pat, o); fill = None
    for c in b" ~Q7,x\n;":
        if rx.search(bytes([c]) * 64) is None: fill = bytes([c]); break
    seen = {}
    for t in nat:
        at = 0
        while len(seen) < 64 and at <= len(t):
            try: m = rx.search(t, at)
            except Exception: break
            if not m: break
            (a, b), _ = m
            if b > a and b - a <= 200: seen.setdefault(t[a:b], 0)
            at = b if b > a else a + 1
    if not seen:   # none in the natural texts: seeded random strings over printable ASCII (and two UTF-8 letters)
        R = random.Random(pat); al = [bytes([c]) for c in range(32, 127)] + [b'\n', b'\t'] + ([b'\xc3\xa9', b'\xc3\x89'] if utf8 else [])
        own = [bytes([c]) for c in pat if 32 < c < 127] + [bytes([c]) for x, y in re.findall(rb'(\w)-(\w)', pat) for c in range(x[0], y[0] + 1)]
        for _ in range(4000):
            t = b''.join(R.choice(own if own and R.random() < .7 else al) for _ in range(64)); at = 0
            while at <= len(t):
                m = rx.search(t, at)
                if not m: break
                (a, b), _ = m
                if b > a: seen.setdefault(t[a:b], 0)
                at = b if b > a else a + 1
            if len(seen) >= 8: break
    ws = sorted(seen, key=lambda w: (len(w), w))[:8]
    return (fill.hex() if fill else '-'), (','.join(w.hex() for w in ws) or '-')


def units():
    """pop.tsv: R-70's pop.tsv rows VERBATIM (556: the 14, fresh, fresh_i, the corpus movers, with R-70's own fill and
    words), then R-71's fresh rows (fresh71.tsv as src `fresh71`, fresh71_i.tsv as `fresh71_i`), each with its fill and
    words by R-70's fill_words; a fresh row equal to an earlier row by (set, enc, icase, pattern) is a STOP (gen_pop71.py
    draws unseen patterns only, so none can be)."""
    p2 = pcre2(); T = os.environ.get('R71T_TEXTS') or sys.exit('units: R71T_TEXTS=<texts dir> (r71t.py texts)')
    nat = [open(os.path.join(T, n), 'rb').read()[:65536] for n in NAT]
    k = 'id src set enc icase fill words also pattern_esc'.split()
    R = rows(POP70); assert len(R) == 556 and sha(open(POP70, 'rb').read()) == '8d1a30129ffb6f0513f900e6b2b8bd1972e565a789a86fe669785bd8613cbc1b'
    key = {(r['set'], r['enc'], r['icase'], un(r['pattern_esc'])) for r in R}; ids = {r['id'] for r in R}
    for f, src in (('fresh71.tsv', 'fresh71'), ('fresh71_i.tsv', 'fresh71_i')):
        for u in rows(os.path.join(E, f)):
            fl = u['flags'].split() if u['flags'] != '-' else []
            st = 'nocap' if '--no-captures' in fl else 'def'; enc = 'utf8' if 'utf8' in fl else 'byte'; ic = '1' if '-i' in fl else '0'
            kk = (st, enc, ic, un(u['pattern_esc']))
            if kk in key or u['id'] in ids: sys.exit('units: STOP: fresh row %s repeats an earlier row' % u['id'])
            try: fw = fill_words(p2, un(u['pattern_esc']), ic == '1', enc == 'utf8', [x.decode('utf8', 'ignore').encode() if enc == 'utf8' else x for x in nat])
            except Exception: fw = ('-', '-')
            R.append(dict(id=u['id'], src=src, set=st, enc=enc, icase=ic, fill=fw[0], words=fw[1], also='-', pattern_esc=u['pattern_esc']))
            key.add(kk); ids.add(u['id'])
    open(POPF, 'w', encoding='latin-1').write('\n'.join(['\t'.join(k)] + ['\t'.join(r[c] for c in k) for r in R]) + '\n')
    import collections
    print('units: %d rows %s no-words %d no-fill %d -> pop.tsv sha256 %s' % (len(R), dict(collections.Counter(r['src'].split(':')[0] for r in R)),
          sum(r['words'] == '-' for r in R), sum(r['fill'] == '-' for r in R), sha(open(POPF, 'rb').read())))


def texts(out):
    os.makedirs(out + '/t', exist_ok=True)
    print(tool(sys.executable, '-I', os.path.join(LANES, 'r67list_evidence/texts3.py'), ROOT, out + '/t'), end='')


def text_set(u, tdir):
    fill = bytes.fromhex(u['fill']) if u['fill'] != '-' else None; ws = [bytes.fromhex(x) for x in u['words'].split(',')] if u['words'] != '-' else []; T = {}
    for n in NAT: T[n] = ('e', open(os.path.join(tdir, n), 'rb').read()[:1 << 17])
    if fill: T['none'] = ('s', fill * 4096)
    T['shfox'] = ('h', FOX); T['shmix'] = ('h', open(os.path.join(tdir, 'short'), 'rb').read()[:4096])
    if ws: d = (b''.join(w + (fill or b' ') for w in ws) * 4096)[:4096]; T['dense'] = ('e', d); T['shdense'] = ('h', d)
    if u['enc'] == 'utf8': T = {n: (k, b.decode('utf8', 'ignore').encode()) for n, (k, b) in T.items()}
    return T


# ---- the driver --------------------------------------------------------------------------------------------------
def driver(out):
    """loopstep's drv2.c (direct calls), plus: no cycle counter off Linux; R71T_STUB for the reader's selftest"""
    LS.drv(out); LS.direct(out); s = open(out + '/drv2.c').read()
    def r(a, b):
        nonlocal s; assert s.count(a) == 1, a; s = s.replace(a, b)
    r('#include <linux/perf_event.h>', '#ifdef __linux__\n#include <linux/perf_event.h>\n#endif')
    r('long long c0 = 0, c1 = 0; if (read(fd, &c0, 8) != 8) exit(6);', 'long long c0 = 0, c1 = 0; RDCY(c0);')
    r('if (read(fd, &c1, 8) != 8) exit(6);', 'RDCY(c1); STUB(a, n, r, c0, c1);')
    r('static int fd;', '''static int fd;
#ifdef __linux__
#define RDCY(x) do { if (read(fd, &(x), 8) != 8) exit(6); } while (0)
#else
#define RDCY(x) ((x) = 0)
#endif
/* R71T_STUB (the reader's selftest ONLY; r71t.py refuses it in a real leg): cycles a byte, entries ARM[@TEXT[@LAYOUT]]=V
   comma-separated, `*` any, a LATER matching entry wins: `ta=1.0,tb=1.0,tn=1.0,tn@prose=1.5,tb@source@2=1.1` (r444 TIMING-9) */
#define STUB(a, n, r, c0, c1) stub_((a), (n), (r), (c0), &(c1))
static const char *stub_t = ""; static int stub_j = -1;
static void stub_(int a, size_t n, long r, long long c0, long long *c1)
{ const char *e = getenv("R71T_STUB"); if (!e) return; char b[4096]; double v = -1; snprintf(b, sizeof b, "%s", e);
  for (char *q = strtok(b, ","); q; q = strtok(NULL, ",")) {
    char *eq = strchr(q, '='), *t, *l = NULL; if (!eq) continue; *eq = 0; if ((t = strchr(q, '@'))) { *t++ = 0; if ((l = strchr(t, '@'))) *l++ = 0; }
    if (strcmp(q, A[a].n) || (t && strcmp(t, "*") && strcmp(t, stub_t)) || (l && strcmp(l, "*") && atoi(l) != stub_j)) continue;
    v = atof(eq + 1); }
  if (v >= 0) *c1 = c0 + (long long)(v * (double)n * (double)r + 0.5); }''')
    r('int seed = atoi(v[4]), R = atoi(v[5]);', 'stub_t = v[i]; stub_j = atoi(v[4]); int seed = atoi(v[4]), R = atoi(v[5]);')
    r('''        struct perf_event_attr a = { 0 }; a.size = sizeof a; a.type = PERF_TYPE_HARDWARE; a.config = PERF_COUNT_HW_CPU_CYCLES; a.exclude_kernel = 1; a.exclude_hv = 1;
        if ((fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0)) < 0) { perror("perf_event_open"); return 7; }''',
      '''#ifdef __linux__
        struct perf_event_attr a = { 0 }; a.size = sizeof a; a.type = PERF_TYPE_HARDWARE; a.config = PERF_COUNT_HW_CPU_CYCLES; a.exclude_kernel = 1; a.exclude_hv = 1;
        if ((fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0)) < 0) { perror("perf_event_open"); return 7; }
#endif''')
    open(out + '/drv3.c', 'w').write(s)


# ---- one program -------------------------------------------------------------------------------------------------
def program(d, u, cc, pcrec, tdir, layouts):
    os.makedirs(d, exist_ok=True); pat = un(u['pattern_esc'])
    c = [pcrec] + ['--no-captures'] * (u['set'] == 'nocap') + ['-i'] * (u['icase'] == '1') + ['-e', 'utf8'] * (u['enc'] == 'utf8')
    gen = lambda a, x: (tool(*c, *x, '-p', a, '--features', 'all', '-o', f'{d}/{a}.c', '--pattern', pat), open(f'{d}/{a}.c', encoding='latin-1').read())[1]
    ta, tb, tn = gen('ta', []), gen('tb', []), gen('tn', [LEVER])
    # the census (the rule's "Before the timing"): E holds the rotated walk line exactly once, and B is E with it written back
    os.makedirs(d + '/census', exist_ok=True)   # E again under B's prefix, so the two texts compare byte for byte
    tool(*c, LEVER, '-p', 'ta', '--features', 'all', '-o', f'{d}/census/ta.c', '--pattern', pat); nta = open(f'{d}/census/ta.c', encoding='latin-1').read()
    n_rot = len(ROT.findall(tn)); back = ROT.sub(r'\1while (\2) \3++;', nta)
    census = 'ok' if n_rot == 1 and back == ta else 'FAIL rot=%d equal=%s' % (n_rot, back == ta)
    arms = ['ta', 'tb', 'tn']
    for a in arms: tool(*cc.split(), '-O2', '-w', '-c', f'{d}/{a}.c', '-o', f'{d}/{a}.o')
    open(d + '/arms.h', 'w').write(''.join('X(%s)\n' % a for a in arms)); fl = ('i' * (u['icase'] == '1') + '8' * (u['enc'] == 'utf8')) or '-'
    tool('gcc' if LINUX else 'clang', '-O2', '-w', *PCRE_I, *(['-DUTF8'] if '8' in fl else []), '-I', d, '-c', os.path.dirname(os.path.dirname(d)) + '/drv3.c', '-o', d + '/drv.o')
    T = text_set(u, tdir); args = []; nbytes = {}
    for n, (kind, b) in T.items(): open(f'{d}/{n}.txt', 'wb').write(b); args += [n, kind, f'{d}/{n}.txt']; nbytes[n] = len(b)
    for j in range(layouts):
        R = random.Random('%s %d' % (u['id'], j)); o = arms[:]; R.shuffle(o); x = []
        for k, a in enumerate(arms): open(f'{d}/pad_{a}_{j}.s', 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (16 * ((j + k * (j // 4)) % 4) + 64 * R.randrange(256)))
        for a in o: x += [f'{d}/pad_{a}_{j}.s', f'{d}/{a}.o']
        tool('gcc' if LINUX else 'clang', d + '/drv.o', *x, '-o', f'{d}/x{j}', *PCRE_L, *(['-z', 'noexecstack'] if LINUX else []))
    chk = tool(d + '/x0', 'check', fl, pat.hex(), '0', *args)   # every arm against libpcre2; BAD lines are a STOP
    open(d + '/check.txt', 'w').write(chk + '\n')
    json.dump(dict(flags=fl, pat=pat.hex(), args=args, bytes=nbytes, census=census,
                   shas={a: sha(open(f'{d}/{a}.c', 'rb').read()) for a in arms}), open(d + '/args.json', 'w'))
    return census + (' BAD' if 'BAD' in chk else '')


def build(out, cc, layouts=L, ids=None, pcrec=None):
    layouts = int(layouts); pcrec = pcrec or os.path.join(ROOT, 'build/pcrec'); tdir = out + '/t'
    if not os.path.exists(tdir + '/prose'): texts(out)
    leg = f'{out}/{legname(cc)}'; os.makedirs(leg, exist_ok=True)
    if not os.path.exists(out + '/drv3.c'): driver(out)
    U = [u for u in rows(POPF) if not ids or u['id'] in ids.split(',')]; bad = 0
    def go(u):
        try: return program(f"{leg}/{u['id']}", u, cc, pcrec, tdir, layouts)
        except Exception as e: return 'RED ' + str(e).replace('\n', ' ')[:300]
    with ThreadPoolExecutor(int(os.environ.get('J', '8'))) as ex:
        for u, x in zip(U, ex.map(go, U)):
            if x != 'ok': bad += 1; print(cc, u['id'], u['pattern_esc'][:50], x, flush=True)
    print('build', cc, 'COMPLETE programs', len(U), 'not-ok', bad, flush=True); return bad


def legname(cc):
    return re.sub(r'[^A-Za-z0-9.-]+', '_', cc)


# ---- the timed path ----------------------------------------------------------------------------------------------
def busy():
    if not LINUX: return 0, 1
    v = [int(x) for l in open('/proc/stat') if l.startswith('cpu14 ') for x in l.split()[1:9]]; return sum(v) - v[3] - v[4], sum(v)


def timeit(out, cc, layouts=L, tag='times'):
    if os.environ.get('R71T_STUB') and tag != 'stub':
        sys.exit('r71t: R71T_STUB is set: a real leg never runs with the stub')
    layouts = int(layouts); leg = f'{out}/{legname(cc)}'; ids = sorted(i for i in os.listdir(leg) if os.path.exists(f'{leg}/{i}/args.json'))
    bad = void = 0; t0 = time.time(); pin = (['setarch', '-R', 'taskset', '-c', '6'] if LINUX else [])
    with open(f'{leg}/{"times" if tag == "stub" else tag}.tsv', 'w') as f:
        for j in range(layouts):
            for go in range(3):
                b0 = busy(); T = ''
                for i in ids if j % 2 else ids[::-1]:
                    a = json.load(open(f'{leg}/{i}/args.json'))
                    q = subprocess.run([TIMEOUT, '120', *pin, f'{leg}/{i}/x{j}', 'time', a['flags'], a['pat'], str(j), '5', '2.5e5', *a['args']], capture_output=True, text=True)
                    bad += q.returncode != 0; T += ''.join(f'{i}\t{j}\t{l}\n' for l in q.stdout.splitlines())
                b1 = busy(); w = (b1[0] - b0[0]) / max(1, b1[1] - b0[1])
                if tag != 'wall_times': print(cc, 'layout', j, 'thread 14 busy %.3f' % w, '%.0f s' % (time.time() - t0), flush=True)
                if w <= .10: f.write(T); break
            else: void += 1; print('VOID layout', j, flush=True)
    wall = time.time() - t0
    if tag == 'wall_times':
        print('wall', cc, 'programs', len(ids), 'layouts', layouts, 'seconds %.0f' % wall, 'bad', bad, 'void', void); return bad + void
    shared = ['rule ' + sha(open(RULE, 'rb').read()), 'population ' + sha(open(POPF, 'rb').read())]
    shared += ['text %s %s' % (n, sha(open(f'{out}/t/{n}', 'rb').read())) for n in NAT + ('short',)]
    shared += ['row %s %s' % (i, ' '.join('%s=%s' % kv for kv in sorted(json.load(open(f'{leg}/{i}/args.json'))['shas'].items()))) for i in ids]
    open(f'{leg}/shared.txt', 'w').write('\n'.join(shared) + '\n')
    cv = subprocess.run(cc.split() + ['--version'], capture_output=True, text=True).stdout.split('\n')[0]
    open(f'{leg}/leg.txt', 'w').write('leg %s\ncompiler %s\nbox %s\nlayouts %d\nprograms %d\nbad %d\nvoid_layouts %d\nwall_s %.0f\n'
                                      % (legname(cc), cv, platform.node(), layouts, len(ids), bad, void, wall))
    print('time', cc, 'COMPLETE programs', len(ids) * layouts, 'bad', bad, 'void', void, flush=True); return bad + void


if __name__ == '__main__':
    a = sys.argv[1:]
    f = {'units': units, 'texts': texts, 'build': build, 'time': timeit,
         'wall': lambda out, cc, n=L: timeit(out, cc, n, 'wall_times'),
         'stubtime': lambda out, cc, n=L: timeit(out, cc, n, 'stub')}[a[0]]
    sys.exit(bool(f(*a[1:])))
