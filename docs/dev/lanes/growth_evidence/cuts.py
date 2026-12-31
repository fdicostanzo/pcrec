"""growth: the group walk (`<prefix>__groups`) of an emitted artifact cut into functions; nothing else in the text changes.   cuts.py FORM < in.c > out.c
  one        unchanged
  stub       the body answers a constant (what the rest of the file costs a compiler)
  door       gccwork's entry switch (variant.py doorsw)
  tail       one function a state, jumps between them as `return f(..)`; the position and every register as arguments
  tailm      the same; the registers in a struct in the caller's frame, so four arguments whatever the pattern
  parts[:M]  functions cut where the machine never comes back: its knots (strongly connected components) in order, neighbours packed up to M states
             (64). A knot is one function however large. Each function is entered at most once a walk, so the calls are plain calls
RX_MUST in the text: nothing, or the musttail attribute with -DMUST."""
import collections, os, re, sys
sys.setrecursionlimit(200000)
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/../gccwork_evidence']
import variant
MUST = '#ifndef RX_MUST\n#ifdef MUST\n#define RX_MUST __attribute__((musttail))\n#else\n#define RX_MUST\n#endif\n#endif\n'

def read(m):
    """entry text, [(state, text)], {reading: text}, registers"""
    p = re.split(r'(?m)^(\w+):\n', m[6] + '\n'); b = list(zip(p[1::2], p[2::2]))
    return p[0], [(int(l[1:]), t) for l, t in b if re.fullmatch(r's\d+', l)], {l: t for l, t in b if not re.fullmatch(r's\d+', l)}, re.findall(r'ptrdiff_t (r\d+);', m[4])

def knots(st):
    """the strongly connected components, in an order in which no jump goes back"""
    g = {s: [int(x) for x in re.findall(r'goto s(\d+);', t)] for s, t in st}
    num, low, stack, on, out = {}, {}, [], set(), []
    def f(v):
        num[v] = low[v] = len(num); stack.append(v); on.add(v)
        for w in g[v]:
            if w not in num: f(w); low[v] = min(low[v], low[w])
            elif w in on: low[v] = min(low[v], num[w])
        if low[v] == num[v]:
            c = []
            while True:
                w = stack.pop(); on.discard(w); c.append(w)
                if w == v: break
            out.append(c)
    for v, _ in st:
        if v not in num: f(v)
    return out[::-1]

def pack(ks, M):
    out = []
    for k in ks:
        if out and len(out[-1]) + len(k) <= M: out[-1] += k
        else: out.append(list(k))
    return out

STRUCT = 'typedef struct { ptrdiff_t subject_length, match_start, *moved, r[%d]; } %s_walk;\n'
VOID = '    (void)subject; (void)at; (void)match_end; (void)w;\n'
def mem(t): return re.sub(r'\bmoved\[', 'w->moved[', re.sub(r'\b(subject_length|match_start)\b', r'w->\1', re.sub(r'\br(\d+)\b', r'w->r[\1]', t)))
def start(m, n, body):
    """the walk's own function: it fills the struct and jumps to the first state"""
    return m[1] + m[2] + m[3] + '    ptrdiff_t at = match_start;\n    %s_walk w_ = { .subject_length = subject_length, .match_start = match_start, .moved = moved }, *const w = &w_;\n' % m[2] + body + m[7]

def tail(m, inmem):
    entry, st, end, regs = read(m); P = m[2]
    if inmem:
        sig, args, fix = '(const unsigned char *subject, ptrdiff_t at, ptrdiff_t match_end, %s_walk *w)' % P, '(subject, at, match_end, w)', mem
    else:
        extra = [x for x in ('subject_length', 'match_start') if re.search(r'\b%s\b' % x, m[6])]
        names = ['match_end'] + extra + ['at'] + regs
        sig = '(const unsigned char *subject, ptrdiff_t *moved, %s)' % ', '.join('ptrdiff_t ' + n for n in names)
        args, fix = '(subject, moved, %s)' % ', '.join(names), lambda t: t
    must = lambda t: re.sub(r'goto (\w+);', lambda x: 'RX_MUST return %s_%s%s;' % (P, x[1], args), fix(t))
    F = [('s%d' % s, t) for s, t in st] + list(end.items())
    head = 'static __attribute__((noinline, no_instrument_function)) void '
    void = VOID if inmem else '    ' + ' '.join('(void)%s;' % n for n in ['subject', 'moved'] + names) + '\n'
    o = MUST + (STRUCT % (max([int(r[1:]) for r in regs] + [0]) + 1, P) if inmem else '') + ''.join(head + P + '_' + l + sig + ';\n' for l, _ in F)
    o += ''.join(head + P + '_' + l + sig + '\n{\n' + void + must(t) + '}\n' for l, t in F)
    first = re.sub('RX_MUST ', '', must(entry))
    return o + (start(m, P, first) if inmem else m[1] + m[2] + m[3] + re.sub(r'ptrdiff_t (r\d+);', r'ptrdiff_t \1 = 0;', m[4]) + m[5] + first + m[7])

def parts(m, M):
    entry, st, end, regs = read(m); P = m[2]; text = dict(st); order = {s: i for i, (s, _) in enumerate(st)}
    Q = pack(knots(st), M); home = {s: i for i, q in enumerate(Q) for s in q}
    into = collections.defaultdict(set)
    for s in map(int, re.findall(r'goto s(\d+);', entry)): into[home[s]].add(s)
    for s, t in st:
        for x in map(int, re.findall(r'goto s(\d+);', t)):
            if home[x] != home[s]: assert home[x] > home[s]; into[home[x]].add(x)
    head, sig = 'static __attribute__((noinline)) void ', '(const unsigned char *subject, ptrdiff_t at, ptrdiff_t match_end, %s_walk *w%s)'
    many = [len(into[i]) > 1 for i in range(len(Q))]
    call = lambda x: 'return %s_%d(subject, at, match_end, w%s);' % (P, home[x], ', %d' % x if many[home[x]] else '')
    o = STRUCT % (max([int(r[1:]) for r in regs] + [0]) + 1, P) + ''.join(head + '%s_%d' % (P, i) + sig % (P, ', int state' if many[i] else '') + ';\n' for i in range(len(Q)))
    for i, q in enumerate(Q):
        body = ''.join('s%d:\n%s' % (s, text[s]) for s in sorted(q, key=order.get))
        wrote = sorted({r for r in re.findall(r'(?m)^\s*(r\d+) = ', body)}, key=lambda r: int(r[1:]))
        readr = {r for x in re.findall(r'(?m)^\s*r\d+ = ([^;]*);', body) for r in re.findall(r'\br\d+\b', x)}
        have = sorted(set(wrote) | readr, key=lambda r: int(r[1:]))
        save = ''.join('w->r[%s] = %s; ' % (r[1:], r) for r in wrote)
        used = [e for e in dict.fromkeys(re.findall(r'goto (end\d+|lost);', body))]
        body = re.sub(r'goto s(\d+);', lambda x: x[0] if home[int(x[1])] == i else '{ %s%s }' % (save, call(int(x[1]))), body)
        body += ''.join(e + ':\n' + re.sub(r'\br(\d+)\b', lambda x: x[0] if x[0] in have else 'w->r[%s]' % x[1], end[e]) for e in used)
        body = re.sub(r'\bmoved\[', 'w->moved[', re.sub(r'\b(subject_length|match_start)\b', r'w->\1', body))
        go = '    switch (state) {\n' + ''.join('    case %d: goto s%d;\n' % (s, s) for s in sorted(into[i])) + '    default: __builtin_unreachable();\n    }\n' if many[i] else '    goto s%d;\n' % min(into[i])
        o += head + '%s_%d' % (P, i) + sig % (P, ', int state' if many[i] else '') + '\n{\n' + VOID + ''.join('    ptrdiff_t %s = w->r[%s];\n' % (r, r[1:]) for r in have) + go + body + '}\n'
    return o + start(m, P, re.sub(r'goto s(\d+);', lambda x: call(int(x[1])), mem(entry)).replace('goto lost;', '__builtin_trap();'))

def stub(m):
    n = max([int(x) for x in re.findall(r'moved\[(\d+)\]', m[6])] + [0])
    return m[1] + m[2] + m[3] + '    (void)subject; (void)subject_length; (void)match_end;\n    for (int i = 0; i <= %d; i++) moved[i] = match_start;' % n + m[7]

def counts(c):
    """of all walks of a text: states, jumps, registers, register writes, bytes of C, the largest knot, knots, parts of 64"""
    r = [0] * 8
    for m in variant.WALK.finditer(c):
        _, st, _, regs = read(m); ks = knots(st)
        for i, v in enumerate((len(st), len(re.findall(r'goto s\d+;', m[6])), len(regs), len(re.findall(r'(?m)^\s*r\d+ = ', m[6])), len(m[6]), 0, len(ks), len(pack(ks, 64)))): r[i] += v
        r[5] = max(r[5], max(map(len, ks)))
    return r

def change(c, form):
    f, _, k = form.partition(':')
    if f == 'one': return c
    if f == 'door': return variant.change(c, 'doorsw')
    fn = {'stub': stub, 'tail': lambda m: tail(m, False), 'tailm': lambda m: tail(m, True), 'parts': lambda m: parts(m, int(k or 64))}[f]
    assert variant.WALK.search(c)
    return variant.WALK.sub(fn, c)
if __name__ == '__main__': sys.stdout.write(change(sys.stdin.read(), sys.argv[1]))
