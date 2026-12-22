r"""cells.py -- the span model over pcrec's REAL byte classes: is `HOST & [~]OPERAND..` inside the limits every pattern has (D213)?
Grown from r266's CENSUS critic's r266/cells.py (its parser and class partition); added: UTF-8, anchors, both polarities' built AND
minimized counts, every mandatory machine against each limit, refusal by the anchor rule, calibration against pcrec's build trace.
   python3 cells.py [-u] 'HOST' '[~]OPERAND'...      one program (-u: UTF-8)
   python3 cells.py stacks [JOBS]                    the committed filter stacks (out/rev1/stacks.txt)
   python3 cells.py census|check FILE                census_family.txt: the frozen census's size half and its tally | parse it only, no counts
   python3 cells.py tally FILE                       the tally of a saved `census` output (out/rev3/census.txt)
   python3 cells.py programs FILE                    census_programs.tsv: the frozen reach list, its tally and its printed answers
   python3 cells.py calib PCREC                      plain patterns: model vs `PCREC_DFA_BUILD_TRACE=1 PCREC`; red on a difference
Not `\p{..}`: the owner set `\p{L}+` aside as sizing evidence (D213). Counts are the MODEL's; pcrec builds no `&` yet."""
import multiprocessing as mp, os, re, subprocess, sys, time
import spanmodel as M
STATES, ENTRIES, LOOK, EMITTED = 32000, 2000000, 16384, 135000       # limits.def: PCREC_MAX_DFA_STATES_TABLE, _TABLE_ENTRIES, _LOOKAROUND_DFA_CELLS; EMITTED: span_row.md's census term
CH = lambda bs: ''.join(map(chr, sorted(bs)))
ALL = frozenset(range(256)); ASCII = frozenset(range(128)); NL = frozenset([10])
DG = frozenset(b'0123456789'); WD = frozenset(b'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_'); SP = frozenset(b' \t\n\r\f\v')
R_ = lambda a, b: ('c', CH(range(a, b + 1)))
T = R_(0x80, 0xBF)
HIGH = [('cat', R_(0xC2, 0xDF), T), ('cat', R_(0xE0, 0xE0), R_(0xA0, 0xBF), T), ('cat', ('c', CH({*range(0xE1, 0xED), 0xEE, 0xEF})), T, T), ('cat', R_(0xED, 0xED), R_(0x80, 0x9F), T),
        ('cat', R_(0xF0, 0xF0), R_(0x90, 0xBF), T, T), ('cat', R_(0xF1, 0xF3), T, T, T), ('cat', R_(0xF4, 0xF4), R_(0x80, 0x8F), T, T)]
def parse(s, u, ops=False):
    i = 0
    def neg(S): return ('alt', ('c', CH(ASCII - S)), *HIGH) if u else ('c', CH(ALL - S))      # every character outside the ASCII set S
    def alt():
        nonlocal i
        xs = [conj()]
        while i < len(s) and s[i] == '|': i += 1; xs.append(conj())
        return xs[0] if len(xs) == 1 else ('alt',) + tuple(xs)
    def conj():                          # the package's level (`ops` only): L & [~]F & .., looser than a sequence, tighter than `|`
        nonlocal i
        a = cat(); fs = []
        while ops and i < len(s) and s[i] == '&':
            i += 1; n = s[i:i+1] == '~'; i += n; fs.append((n, cat()))
        return ('and', a, tuple(fs)) if fs else a
    def cat():
        nonlocal i
        xs = []
        while i < len(s) and s[i] not in ('|)&' if ops else '|)'): xs.append(post())
        return ('e',) if not xs else xs[0] if len(xs) == 1 else ('cat',) + tuple(xs)
    def esc():
        nonlocal i
        c = s[i]; i += 1
        return {'d': DG, 'w': WD, 's': SP, 'n': NL, 't': frozenset(b'\t')}.get(c) or frozenset([ord(c)])
    def post():
        nonlocal i
        c = s[i]; i += 1
        if c == '(':
            if s.startswith('?:', i): i += 2; a = alt()
            elif s.startswith('?s:.)', i): i += 4; a = neg(frozenset())
            else: raise ValueError('not modelled: (' + s[i:i+3])
            assert s[i] == ')'; i += 1
        elif c == '.': a = neg(NL)
        elif c in '^$': a = (c,)
        elif c == '\\':
            if s[i] in 'zZA': a = ({'z': 'z', 'Z': '$', 'A': '^'}[s[i]],); i += 1
            elif s[i] in 'DWS': S = {'D': DG, 'W': WD, 'S': SP}[s[i]]; i += 1; a = neg(S)
            elif s[i] in 'bBGKpPRX123456789': raise ValueError('not modelled: \\' + s[i])
            else: a = ('c', CH(esc()))
        elif c == '[':
            n = s[i] == '^'; i += n; S = set()
            while s[i] != ']':
                if s[i] == '\\': i += 1; S |= esc(); continue
                lo = ord(s[i]); i += 1
                if s[i] == '-' and s[i+1] != ']': hi = ord(s[i+1]); i += 2; S |= set(range(lo, hi + 1))
                else: S.add(lo)
            i += 1
            assert max(S) < 128; a = neg(S) if n else ('c', CH(S))
        elif ord(c) > 127: b = c.encode() if u else c.encode('latin-1'); a = ('cat',) + tuple(('c', chr(x)) for x in b) if len(b) > 1 else ('c', chr(b[0]))
        else: a = ('c', c)
        while i < len(s) and s[i] in '*+?{':
            if s[i] == '{':
                j = s.index('}', i); t = s[i+1:j].split(','); lo = int(t[0]); hi = lo if len(t) == 1 else (int(t[1]) if t[1] else None); i = j + 1
            else: lo, hi = {'*': (0, None), '+': (1, None), '?': (0, 1)}[s[i]]; i += 1
            g = not s.startswith('?', i); i += not g
            a = ('rep', a, lo, hi, g)
        return a
    r = alt(); assert i == len(s), (s, i); return r
def leaves(a, out):
    if a and a[0] == 'c': out.add(a[1]); return
    for x in a:                          # every element: an `&` node's operand list is a tuple of (neg, operand) pairs
        if isinstance(x, tuple): leaves(x, out)
def programs(path):
    """census_programs.tsv: the tally, and every working program's package pattern against the document's printed SEARCHED answer."""
    from collections import Counter
    n = bad = 0; T = Counter()
    for l in open(path, encoding='utf-8'):
        if l.startswith('#'): continue
        src, prog, where, verdict, row, pat, opt, subj, want = l.rstrip('\n').split('\t')
        T[verdict, row] += 1
        if verdict != 'works': continue
        def fold(a): return ('c', CH({ord(y) for c in a[1] for y in ((c.lower(), c.upper()) if c < '\x80' else c)})) if a[0] == 'c' else tuple(fold(x) if isinstance(x, tuple) else x for x in a)
        P = parse(pat, False, True); P = fold(P) if opt == 'i' else P
        if subj == '-': M.prep(P); continue
        M.SIGMA = CH({ord(c) for c in subj}); M._cc.clear(); n += 1
        P = clip(P); d = M.DEF(P, subj); w = None if want == 'FAILS' else (int(want.split('@')[1]), int(want.split('@')[1]) + len(want.split('@')[0]))
        ok = d[1] == w and M.MACH(P, subj) == d and M.P2(P, subj) == d
        bad += not ok
        if not ok: print('WRONG', src, pat, repr(subj), 'want', w, 'definition', d, 'machine', M.MACH(P, subj), 'libpcre2', M.P2(P, subj))
    for k, v in sorted(T.items()): print('%-8s %-10s %d' % (*k, v))
    print('%d programs; %d working ones run against the printed answer, %d wrong' % (sum(T.values()), n, bad)); return bad
def clip(a):
    """Every byte set cut down to the subject's bytes, so that its text can be written for python and libpcre2."""
    return ('c', ''.join(c for c in M.SIGMA if c in a[1]) or '\x01') if a[0] == 'c' else tuple(clip(x) if isinstance(x, tuple) else x for x in a)
def machine(m, cap):
    """(built, minimized) or None past `cap` built states."""
    return m.explore(cap)
def run(host, ops=(), u=False, cap=STATES):
    """The program's counts, or the anchor rule's refusal. Classes: one joint partition of the program's byte sets."""
    P = parse(host, u); O = [(o[0] == '~', parse(o[o[0] == '~':], u)) for o in ops]
    if O: P = ('and', P, tuple(O))
    try: P = M.prep(P)                                  # before the classes are renamed: the newline is still a newline
    except M.Refused as e: return dict(refused=type(e).__name__)
    sets = set(); leaves(P, sets); part = {}
    for b in range(256): part.setdefault(tuple(chr(b) in s for s in sets), []).append(b)
    reps = [(chr(0x100 + k), chr(v[0])) for k, v in enumerate(part.values())]
    M.SIGMA = ''.join(r for r, _ in reps); M._cc.clear()
    def mp_(a): return ('c', ''.join(r for r, b in reps if b in a[1])) if a[0] == 'c' else tuple(mp_(x) if isinstance(x, tuple) else x for x in a)
    Q = mp_(P); k = len(reps); t = time.time()
    ck = [M.checker(c)[3] for _, c in Q[2]] if O else []; rk = [M.checker(M.rev(c))[3] for _, c in Q[2]] if O else []
    f, r, h = machine(M.Search(Q), cap), machine(M.Mach(Q, 'reverse'), cap), machine(M.Mach(Q, 'here'), cap)
    cells = None if not f or not r else (f[0] + r[0] + sum(ck) + sum(rk)) * k
    over = [n for n, m in (('search', f), ('reverse', r)) if m is None or m[0] * k > ENTRIES]
    must = None if not f or not r else (f[1] + r[1]) * k           # the size ladder drops the match-here machine before it refuses
    small = None if must is None else must + (h[1] * k if h and h[0] <= 4096 else 0)
    if must and must > EMITTED: over.append('emitted cells')
    return dict(classes=k, operands=ck, search=f, reverse=r, here=h, cells=cells, table=small, must=must, over=over, secs=round(time.time() - t, 1))
def line(name, r):
    if 'refused' in r: return '%-58s refused by the anchor rule: %s' % (name, r['refused'])
    p = lambda m: 'past %d' % STATES if m is None else '%d/%d' % m
    return '%-58s classes %-3d search %-13s reverse %-11s match-here %-11s built cells %-7s emitted cells %-7s mandatory %-7s %s' % (
        name, r['classes'], p(r['search']), p(r['reverse']), p(r['here']), r['cells'] or '-', r['table'] or '-', r['must'] or '-',
        'REFUSED: ' + ', '.join(r['over']) if r['over'] else ('ok, over 16384' if r['cells'] > LOOK else 'ok'))
A = r'(?s:.)'
C = lambda s: A + '*(?:' + s + ')' + A + '*'
S = lambda s: '(?:' + s + ')' + A + '*'
E = lambda s: A + '*(?:' + s + ')'
L = lambda lo, hi: A + '{%s,%s}' % (lo, hi)
_s = r'"(?:[^"\\\n]|\\.)*"'; _ws = r'[ \t]*'
_ma = _ws + _s + _ws + ':' + _ws + r'(?:%s|-?\d+(?:\.\d+)?|(?:true|false|null))' % _s + _ws
JROW = lambda k, v: r'\{(?:%s,)*%s"%s"%s:%s%s%s(?:,%s)*\}' % (_ma, _ws, k, _ws, _ws, v, _ws, _ma)     # predfind1_evidence/lockstep.py's rows
JS = [JROW('ts', r'"2024-0[1-3]-(?:0[1-9]|[12]\d|3[01])"'), JROW('level', '"error"'), JROW('msg', r'"(?:[^"\\\n]|\\.)*timeout(?:[^"\\\n]|\\.)*"'),
      JROW('host', r'"web\d"'), JROW('code', r'5\d\d'), JROW('user', _s), JROW('svc', r'"(?:auth|billing)"'), JROW('lat', r'[1-9]\d{2,}')]
STACKS = [
    ('number: 1..999, not 7.., even', r'\d+', [r'[1-9]\d{0,2}', r'~7\d*', r'\d*[02468]'], False),
    ('word: starts a, not ending ing, not containing foo', r'\w+', [S('a'), '~' + E('ing'), '~' + C('foo')], False),
    ('same, UTF-8, host [^ ]+', r'[^ ]+', [S('a'), '~' + E('ing'), '~' + C('foo')], True),
    ('password: length 8..20, digit, upper', '[!-~]+', [L(8, 20), C(r'\d'), C('[A-Z]')], False),
    ('the same and a lower', '[!-~]+', [L(8, 20), C(r'\d'), C('[A-Z]'), C('[a-z]')], False),
    ('line: error, timeout, not debug', '.+', [C('error'), C('timeout'), '~' + C('debug')], False),
    ('the same, UTF-8', '.+', [C('error'), C('timeout'), '~' + C('debug')], True),
    ('the same (byte), starts 2026, ends ms', '.+', [C('error'), C('timeout'), '~' + C('debug'), S('2026'), E('ms')], False),
    ('line: length <= 20, error, not debug', '.+', [L(0, 20), C('error'), '~' + C('debug')], False),
    ('line: length <= 40, error, not debug', '.+', [L(0, 40), C('error'), '~' + C('debug')], False),
    ('line: length <= 80, error, not debug', '.+', [L(0, 80), C('error'), '~' + C('debug')], False),
    ('.* & a.{13}', '.*', ['a.{13}'], False),
    ('.* & a.{14}', '.*', ['a.{14}'], False),
    ('.* & a.{15}', '.*', ['a.{15}'], False)] + [('JSONL line, %d rows' % k, r'[^\n]+', JS[:k], False) for k in (1, 2, 3, 4)]
def family(path):
    for l in open(path, encoding='utf-8'):
        l = l.rstrip('\n')
        if l.startswith('#') or not l: continue
        g, e, h, *o = l.split('\t')
        n = '%s: %s & %s' % (g, h, ' & '.join(o))
        yield (n, r'[^\n]+', JS[:int(o[0])], False) if h == 'JSONL' else (n, h, o, e == 'utf8')
def one(t): return line(t[0], run(*t[1:]))
def tally(lines):
    """One line per group. `REFUSED:` marks a program over the limits; `ok, over 16384` fits."""
    for g in ('three', 'many', 'report'):
        G = [l for l in lines if l.startswith(g + ': ')]
        print('tally: %-7s %2d of %2d over' % (g, sum('REFUSED:' in l for l in G), len(G)))
CALIB = [('a.{8}', 0), ('(?:a|b)*a(?:a|b){6}', 0), ('[^,]+', 1), ('\\d+x', 0), ('.*é.*', 1), ('[a-z]{3,20}@[a-z]+\\.com', 0), ('(?:ab|a)+b?', 0), ('a.{12}', 0)]
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'check':
        F = list(family(a[1]))
        for n, h, o, u in F: [parse(x, u) for x in [h] + [y[y[0] == '~':] if y else y for y in o]]
        for g in ('three', 'many', 'report'): print('%-7s %2d programs parse, filters each %s' % (g, sum(f[0].startswith(g) for f in F), sorted({len(f[2]) for f in F if f[0].startswith(g)})))
    elif a[0] == 'programs': sys.exit(programs(a[1]) != 0)
    elif a[0] in ('stacks', 'census'):
        T = STACKS if a[0] == 'stacks' else list(family(a.pop(1)))
        with mp.Pool(int(a[1]) if len(a) > 1 else 3) as pool:
            out = []
            for l in pool.imap(one, T): print(l, flush=True); out.append(l)
        if a[0] == 'census': tally(out)
    elif a[0] == 'tally': tally(list(open(a[1], encoding='utf-8')))
    elif a[0] == 'calib':
        bad = 0
        for p, u in CALIB:
            r = run(p, u=bool(u))
            out = os.path.join(os.environ.get('PCREC_TMPDIR', '/var/tmp/pcrec-' + os.environ.get('USER', 'pcrec')), 'cells_calib.c')
            e = subprocess.run([a[1], '-p', 'rx', '-e', 'utf8' if u else 'byte', '-o', out, '--pattern', p], env=dict(os.environ, PCREC_DFA_BUILD_TRACE='1'), capture_output=True, text=True).stderr
            g = {m[0]: tuple(map(int, m[1:])) for m in re.findall(r'site=(search|reverse|match-here)\s+interned=(\d+).*?minimized=(\d+)\s+ncell=(\d+)', e)}
            w = {n: r[k] + (r['classes'],) for n, k in (('search', 'search'), ('reverse', 'reverse'), ('match-here', 'here'))}
            bad += g != w; print('%-26s %-5s %s%s' % (p, 'utf8' if u else 'byte', 'equal ' + str(w) if g == w else 'DIFFERS model %s pcrec %s' % (w, g), ''))
        print('calibration: %d of %d differ' % (bad, len(CALIB))); sys.exit(bad != 0)
    else:
        u = a[0] == '-u'; a = a[u:]; print(line(' & '.join(a), run(a[0], a[1:], u)))
