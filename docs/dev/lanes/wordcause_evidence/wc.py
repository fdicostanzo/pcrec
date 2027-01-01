"""wordcause: hand-made variants of main's and unit C's walker text, one change each, checked against the unedited text and timed in one program.
   wc.py build OUT MAIN_PCREC UNITC_PCREC ARMS [SELECT]    wc.py time OUT CORE PLACEMENTS    wc.py verdict OUT
ARMS: one letter an arm (EDITS below), comma separated, the first is main. Answers: every arm against main's from the first starts of every text."""
import sys, os, re, json, glob, random, subprocess, collections, time, statistics as st
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); L = H + '/..'; sys.path[:0] = [H, L + '/walkerfix_evidence', L + '/walkerc_evidence']
import arms, family as F, kinds as K
LAY = 20
LOOP = re.compile(r'(\ns(\d+):\n)    while \(at < end && (\w+)\[subject\[at\]\]\) at\+\+;\n((?:(?!\ns\d+:).)*?)    switch \((\w+)\[subject\[at\+\+\]\]\) \{\n(.*?)    default:( .*?)\n    \}\n', re.S)
SW = re.compile(r'    switch \((\w+)\[subject\[at\+\+\]\]\) \{\n((?:    case (?:(?!    \}\n).)*?)?)    default:( .*?)\n    \}\n', re.S)
def table(t, name): return [int(z) for z in re.findall(r'\d+', re.search(re.escape(name) + r'\[256\] = \{(.*?)\}', t, re.S)[1])]
def noloop(t, only=None):
    """a wide state's bytes that stay: no loop, one way more of its switch, back to the state (the writer's row `way`)"""
    def sub(m):
        head, s, sett, mid, cls, cases, dflt = m.groups(); S, C = table(t, sett), table(t, cls); n = 1 + max(C)
        stay = {C[b] for b in range(256) if S[b]}; assert not stay & {C[b] for b in range(256) if not S[b]}, 'a class that both stays and leaves'
        named = {int(z) for z in re.findall(r'case (\d+):', cases)}; rest = [k for k in range(n) if k not in stay and k not in named]
        return head + mid + '    switch (%s[subject[at++]]) {\n%s' % (cls, cases) + ('    %s%s\n' % (' '.join('case %d:' % k for k in rest), dflt) if rest else '') + '    default: goto s%s;\n    }\n' % s
    return LOOP.subn(sub, t)
def rotated(t):
    """the loop with its test at the bottom: one taken jump a byte"""
    return re.subn(r'    while \((at < end && \w+\[subject\[at\]\])\) at\+\+;\n', r'    if (\1) { do at++; while (\1); }\n', t)
def tables(t):
    """every switch of the walk as a table of addresses"""
    def sub(m):
        cls, cases, dflt = m.groups(); n = 1 + max(table(t, cls)); to = [dflt] * n
        for l in cases.splitlines():
            for k in re.findall(r'case (\d+):', l): to[int(k)] = l.rsplit(':', 1)[1]
        g = [re.fullmatch(r' goto (\w+);', z) for z in to]
        if not all(g): return m[0]
        return '    {\n    static const void *const to[%d] = { %s };\n    goto *to[%s[subject[at++]]];\n    }\n' % (n, ', '.join('&&' + z[1] for z in g), cls)
    return SW.subn(sub, t)
def nocopy(t):
    """gcc may not keep `at` and `at + 1` in two registers: no landing pad (`mov; jmp`) on the ways of a switch.  A probe, not a form: the emitted text has no asm"""
    return re.subn(r'    switch \((\w+)\[subject\[at\+\+\]\]\) \{', r'    c = \1[subject[at]];\n    at++; __asm__("" : "+r"(at));\n    switch (c) {', t.replace('size_t at = start,', 'unsigned c; size_t at = start,'))
def pads(t):
    """tables() text: about half of the ways of every state first land on a `mov; jmp` of their own, as gcc writes the switch's: at 80 words as many as gcc made"""
    k = [0]; out = []; R = random.Random(1)
    def sub(m):
        names = re.findall(r'&&(\w+)', m[2]); k[0] += 1; mine = {z: 'p%d_%s' % (k[0], z) for z in dict.fromkeys(names) if R.random() < .48}
        out.extend('%s: __asm__ volatile("mov %%0, %%0 # %s" : "+r"(at)); goto %s;\n' % (l, l, z) for z, l in mine.items())
        return m[1] + ', '.join('&&' + mine.get(z, z) for z in names) + m[3]
    t = re.sub(r'(static const void \*const to\[\d+\] = \{ )(.*?)( \};)', sub, t); a = re.search(r'\ns\d+:\n', t).start(); b = t.index('\ndone:', a) + 1
    return t[:b] + 'goto done;\n' + ''.join(out) + t[b:], k[0]
def norange(t):
    """every class is a case: gcc needs no range test, and no subtraction, in front of the jump"""
    def sub(m):
        n = 1 + max(table(t, m[1])); have = {int(z) for z in re.findall(r'case (\d+):', m[2])}; rest = [k for k in range(n) if k not in have]
        return '    switch (%s[subject[at++]]) {\n%s%s    default: __builtin_unreachable();\n    }\n' % (m[1], m[2], '    %s%s\n' % (' '.join('case %d:' % k for k in rest), m[3]) if rest else '')
    return SW.subn(sub, t)
def offsets(t):
    """tables() text: the table holds 4-byte distances, as a switch's does: one addition more before the jump"""
    return re.subn(r'static const void \*const to\[(\d+)\] = \{ (.*?) \};\n    goto \*to\[(.*)\];\n', lambda m: 'static const int to[%s] = { %s };\n    goto *(&&done + to[%s]);\n' % (m[1], re.sub(r'&&\w+', lambda z: z[0] + ' - &&done', m[2]), m[3]), t)
def late(t):
    """tables() text: the address is known 3 cycles later, nothing else"""
    return re.subn(r'    goto \*(to\[.*\]);\n', r'    const void *go = \1; __asm__("add $0, %0\\n\\tadd $0, %0\\n\\tadd $0, %0" : "+r"(go) : : "cc"); goto *go;\n', t)
def register(t):
    """tables() text: the address goes through a register, no cycle added (the control of late())"""
    return re.subn(r'    goto \*(to\[.*\]);\n', r'    const void *go = \1; __asm__("" : "+r"(go)); goto *go;\n', t)
def entry(t):
    """the walk enters its first state as main's does, by an address: gcc then cannot make the first state's jump one with the entry's"""
    m = re.search(r'\n +goto (s\d+);\n(?=s\d+:\n)', t)
    return (t[:m.start()] + '\n        { const void *in = &&%s; __asm__("" : "+r"(in)); goto *in; }\n' % m[1] + t[m.end():], 1) if m else (t, 0)
def entry_c(t):
    """entry() in plain C"""
    m = re.search(r'\n +goto (s\d+);\n(?=s\d+:\n)', t)
    return (t[:m.start()] + '\n        goto *(at == end ? &&done : &&%s);\n' % m[1] + t[m.end():], 1) if m else (t, 0)
def mainloop(t):
    """main's text: a wide state whose bytes stay (more than two of them) first passes them in a loop"""
    p = re.search(r'(\w+)_byte_class\[256\]', t)[1]; C = table(t, p + '_byte_class'); n = 0
    for i, row in re.findall(p + r'_targets_(\d+)\[\d+\] = \{(.*?)\};', t, re.S):
        g = re.findall(r'&&(\w+)', row); stay = [g[C[b]] == '%s_s%s' % (p, i) for b in range(256)]
        if sum(stay) <= 2 or len(set(g)) < 4: continue
        lab = '%s_s%s: __attribute__((unused));\n' % (p, i); assert t.count(lab) == 1; n += 1
        t = t.replace(lab, lab + '        { static const unsigned char stay[256] = { %s };\n        while (scan_position < subject_length && stay[subject[scan_position]]) scan_position++; }\n' % ','.join('%d' % z for z in stay))
    return t, n
ID = lambda t: (t, 1)
def both(f, g): return lambda t: (lambda a: (g(a[0])[0], min(a[1], g(a[0])[1])))(f(t))
EDITS = {'t': ('main', 0, ID), 'u': ('main again', 0, ID), 'm': ('main, loop added', 0, mainloop),
         'c': ('unit C', 1, ID), 'd': ('unit C again', 1, ID), 'w': ('unit C, no loop', 1, noloop), 'r': ('unit C, rotated loop', 1, rotated),
         'l': ('C with tables', 1, tables), 'x': ('C tables no loop', 1, both(noloop, tables)), 'n': ('C, no loop, no range test', 1, both(noloop, norange)), 'o': ('C, no range test', 1, norange), 'f': ('C tables no loop, 4-byte distances', 1, both(both(noloop, tables), offsets)), 'y': ('C tables no loop, jump 3 cycles late', 1, both(both(noloop, tables), late)), 'z': ('C tables no loop, address in a register', 1, both(both(noloop, tables), register)), 'e': ('C tables no loop, entry by address', 1, both(both(noloop, tables), entry)), 'h': ('C tables no loop, entry by address, plain C', 1, both(both(noloop, tables), entry_c)), 'q': ('C with tables, entry by address', 1, both(tables, entry)), 'a': ('C, few pads', 1, nocopy), 'b': ('C, no loop, few pads', 1, both(noloop, nocopy)), 'p': ('C tables no loop, pads added', 1, both(both(noloop, tables), pads))}
W20, N8 = '|'.join(F.words(20)), '|'.join(F.words(9, 9))
def begun_by(letters):
    """8 words, each begun by one of these letters in turn"""
    r = random.Random(letters); return [letters[i % len(letters)] + ''.join(r.choice('aeiou') + r.choice('bcdfghklmnprst') for _ in range(2)) for i in range(8)]
def patterns():
    if os.environ.get('WC_SWEEP'):        # lists that differ in how often a word begins
        for l in ('zjqxk', 'vkjbz', 'kvbgpx', 'bgvpyw', 'pygwbf', 'fmuclg', 'dlucmf', 'rhdlcu', 'hsrnid', 'taoins', 'etaoinsh'): p = '^.*(?:%s)' % '|'.join(begun_by(l)); yield 'sweep', '', p, 'begun by ' + l, ('^.*(..)', 8)
        return
    for f in F.FORMS:
        for n in F.SIZES: yield 'list', '', F.pat(f, n), '%s %d' % (f, n), (f, n)
    yield 'list', 'i', F.pat('^.*(..)', 20), '^.*(..) 20 caseless', ('^.*(..)', 20)
    yield 'A&B', '', '^(?:.*(?:%s).*&~.*(?:%s).*)$' % (W20, N8), '^(.*(20).*&~.*(9).*)$', ('^.*(..)', 20)
    yield 'A&B', '', '^(?:.*(?:%s)&.*[aeiou]{2}.*)' % W20, '^(.*(20)&.*[aeiou]{2}.*)', ('^.*(..)', 20)
    for fl, p in (('', r'(?m:^)(?:.*&.*ERROR.*&~.*healthcheck.*)(?m:$)'), ('u', r'^\p{L}+'), ('', r'(?m:^)(?:.*&.*ERROR.*&~.*(?:retry|timeout).*)(?m:$)')): yield 'other', fl, p, p[:46], None
def pieces(letters, n, size, seed):
    """n different pieces of this tree's prose, in the style of family.py's"""
    fs = sorted(glob.glob(L + '/../../spec/*.md')) + sorted(glob.glob(L + '/../../design/**/*.md', recursive=True))
    t = ''.join(open(f, encoding='utf-8').read().lower() for f in fs); t = ''.join(c for c in t if 'a' <= c <= 'z' or not letters and c in ' ,.:-0123456789')
    m = len(t) // size; assert m >= n; r = random.Random(seed); return [t[i * size:(i + 1) * size] for i in sorted(r.sample(range(m), n))]
def texts(k, fam, base):
    R = random.Random('wordcause %r' % (k,)); m = arms.machine(base); S = [s for s in arms.texts(m, R) + arms.texts(m, R) if s][:1024]
    le = fam[0][1] == '[' if fam else 'u' in k[0]; end = (lambda s: s[:-5] + R.choice(F.words(fam[1]))[:9]) if fam else (lambda s: s)
    return {'S': S, 'W3': [end(s).encode() for s in pieces(le, 64, 2600, 1)], 'W4': [end(s).encode() for s in pieces(le, 256, 2600, 2)]}
def stay(fn):
    """what the bytes that stay in the first looping wide state weigh among those that do not end the walk, by pcrec's default rates; its ways"""
    t = open(fn).read(); m = LOOP.search(t)
    if not m: return None
    rate = [0] * 256
    for k, v in re.findall(r'^ +row ([0-9a-f]{2}) (\d+)', open(L + '/../../../src/findings/default.rxt').read().split('analysis default')[1], re.M): rate[int(k, 16)] = int(v)
    S, C = table(t, m[3]), table(t, m[5]); g = {int(k): l.rsplit('goto ', 1)[1] for l in m[6].splitlines() for k in re.findall(r'case (\d+):', l)}; go = lambda b: g.get(C[b], m[7].split('goto ')[1]); live = [b for b in range(256) if S[b] or go(b) != 'done;']
    return '%.2f, %d ways' % (sum(rate[b] for b in live if S[b]) / sum(rate[b] for b in live), len({go(b) for b in live if not S[b]}))
def build(O, main, unitc, names, select='.'):
    os.makedirs(O); names = ['Z' + z for z in names.split(',')]; pop = []
    def one(a):
        i, (kind, fl, p, name, fam) = a; k = (fl, p.encode()); d = '%s/%d' % (O, i); os.makedirs(d); T = {}; n = {}
        def emit(w, pre): r = subprocess.run([w, '-p', pre, '--features', K.feats(k), '-o', '-', *K.args(k)], capture_output=True); assert not r.returncode, (name, r.stderr[-300:]); return r.stdout.decode('latin-1')
        for z in names: what, src, ed = EDITS[z[1:]]; T[z], n[z] = ed(emit((main, unitc)[src], z))
        assert all('DFA_SCAN "attempt"' in t for t in T.values()), name
        g0 = emit(main, 'Zt'); arms.build(d, T, 'wordcause', LAY); q = {}
        for z, c in texts(k, fam, g0).items(): arms.wr('%s/%s' % (d, z), c); q[z] = sum(map(len, c)) / len(c); arms.ask(d, '%s/%s' % (d, z), 3, k, b'-')
        return dict(i=i, kind=kind, name=name, len=q, edits=n)
    with ThreadPoolExecutor(6) as X: pop = list(X.map(one, [(i, x) for i, x in enumerate(patterns()) if re.search(select, '%d %s' % (i, x[0]))]))
    json.dump(dict(arms=names, pop=pop), open(O + '/pop.json', 'w'))
    for x in pop: print(x['i'], x['name'], 'edits', x['edits'], 'stay %s' % stay('%s/%d/Zc.c' % (O, x['i'])))
def timeit(O, core, lay):
    P = json.load(open(O + '/pop.json')); w = open(O + '/raw.tsv', 'w'); t0 = time.time(); print('load', os.getloadavg(), flush=True)
    for j in range(int(lay)):
        for x in P['pop']:
            for rounds, zs in (('24', ('S', 'W3')), ('8', ('W4',))):
                r = subprocess.run(['setarch', '-R', 'taskset', '-c', core, '%s/%d/x%d' % (O, x['i'], j), 'time', str(j), rounds, '300000', *[q for z in zs for q in (z, '%s/%d/%s' % (O, x['i'], z))]], capture_output=True, text=True, check=True, timeout=300)
                for l in r.stdout.splitlines(): w.write('%d\t%s\t%d\n' % (x['i'], l, j))
    w.close(); print('load', os.getloadavg(), '%.0f s' % (time.time() - t0))
def verdict(O):
    P = json.load(open(O + '/pop.json')); raw = collections.defaultdict(list); A = P['arms']
    for l in open(O + '/raw.tsv'): i, z, arm, *v, j = l.rstrip('\n').split('\t'); raw[int(i), z, arm].append([float(q) for q in v])
    med = lambda *k, c=0: st.median(r[c] for r in raw[k])
    for c, what in ((0, 'cycles'), (2, 'wrong guesses'), (1, 'instructions')):
        print('\n%s a byte (S: a call); noise: the larger distance of the twins\n%-50s %-3s' % (what, 'pattern', 'txt') + ''.join('%9s' % a[1:] for a in A) + '    noise')
        for x in P['pop']:
            for z in x['len']:
                u = x['len'][z] if z != 'S' else 1; v = {a: med(x['i'], z, a, c=c) / u for a in A}
                print('%-50s %-3s' % (x['name'], z) + ''.join('%9.3f' % v[a] if u != 1 else '%9.1f' % v[a] for a in A) + '%9.3f' % max([abs(v[a] - v[b]) for a, b in (('Zt', 'Zu'), ('Zc', 'Zd')) if a in v and b in v] or [0]))
    print('\narms: ' + '; '.join('%s %s' % (a[1:], EDITS[a[1:]][0]) for a in A))
EV = {'wrong': 0xc3, 'wrong_ind': 0xca, 'taken': 0xc4, 'branches': 0xc2, 'btb2': 0x8b, 'redirect': 0x91, 'icmiss': 0x10000188e, 'nofront': 0x1000001a0}
def pmu(O, core, lay, select='.'):
    """the processor's counts a byte on W4 and on P31 (that prose cut into pieces of 31 bytes: short texts that come once)"""
    P = json.load(open(O + '/pop.json')); A = P['arms']
    for x in P['pop']:
        if not re.search(select, str(x['i'])): continue
        d = '%s/%d' % (O, x['i']); D = open(d + '/W4', 'rb').read(); b = b''.join(D[i * 2604 + 4:i * 2604 + 2604] for i in range(len(D) // 2604)); arms.wr(d + '/P31', [b[i:i + 31] for i in range(0, len(b) - 31, 31)])
        open(d + '/arms.h', 'w').write(''.join('X(%s)\n' % p for p in A)); arms.must('gcc', '-O2', '-w', '-I' + d, '-c', H + '/pmu.c', '-o', d + '/pmu.o'); R = collections.defaultdict(list)
        for j in range(int(lay)):
            q = random.Random('pmu %d' % j); o = A[:]; q.shuffle(o); fs = []
            for p in o: open('%s/q%s.s' % (d, p), 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (16 * q.randrange(4) + 64 * q.randrange(256))); fs += ['%s/q%s.s' % (d, p), '%s/%s.o' % (d, p)]
            arms.must('gcc', d + '/pmu.o', *fs, '-o', d + '/pmu', '-z', 'noexecstack')
            for z in ('W4', 'P31'):
                for l in arms.must('setarch', '-R', 'taskset', '-c', core, d + '/pmu', d + '/' + z, '6', *['%x' % e for e in EV.values()]).splitlines(): a, *v = l.split('\t'); R[z, a].append([float(c) for c in v])
        for z in ('W4', 'P31'):
            print('\n%s, %s, a byte\n%-22s%8s' % (x['name'], z, 'arm', 'cycles') + ''.join('%10s' % e for e in EV))
            for a in A: m = [st.median(c) for c in zip(*R[z, a])]; print('%s %-20s%8.2f' % (a[1:], EDITS[a[1:]][0][:20], m[0]) + ''.join('%10.3f' % c for c in m[1:]))
if __name__ == '__main__': {'pmu': pmu, 'build': build, 'time': timeit, 'verdict': verdict}[sys.argv[1]](*sys.argv[2:])
