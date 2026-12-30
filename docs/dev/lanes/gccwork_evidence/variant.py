"""variant.py FORM < artifact.c > other.c -- the group walk (`<prefix>__groups`) of an emitted artifact written another way, nothing else changed.
Used alone, or as a stand-in for pcrec (VARIANT=FORM PCREC_REAL=build/pcrec variant.py <pcrec's arguments>), so that tests/captures/moving_check.py asks
libpcre2 about every group of the changed artifact.
  asis      unchanged
  attr      __attribute__((optimize("O1"))) on the walk (gcc)
  attrvn    __attribute__((optimize("no-tree-fre", "no-tree-pre", "no-code-hoisting"))) on the walk (gcc)
  hide      an empty asm at each state's label that says it changes `at`: the compiler then knows nothing of the position and has nothing to track
  hideall   the same for `at` and every register
  memory    `at` a volatile variable, so it lives in memory
  doors     the walk enters through a jump table that names every state, by a number the compiler cannot see (an empty asm): each state then has,
            from the start, a second way in with another position. The jumps between states stay
  doorsw    the same with a switch in place of the table of labels
  switch    one loop, one switch on the state's number
  funcs:K   the states in functions of K (in the emitted order); a jump to another function returns the state's number; registers in a struct
  table     a table: state x byte class -> next state and list, the lists a switch. Built from the compiler's own listing (pcrec-harness), not from the C;
            only where the artifact holds one walk (else unchanged, said on stderr)"""
import os, re, subprocess, sys

WALK = re.compile(r'(static __attribute__\(\(noinline\)\) void )(\w+__groups)(\(const.*?\n\{\n)(.*?\n)(    \(void\)subject;[^\n]*\n)(.*?)(\n\}\n)', re.S)

def blocks(body):
    """the entry's text; [(state, text)]; the text from the first reading on"""
    p = re.split(r'(?m)^(\w+):\n', body + '\n')
    st = [(int(l[1:]), t) for l, t in zip(p[1::2], p[2::2]) if re.fullmatch(r's\d+', l)]
    rest = ''.join(l + ':\n' + t for l, t in zip(p[1::2], p[2::2]) if not re.fullmatch(r's\d+', l))
    return p[0], st, rest

def switch(m):
    entry, st, rest = blocks(m[6])
    b = ''.join('    case %d:\n%s' % (s, re.sub(r'goto s(\d+);', r'{ st = \1; continue; }', t)) for s, t in st)
    return (m[1] + m[2] + m[3] + m[4] + '    unsigned st;\n' + m[5] + re.sub(r'goto s(\d+);', r'{ st = \1; goto walk; }', entry) +
            'walk:\n    for (;;) switch (st) {\n' + b + '    default: __builtin_unreachable();\n    }\n' + rest.rstrip('\n') + m[7])

def doors(m, table=True):
    entry, st, rest = blocks(m[6])
    num = {s: i for i, (s, _) in enumerate(st)}
    regs = re.findall(r'ptrdiff_t (r\d+);', m[4])
    return (m[1] + m[2] + m[3] + re.sub(r'ptrdiff_t (r\d+);', r'ptrdiff_t \1 = 0;', m[4]) + ('    static const void *const door[] = {%s};\n' % ', '.join('&&s%d' % s for s, _ in st) if table else '') + '    long st;\n' + m[5] +
            re.sub(r'goto s(\d+);', lambda x: '{ st = %d; goto walk; }' % num[int(x[1])], entry) +
            'walk:\n    __asm__("" : "+r"(st));\n' + ('    goto *door[st];\n' if table else '    switch (st) {\n' + ''.join('    case %d: goto s%d;\n' % (i, s) for i, (s, _) in enumerate(st)) + '    default: __builtin_unreachable();\n    }\n') + ''.join('s%d:\n%s' % x for x in st) + rest.rstrip('\n') + m[7])

def funcs(m, k):
    entry, st, rest = blocks(m[6])
    if len(st) <= k: return m[0]
    num = {s: i for i, (s, _) in enumerate(st)}
    regs = re.findall(r'ptrdiff_t (r\d+);', m[4])
    T, out = m[2] + '_regs', []
    entered = {num[int(x)] for x in re.findall(r'goto s(\d+);', entry)}
    for i, (_, t) in enumerate(st): entered |= {num[int(x)] for x in re.findall(r'goto s(\d+);', t) if num[int(x)] // k != i // k}
    load = ''.join('    ptrdiff_t %s = w->%s;\n' % (r, r) for r in ['at'] + regs)
    save = ''.join('    w->%s = %s;\n' % (r, r) for r in ['at'] + regs)
    for c in range(0, len(st), k):
        def go(x):
            n = num[int(x[1])]
            return x[0] if n // k == c // k else '{ st = %d; goto out; }' % n
        t = ''.join('s%d:\n%s' % (s, re.sub(r'goto s(\d+);', go, b)) for s, b in st[c:c + k])
        t = re.sub(r'goto end(\d+);', r'{ st = -1 - \1; goto out; }', t).replace('goto lost;', '__builtin_trap();')
        ent = ''.join('    case %d: goto s%d;\n' % (i, st[i][0]) for i in range(c, min(c + k, len(st))) if i in entered)
        out.append('static __attribute__((noinline)) int %s_%d(int st, const unsigned char *subject, ptrdiff_t subject_length, ptrdiff_t match_start, '
                   'ptrdiff_t match_end, %s *w)\n{\n%s    (void)subject_length; (void)match_start;\n    switch (st) {\n%s    default: __builtin_unreachable();\n    }\n%sout:\n%s    return st;\n}\n'
                   % (m[2], c // k, T, load, ent, t, save))
    calls = ''.join('    case %d: st = %s_%d(st, subject, subject_length, match_start, match_end, &w); break;\n' % (c // k, m[2], c // k) for c in range(0, len(st), k))
    ends = ''.join('    case %s: goto end%s;\n' % (e, e) for e in re.findall(r'(?m)^end(\d+):', rest))
    return ('typedef struct { ptrdiff_t at%s; } %s;\n' % (''.join(', ' + r for r in regs), T) + ''.join(out) + m[1] + m[2] + m[3] + m[4] + '    int st;\n    %s w;\n' % T + m[5] +
            re.sub(r'goto s(\d+);', lambda x: '{ st = %d; goto walk; }' % num[int(x[1])], entry) + 'walk:\n' + save.replace('w->', 'w.') +
            '    while (st >= 0) switch (st / %d) {\n' % k + calls + '    default: __builtin_unreachable();\n    }\n' + load.replace('w->', 'w.').replace('ptrdiff_t ', '') +
            '    switch (-1 - st) {\n' + ends + '    default: __builtin_unreachable();\n    }\n' + rest.rstrip('\n') + m[7])

def table(m, args):
    r = subprocess.run([os.path.join(os.path.dirname(os.environ['PCREC_REAL']), 'pcrec-harness'), '--harness=finish-listing', *args], capture_output=True)
    t = r.stderr.decode('latin-1'); i = t.rfind('finish-listing begin')
    L = [x.split() for x in t[t.index('\n', i) + 1:t.index('finish-listing end', i)].split('\n') if x]
    ints = lambda x: list(map(int, x))
    get = lambda k: [ints(x[1:]) for x in L if x[0] == k]
    ncls, natoms, nl, nlc = get('shape')[0][:4]
    n = get('registers')[0][0]
    nc = ncls + 1                       # the last newline has a column of its own
    nx, op = [[n] * nc for _ in range(n)], [[0] * nc for _ in range(n)]
    for s, c, to, l in get('rstep'): nx[s][c], op[s][c] = to, l
    rd = {x[0]: x[3:] for x in get('rstate')}
    settled = {x[0]: x[1] for x in get('rstate')}
    if nl:
        for s in range(n):
            if nx[s][nlc] == n: nx[s][nlc], op[s][nlc] = nx[s][ncls], op[s][ncls]
            if nx[s][ncls] == n: nx[s][ncls], op[s][ncls] = nx[s][nlc], op[s][nlc]
    regs = set(re.findall(r'ptrdiff_t (r\d+);', m[4]))
    kv = lambda k: ' + %d' % k if k > 0 else ' - %d' % -k if k else ''
    ops = {}
    for x in get('ops'):
        o = ''
        for j in range(1, len(x), 4):
            d, kind, src, k = x[j:j + 4]
            if 'r%d' % d in regs: o += 'r%d = %s; ' % (d, KIND[kind](src) + kv(k) if kind in KIND else str(k))
        ops[x[0]] = o
    live = [l for l in ops if ops[l]]
    name = {l: i + 1 for i, l in enumerate(live)}
    wide = lambda v: 'unsigned char' if v < 256 else 'unsigned short'
    arr = lambda nm, ty, v: 'static const %s %s[%d] = {%s};\n' % (ty, nm, len(v), ','.join(map(str, v)))
    P = m[2]
    cls, atom = get('class')[0], get('atom')[0]
    ov = [name.get(op[s][c], 0) for s in range(n) for c in range(nc)]
    d = arr(P + '_cls', 'unsigned char', cls) + arr(P + '_nx', wide(n), [v for s in range(n) for v in nx[s]] + [n] * nc)
    if live: d += arr(P + '_op', wide(max(ov)), ov + [0] * nc)
    # what a walk that ends in a state reads: by the class of the next byte, the last newline, the text's end
    d += 'static const short %s_rd[%d] = {%s};\n' % (P, n * (ncls + 2), ','.join(str(v if settled[s] < 0 else settled[s]) for s in range(n) for v in rd[s]))
    at0 = {(f, k): (s, l) for f, k, s, l in get('rstart')}
    ent = ''
    for f in (0, 1):
        if f and 'int retry' not in m[3]: continue
        rows = [at0.get((f, k), (n, 0)) for k in range(natoms + 1)]
        ent += ('    if (%s) switch (at == 0 ? 0 : 1 + %s_at[%s_cls[subject[at - 1]]]) {\n' % ('retry' if f else '!retry' if 'int retry' in m[3] else '1', P, P)
                + ''.join('    case %d: st = %d; %sbreak;\n' % (k, s, ops.get(l, '')) for k, (s, l) in enumerate(rows)) + '    }\n')
    d += arr(P + '_at', 'unsigned char', atom)
    last = "        if (at + 1 == subject_length && subject[at] == '\\n') c = %d;\n" % ncls if nl else ''
    walk = ('    while (at < match_end) {\n        unsigned c = %s_cls[subject[at]];\n%s        const unsigned x = st * %d + c;\n        st = %s_nx[x];\n        at++;\n' % (P, last, nc, P)
            + ('        switch (%s_op[x]) {\n        case 0: break;\n%s        }\n' % (P, ''.join('        case %d: %sbreak;\n' % (name[l], ops[l]) for l in live)) if live else '') + '    }\n'
            + '    if (st == %d) __builtin_trap();\n' % n
            + '    unsigned c = at == subject_length ? %d : %s_cls[subject[at]];\n%s' % (ncls + 1, P, last.replace('        ', '    ', 1))
            + '    switch (%s_rd[st * %d + c]) {\n' % (P, ncls + 2))
    vals = ''
    for x in get('reading'):
        vals += '    case %d:\n' % x[0]
        for e, j in enumerate(range(1, len(x), 3)):
            kd, src, k = x[j:j + 3]
            vals += '        moved[%d] = %s;\n' % (e, VAL[kd](src, k, kv))
        vals += '        return;\n'
    return d + m[1] + m[2] + m[3] + m[4] + '    unsigned st = %d;\n' % n + m[5] + ent + walk + vals + '    default: __builtin_trap();\n    }' + m[7]

KIND, VAL = {}, {}
def kinds():
    """the numbers of the listing's kinds, from the header that defines them"""
    h = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(os.environ['PCREC_REAL']))), 'src/opt/mark_regs.h')).read()
    e = {}
    for body in re.findall(r'enum[^{]*\{(.*?)\}', h, re.S):
        v = -1
        for x in re.sub(r'/\*.*?\*/', '', body, flags=re.S).split(','):
            if not x.strip(): continue
            k, _, w = x.partition('=')
            v = int(w) if w.strip() else v + 1
            e[k.strip()] = v
    KIND.update({e['PCREC_MO_REG']: lambda s: 'r%d' % s, e['PCREC_MO_POS']: lambda s: 'at', e['PCREC_MO_START']: lambda s: 'match_start'})
    VAL.update({e['PCREC_MV_UNSET']: lambda s, k, kv: 'PCREC_UNSET', e['PCREC_MV_END']: lambda s, k, kv: 'match_end' + kv(-k),
                e['PCREC_MV_START']: lambda s, k, kv: 'match_start' + kv(k), e['PCREC_MV_REG']: lambda s, k, kv: 'r%d' % s + kv(k)})

def change(c, form, args=()):
    f, _, k = form.partition(':')
    if f == 'asis' or '__groups(const' not in c: return c
    if f in ('attr', 'attrvn'):
        what = '"O1"' if f == 'attr' else '"no-tree-fre", "no-tree-pre", "no-code-hoisting"'
        return WALK.sub(lambda m: m[0].replace('((noinline))', '((noinline, optimize(%s)))' % what, 1), c)
    if f in ('hide', 'hideall'):
        def hide(m):
            v = ['at'] + (re.findall(r'ptrdiff_t (r\d+);', m[4]) if f == 'hideall' else [])
            return m[1] + m[2] + m[3] + (m[4].replace(';', ' = 0;').replace('match_start = 0', 'match_start') if f == 'hideall' else m[4]) + m[5] + \
                re.sub(r'(?m)^(s\d+):\n(?!    goto )', lambda x: x[0] + ''.join('    __asm__("" : "+g"(%s));\n' % r if r != 'at' else '    __asm__("" : "+r"(at));\n' for r in v), m[6]) + m[7]
        return WALK.sub(hide, c)
    if f == 'memory': return WALK.sub(lambda m: m[0].replace('    ptrdiff_t at = ', '    volatile ptrdiff_t at = ', 1), c)
    if f == 'doors': return WALK.sub(doors, c)
    if f == 'doorsw': return WALK.sub(lambda m: doors(m, False), c)
    if f == 'switch': return WALK.sub(switch, c)
    if f == 'funcs': return WALK.sub(lambda m: funcs(m, int(k)), c)
    if f == 'table':
        if len(WALK.findall(c)) != 1:
            print('variant: %d walks, no table' % len(WALK.findall(c)), file=sys.stderr)
            return c
        kinds()
        return WALK.sub(lambda m: table(m, args), c)
    raise SystemExit('no form ' + form)

if __name__ == '__main__':
    if 'PCREC_REAL' not in os.environ:
        sys.stdout.write(change(sys.stdin.read(), sys.argv[1]))
        raise SystemExit
    a = sys.argv[1:]
    r = subprocess.run([os.environ['PCREC_REAL'], *a], capture_output=True)
    sys.stderr.buffer.write(r.stderr)
    out = r.stdout.decode('latin-1')
    if r.returncode == 0:
        la = [os.fsencode(x) for x in a]
        if '-o' in a: j = a.index('-o'); la = la[:j] + la[j + 2:]
        out = change(out, os.environ['VARIANT'], [*la, b'-o', os.environ.get('VARIANT_TMP', '/var/tmp/pcrec-pcrec/scratch/gccwork/tmp').encode() + b'/l%d.c' % os.getpid()])
    sys.stdout.buffer.write(out.encode('latin-1'))
    raise SystemExit(r.returncode)
