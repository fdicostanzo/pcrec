"""jitsteps: builds, checks and times one pattern's arms. An arm is the C pcrec emits with ONE thing changed about its passes or its step a byte.
  steps.py OUTDIR NAME ..      OUTDIR a fresh directory; env LAY (5 placements), ROUNDS (25), NS (60000), CORE (4), EVERY (1)
passes of a match (F forward for the end, B backward for the start, W the group walk) and how a byte is stepped (table = class, target, jump, for each byte;
run = a loop over one class skips to the first byte outside it, other bytes by a compare):
  dfa  today, --engine=dfa          nc  today without groups (no W)
  k    today's passes, F written by this script with a table step: the control of the script
  a    no B: the start is a tag of F; W as today; table step         b  W's groups written in F; B as today; table step
  c    F only, start and groups in it; table step                    d  today's passes, F (and B's replacement) by runs
  dl       k with the loops of d and nothing else: every other byte still by the table's jump
  bd, cd   the same as b, c, by runs                                 ad  as a, by runs
  bdq      bd without the look for a needed byte in front of the search
  at, atd  one pass from every byte that can start a match (table step, runs), where the one machine is too large
  c0, ss   (env LEFTOUT=1, the record alone only, where the end is known) the call alone; the call, the start search and B: no F, no W
  ji       PCRE2's JIT                jn  the same, compiled with no groups (PCRE2_NO_AUTO_CAPTURE)
Where the start search already gives the start (`^` patterns) there is no B: c = b, cd = bd, and a does not exist.
The one-pass machines come from tagdesign_evidence/tagmodel.py (a leftmost-first tagged DFA), written out as C here."""
import sys, os, re, time, random, subprocess, statistics as st
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..')
sys.path[:0] = [W + '/tests/captures', H + '/../tagdesign_evidence']
import finish_big, tagmodel as M, gen
LAY, ROUNDS, NS, CORE, EVERY = (os.environ.get(k, d) for k, d in (('LAY', '5'), ('ROUNDS', '25'), ('NS', '60000'), ('CORE', '4'), ('EVERY', '1')))
NFA0 = M.NFA; LEFTOUT = os.environ.get('LEFTOUT') == '1'
OWN = {'date': ('', rb'(\d{4})-(\d\d)-(\d\d)', b' '.join(b'on 20%02d-%02d-%02d' % (i % 90, i % 12 + 1, i % 28 + 1) for i in range(4000))),
       'word-4': ('', rb'\b(\d{4})\b', b' '.join(b'%d' % (i * 7919 % 100000) for i in range(9000)))}
def must(*a, **k):
    q = subprocess.run(['nice', '-n', '5', *a], capture_output=True, timeout=400, **k)
    if q.returncode: raise RuntimeError('%s: %s' % (a[:3], (q.stdout + q.stderr).decode('latin-1')[-500:]))
    return q.stdout.decode('latin-1')
def mach(pat, flags, tagged, anchored):
    M.NFA = lambda a, b, anchored=True, _x=anchored: NFA0(a, b, anchored=_x)
    try: return M.Mach(pat, flags, tagged=tagged, retry=False)
    finally: M.NFA = NFA0
def rng(s):
    o = []
    for b in sorted(s):
        if o and o[-1][1] == b - 1: o[-1][1] = b
        else: o.append([b, b])
    return o
class Out:
    """the C of one machine: a function  static int NAME(s, n, S, o): 1 and the spans, or 0. runs: loops as runs, other bytes by compares; else a table step a byte."""
    def __init__(x, m, name, runs, first='', groups=True):          # runs: 0, 1, or 2: the loops, but every other byte still by the table's jump
        x.m, x.name, x.runs, x.sets = m, name, runs, {}; x.first = first; x.g = (m.nc if groups else 0) + 1
    def test(x, yes, e):
        no = set(range(256)) - set(yes); r = rng(yes); q = rng(no)
        if not no: return '1'
        one = lambda a: '%s == %d' % (e, a[0]) if a[0] == a[1] else '%s <= %d' % (e, a[1]) if a[0] == 0 else '%s >= %d' % (e, a[0]) if a[1] == 255 else '(unsigned)(%s - %d) <= %du' % (e, a[0], a[1] - a[0])
        if len(r) == 1: return '(%s)' % one(r[0])
        if len(q) == 1: return '!(%s)' % one(q[0])
        k = tuple(int(b in yes) for b in range(256)); return '%s_set%d[%s]' % (x.name, x.sets.setdefault(k, len(x.sets)), e)
    def val(x, v): return '-1' if v == 'U' else '(ptrdiff_t)p' + M.pm(-v[1]) if v[0] == 'p' else '(ptrdiff_t)S' + M.pm(v[1]) if v[0] == 's' else 'r%d%s' % (v[1], M.pm(v[2]))
    def put(x, v): return ' '.join('o[%d][0] = %s; o[%d][1] = %s;' % (g, x.val(a), g, x.val(b)) for g, (a, b) in enumerate(v[:x.g]))
    def ops(x, o): return M.ops(o, ' ').replace('\n', '')
    def text(x):
        m = x.m; N = x.name; K = m.K; body = []; q = []; assert all(z is None for z in m.nlt), 'last newline'
        def go(t):
            if t[0] not in q: q.append(t[0])
            return x.ops(t[1]) + ' goto L%d;' % t[0]
        ent = []
        for a, bs in enumerate(m.sigs):
            if a in m.init: ent.append((bs, m.init[a]))
        g = {}
        for bs, t in ent: g.setdefault(t, []).extend(bs)
        E = []
        for t, bs in g.items():
            if None in bs: E.append('  if (S == 0) {%s }' % go(t))
            b = [z for z in bs if z is not None]
            if b: E.append('  if (S > 0 && %s) {%s }' % (x.test(b, 's[S - 1]'), go(t)) if len(b) < 256 or len(g) > 1 else '  {%s }' % go(t))
        E.append('  return 0;'); starts = set(q); reach = False
        for i in q:
            fin = m.fin[i]; by = m.by; live = [c for c in range(K) if m.tr[i][c]]; vals = set(fin.values()); acc = {c for c in range(K) if c in fin}
            uni = len(vals) == 1 and len(acc) == K and 'eof' in fin
            L = [' L%d: __attribute__((unused));' % i]; rest = list(range(K))
            lp = M.loop_of(m, i) if x.runs or (x.first and i in starts) else None
            if lp and i in starts and x.first and not lp[1]:
                L.append('  ' + x.first)
                lp = None if not x.runs else lp
            if lp and x.runs:
                cs, w = lp
                if not uni: cs = [c for c in cs if c not in acc]            # a byte before which the match may end is stepped by itself
                if not (cs and i in starts and x.first and not w): 
                    b = [z for c in cs for z in by[c]]; t = x.test(b, 's[p]')
                    if w: L.append('  if (p < n && %s) { do p++; while (p < n && %s);%s }' % (t, t, x.ops(w)))
                    else: L.append('  while (p < n && %s) p++;' % t)
                    rest = [c for c in rest if c not in cs]
            nonloc = lambda s: s
            L.append('  if (p >= n) { %s }' % (x.put(fin['eof']) + ' return 1;' if 'eof' in fin else 'goto stop;'))
            def edge(c):          # the byte is s[p], not yet passed
                t = m.tr[i][c]
                if not t: return x.put(fin[c]) + ' return 1;' if c in fin else 'goto stop;'
                return (x.put(fin[c]) + ' la = 1; ' if c in fin else '') + 'p++;' + go(t)
            G = {}
            for c in rest: G.setdefault(edge(c), []).append(c)
            G = sorted(G.items(), key=lambda z: (z[0] == 'goto stop;', len([b for c in z[1] for b in by[c]])))
            if x.runs == 1 and len(G) <= 5:
                miss = [c for c in range(K) if c not in rest]                      # the run's own bytes cannot stand here
                for k, (e, cs) in enumerate(G):
                    if k == len(G) - 1: L.append('  %s' % e); break
                    L.append('  if (%s) { %s }' % (x.test([b for c in cs for b in by[c]], 's[p]'), e))
            elif x.runs == 1:
                L.append('  switch (%s_cls[s[p]]) {' % N)
                for e, cs in G[:-1]: L.append(''.join('  case %d:' % c for c in cs) + ' ' + e)
                L.append('  default: %s\n  }' % G[-1][0])
            else:                 # one table a state, one jump a byte, as today; an edge that writes has a label of its own
                cell = {}; tail = []
                for k, (e, cs) in enumerate(G):
                    plain = re.fullmatch(r'p\+\+; goto (L\d+);', e)
                    lab = plain[1] if plain else 'stop' if e == 'goto stop;' else 'E%d_%d' % (i, k)
                    for c in cs: cell[c] = '&&' + lab
                    if lab[0] == 'E': tail.append(' %s: __attribute__((unused)); p--; %s' % (lab, e))
                L.append('  { static const void *const T[%d] = { %s }; goto *T[%s_cls[s[p++]]]; }' % (K, ', '.join(cell.get(c, '&&stop') for c in range(K)), N)); L += tail
            body += L
        c = 'static const unsigned char %s_cls[256] = {%s};\n' % (N, ','.join(map(str, m.cmap)))
        c += ''.join('static const unsigned char %s_set%d[256] = {%s};\n' % (N, i, ','.join(map(str, k))) for k, i in x.sets.items())
        regs = ''.join('  ptrdiff_t r%d = 0;\n' % r for r in range(m.nregs))
        return c + 'static __attribute__((noinline)) int %s(const unsigned char *s, size_t n, size_t S, ptrdiff_t (*o)[2])\n{\n  size_t p = S; int la = 0; ptrdiff_t rt = 0; (void)rt; (void)%s_cls;\n%s%s\n%s\n stop: __attribute__((unused));\n  return la;\n}\n' % (N, N, regs, '\n'.join(E), '\n'.join(body))
SPAN = re.compile(r'^static [^\n]*int zz__span\(', re.M)
def before_span(s, add):
    i = SPAN.search(s).start(); return s[:i] + add + s[i:]
def nowalk(s):
    t, n = re.subn(r'    if \(found == 1 && capture_spans\) \{\n        ptrdiff_t moved\[\d+\];', '    if (0) {\n        ptrdiff_t moved[256];', s); assert n == 1, n; return t
def attempt(s, call):    # the `^` machine: everything from the jump into the states to its end is one call
    i = s.index('        size_t scan_position = start;\n'); j = s.index('zz_done:\n', i); k = s.index('            return 1;\n        }\n', j) + len('            return 1;\n        }\n')
    return re.sub(r'    static const void \*const zz_(targets_|seed_state).*?;\n', '', s[:i], flags=re.S) + '        ' + call + '\n' + s[k:]
PRE = re.compile(r'    if \(zz_reqrun\([^\n]*\n|    if \(subject_length <= search_from \|\|\n        !memchr\([^\n]*\n        return 0;\n')     # the look for a needed byte before the search
VERIFY = re.compile(r'        \{\n            size_t scan_position = lmwalk_start;.*?            if \(last_accept_position != \(size_t\)-1\) \{\n.*?return 1;\n            \}\n', re.S)
def verify(s, call):     # the landmark walk: the forward pass from the start it found
    t, n = VERIFY.subn(lambda _: '        {\n            size_t scan_position = subject_length;\n            ' + call + '\n', s, count=1); assert n == 1; return t
FWD = re.compile(r'    size_t scan_position = search_from;\n    size_t last_accept_position = \(size_t\)-1;\n    zz_forward_state forward_state = 0;\n.*?    if \(last_accept_position == \(size_t\)-1\) return 0;\n', re.S)
def forward(s, name):    # the plain search: the forward pass gives the end, the backward pass stands
    t, n = FWD.subn(lambda _: '    size_t last_accept_position;\n    { ptrdiff_t lw[1][2]; if (!%s(subject, subject_length, search_from, lw)) return 0; last_accept_position = (size_t)lw[0][1]; }\n' % name, s, count=1); assert n == 1; return t
def whole(s, call):      # the whole span function: one call
    i = SPAN.search(s).start(); i = s.index('{\n', i) + 2; j = s.index('\n}\n', i); return s[:i] + '    ' + call + s[j:]
def arms(s, pat, flags):
    """the changed texts of artifact s, by arm"""
    kind = 'attempt' if 'size_t scan_position = start;' in s else 'landmark' if 'lmwalk_start' in s else 'plain'
    T = {}
    skip = re.search(r'            const void \*q = memchr\(subject \+ scan_position, (\d+), subject_length - scan_position\);', s) if kind == 'plain' else None
    first = 'if (p < n) { const void *q = memchr(s + p, %s, n - p); if (!q) goto stop; p = (size_t)((const unsigned char *)q - s); }' % skip[1] if skip else ''
    def new(m, runs, f='', g=True): return Out(m, 'one', runs, f, g).text()
    if LEFTOUT:
        give = lambda f: 'capture_spans[0][0] = (ptrdiff_t)%s; capture_spans[0][1] = (ptrdiff_t)subject_length; return 1;' % f
        T['c0'] = nowalk(whole(s, '__asm__("" : "+r"(search_from)); ' + give('search_from')))
        T['ss'] = nowalk(attempt(s, '{ ' + give('start') + ' }') if kind == 'attempt' else verify(s, give('lmwalk_start')) if kind == 'landmark' else FWD.subn(lambda _: '    size_t last_accept_position = subject_length;\n', s, count=1)[0])
        for z in T: i = T[z].index('{\n', SPAN.search(T[z]).start()) + 2; T[z] = T[z][:i] + '    if (search_from) return 0;\n' + T[z][i:]
        return kind, T
    A0, A1 = mach(pat, flags, False, True), mach(pat, flags, True, True)
    if kind == 'attempt':
        for n, m, r, w in (('k', A0, 0, 1), ('b', A1, 0, 0), ('d', A0, 1, 1), ('dl', A0, 2, 1), ('bd', A1, 1, 0)):      # inside the span function, where today's states stand
            f = new(m, r); i = f.index('static __attribute__((noinline)) int one('); b = f[i:]; b = b[b.index('{\n'):].replace('  return la;\n}\n', '  if (la) return 1;\n}\n').replace('  return 0;\n L', '  goto stop;\n L', 1)
            t = attempt(before_span(s, '#define s subject\n#define n subject_length\n#define o capture_spans\n#define S start\n' + f[:i]), b).replace('static\nint zz__search(', '#undef s\n#undef n\n#undef o\n#undef S\nstatic\nint zz__search(', 1); assert '#undef n' in t; T[n] = t if w else nowalk(t)
        z, q = PRE.subn('', T['bd'], count=1)
        if q: T['bdq'] = z
        return kind, T
    def un(tagged):
        m = mach(pat, flags, tagged, False)
        if m.n > 400: raise M.No('%d states' % m.n)
        return m
    U = {}
    for t in (0, 1):
        try: U[t] = un(bool(t))
        except (M.No, M.tdfa.TooBig, M.tdfa.Unsupported) as e: print('   one machine from an unknown start:', 'groups' if t else 'no groups', type(e).__name__, e)
    c = 'if (one(subject, subject_length, lmwalk_start, capture_spans)) return 1;'
    if kind == 'landmark':
        for n, m, r, w in (('k', A0, 0, 1), ('b', A1, 0, 0), ('d', A0, 1, 1), ('bd', A1, 1, 0)): t = verify(before_span(s, new(m, r)), c); T[n] = t if w else nowalk(t)
    elif 0 in U:
        for n, r in (('k', 0), ('d', 1)): T[n] = forward(before_span(s, new(U[0], r, first)), 'one')
    c = 'return search_from <= subject_length && one(subject, subject_length, search_from, capture_spans);'
    for n, t, r in (('a', 0, 0), ('c', 1, 0), ('ad', 0, 1), ('cd', 1, 1)):
        if t in U: z = whole(before_span(s, new(U[t], r, first)), c); T[n] = nowalk(z) if t else z
    if 1 not in U:           # too many states: an attempt at each byte that can start a match (the JIT's way: not linear in the worst case)
        fb = [b for b in range(256) if A1.tr[next(iter(A1.init.values()))[0]][A1.cmap[b]]]; tab = 'static const unsigned char fb[256] = {%s};\n' % ','.join(str(int(b in fb)) for b in range(256))
        for n, r in (('at', 0), ('atd', 1)): T[n] = nowalk(whole(before_span(s, tab + new(A1, r)), 'for (size_t p = search_from; ; p++) { while (p < subject_length && !fb[subject[p]]) p++; if (p >= subject_length) return 0; if (one(subject, subject_length, p, capture_spans)) return 1; }'))
    return kind, T
def longer(i):           # the same text with 4,000 records: too many for the processor to know by heart
    f = finish_big; keep = f.log.__defaults__, f.csv.__defaults__, f.lines.__defaults__
    f.log.__defaults__, f.csv.__defaults__, f.lines.__defaults__ = (4000,), (12, 4000, False), (4000,)
    try: return pattern(i)[2][:900000]
    finally: f.log.__defaults__, f.csv.__defaults__, f.lines.__defaults__ = keep
def pattern(i):
    if i in OWN: f, p, t = OWN[i]; return p, f, t
    n, f, p, _, t = [r for r in finish_big.rows() if r[0] == i][0]; return p, f, t
def texts(pat, flags, text, long):
    sep = b'\n' if b'\n' in text else b' '; cut = text if len(text) <= 4096 else text[:text.rfind(sep, 0, 4096) + 1]
    q = [m for m in re.finditer(pat, cut, re.M if 'm' in flags else 0)]; x = sorted(q, key=lambda m: m.end() - m.start())[len(q) // 2]      # a record of middle length
    T = {'1A': x[0]}
    if LEFTOUT: return T
    for k in (4, 8, 16):                           # the same record with every outermost group k times as long
        o = b''; at = x.start(); g = sorted((x.start(j), -x.end(j)) for j in range(1, x.re.groups + 1) if x.start(j) >= 0)
        for a, b in g:
            if a < at: continue
            v = text[a:-b]; o += cut[at:a] + cut[a:-b] * k; at = -b
        o += cut[at:x.end()]; y = re.search(pat, o, re.M if 'm' in flags else 0)
        if y and y[0] == o: T['1L%d' % k] = o
    T['F'] = cut; T['G'] = long; return T
def build(out, i):
    d = '%s/%s' % (out, i); os.makedirs(d); pat, flags, text = pattern(i); long = longer(i); full = (b'(?m)' if 'm' in flags else b'') + pat
    def emit(a, o):       # the artifact under the arm's own prefix, spelled zz_ while it is edited
        must(W + '/build/pcrec', '-p', 'Z' + a, '--features', 'all', '--engine=dfa', *o, '-o', '%s/Z%s.c' % (d, a), '--pattern', full); return open('%s/Z%s.c' % (d, a)).read().replace('Z%s_' % a, 'zz_')
    base = emit('dfa', []); kind, T = arms(base, pat, flags) if 'zz__groups(' in base else ('fixed', {})
    names = ['dfa', 'dfa2', 'nc'] + list(T)
    for a in names:
        s = emit(a, ['--no-captures'] if a == 'nc' else [])
        if a in T: assert T[a] != base, a; s = T[a].replace('Zdfa', 'Z' + a).replace('ZDFA', 'Z' + a.upper())
        open('%s/Z%s.c' % (d, a), 'w').write(s.replace('zz_', 'Z%s_' % a)); must('gcc', '-O2', '-w', '-I' + d, '-c', '%s/Z%s.c' % (d, a), '-o', '%s/%s.o' % (d, a))
    open(d + '/arms.h', 'w').write(''.join('X(Z%s)\n' % a for a in names)); must('gcc', '-O2', '-w', '-I' + d, '-c', H + '/drv.c', '-o', d + '/drv.o')
    args = []
    for n, t in texts(pat, flags, text, long).items(): open('%s/%s.txt' % (d, n), 'wb').write(t); args += [n, '%s/%s.txt' % (d, n)]
    fp = [flags or '-', pat.hex()]; said = ''
    for j in range(int(LAY)):
        R = random.Random('%s %d' % (i, j)); o = names[:]; R.shuffle(o); fs = []
        for a in names: open('%s/pad_%s.s' % (d, a), 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (16 * R.randrange(4) + 64 * R.randrange(256)))
        for a in o: fs += ['%s/pad_%s.s' % (d, a), '%s/%s.o' % (d, a)]
        must('gcc', d + '/drv.o', *fs, '-o', '%s/x%d' % (d, j), '-lpcre2-8', '-z', 'noexecstack')
        said = must('%s/x%d' % (d, j), 'check', *fp, '0', *args) + ('| every start: ' + must('%s/x%d' % (d, j), 'check', *fp, '1', *args[:-2]) if j == 0 and EVERY == '1' and not LEFTOUT else '') + ('' if j else '')
        if j == 0: first = said
    return kind, names + ['ji', 'jn'], fp, args, first
def busy():          # ticks of the other thread of the core: (busy, all)
    o = [c for c in re.split('[,-]', open('/sys/devices/system/cpu/cpu%s/topology/thread_siblings_list' % CORE).read().strip()) if c != CORE][0]
    v = [int(z) for z in re.search(r'^cpu%s (.*)$' % o, open('/proc/stat').read(), re.M)[1].split()[:8]]; return sum(v) - v[3] - v[4], sum(v)
def go(out, i):
    try: return build(out, i)
    except Exception as e:
        import traceback; return traceback.format_exc()[-900:]
def main():
    out, ids = sys.argv[1], sys.argv[2:]; os.makedirs(out)
    with ThreadPoolExecutor(4) as P: B = list(P.map(lambda i: go(out, i), ids))
    print('load', os.getloadavg(), 'core', CORE, 'placements', LAY, 'rounds', ROUNDS)
    for i, b in zip(ids, B):
        if isinstance(b, str): print(i, 'NOT BUILT', b); continue
        kind, names, fp, args, said = b; C = {}; meta = {}; quiet = []
        print('\n%s [%s] %s\n  checked: %s' % (i, kind, bytes.fromhex(fp[1]).decode('latin-1')[:110], said))
        for j in range(int(LAY)):
            best = {}; tries = []
            while len(tries) < 16 and sum(b < .04 for b in tries) < 2:       # the box is shared: runs with the core's other thread idle, two of them, else the lowest of 16
                for _ in range(100):                                         # wait for that thread to be idle, at most 5 s
                    b0 = busy(); time.sleep(.05); b1 = busy()
                    if b1[0] == b0[0]: break
                b0 = busy(); q = subprocess.run(['timeout', '100', 'setarch', '-R', 'taskset', '-c', CORE, '%s/%s/x%d' % (out, i, j), 'time', *fp, str(j), ROUNDS, NS, *args], capture_output=True, text=True); b1 = busy()
                assert q.returncode == 0, q.stdout[-300:] + q.stderr
                tries.append((b1[0] - b0[0]) / max(1, b1[1] - b0[1])); quiet.append(tries[-1])
                for l in q.stdout.splitlines():
                    k, m, n, a, *v = l.split('\t'); meta[k] = (int(m), int(n)); v = [float(z) / max(1, int(m)) for z in v]
                    if (k, a) not in best or v[1] < best[k, a][1]: best[k, a] = v
            for (k, a), v in best.items(): C.setdefault((k, a.lstrip('Z')), []).append(v)
        print('  core %s, its other thread busy: least %.0f%%, median %.0f%% of %d runs' % (CORE, 100 * min(quiet), 100 * st.median(quiet), len(quiet)))
        for k in meta:
            for a in names:
                y = C[k, a]; c = sorted(z[1] for z in y); md = lambda q: st.median(z[q] for z in y)
                print('  %-4s m%-4d %5d B  %-4s cyc/m %9.1f (%8.1f..%8.1f)  ns %8.1f  instr %9.1f  jumps %8.1f  wrong %6.2f' % (k, *meta[k], a, md(1), c[0], c[-1], md(0), md(2), md(3), md(4)))
        sys.stdout.flush()
if __name__ == '__main__': main()
