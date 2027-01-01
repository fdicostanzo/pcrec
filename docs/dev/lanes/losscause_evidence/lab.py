"""losscause: arms of one pattern made by changing one thing in gcc's assembly, timed by job 115's own driver (../freshtext_evidence/fresh.c) on its own texts.
A walk of labels is cut in STATE BLOCKS: a label that a jump through an address can reach, up to its `jmp *`. `layout` puts the blocks at given distances from the function's start and changes nothing else.
Arms are named by two letters; every program holds all arms of a question, each at 0, 16, 32, 48 equally often, in a drawn order (placed.py's way)."""
import sys, os, re, random, subprocess, statistics as st, collections, tempfile
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); L_ = H + '/..'; sys.path[:0] = [L_ + '/placed_evidence']
import placed as PL
P = '/var/tmp/pcrec-pcrec/scratch/placed/prog'; SRC = '/var/tmp/pcrec-pcrec/scratch/freshtext/prog'; SC = '/var/tmp/pcrec-pcrec/scratch/losscause'
def rd(n, a): return open('%s/%d/%s.s' % (P, n, a), encoding='latin-1').read()
def must(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    assert r.returncode == 0, (a[:6], r.stderr[-1500:])
    return r.stdout
class Walk:
    """the walk of one .s: head (the function up to its first block), blocks in order, each (label, text), and what stands between them"""
    def __init__(w, s, p):
        w.p = p; w.s = s; i = s.index('\n%s__search:' % p) + 1; j = s.index('\t.size\t%s__search' % p, i); w.pre, f, w.post = s[:i], s[i:j], s[j:]
        # split at labels; a block: label + endbr64 .. `jmp *reg`, with its alignment before it taken off
        w.seg = []; last = 0
        for m in re.finditer(r'((?:\t\.p2align [^\n]*\n)*)(\.L\d+):\n\tendbr64\n(?:(?!\.L\d+:)[^\n]*\n)*?\tjmp\t\*[^\n]*\n', f):
            w.seg.append((None, f[last:m.start()])); w.seg.append((m[2], f[m.start() + len(m[1]):m.end()])); last = m.end()
        w.seg.append((None, f[last:])); w.blocks = [l for l, _ in w.seg if l]
        q = s; w.tab = {t: re.findall(r'\.L\d+', v) for t, v in re.findall(r'\n([\w.]+):\n((?:\t\.quad\t\.L\d+\n)+)', q)}; w.tab.update({a: w.tab[b] for a, b in re.findall(r'\n\t\.set\t([\w.]+),([\w.]+)', q) if b in w.tab}); reg = dict((r, t) for t, r in re.findall(r'\tleaq\t([\w.]+)\(%rip\), (%r\w+)', w.seg[0][1])); w.to = {}
        for l, b in w.seg:
            if not l: continue
            own = {r: t for t, r in re.findall(r'\tleaq\t([\w.]+)\(%rip\), (%r\w+)', b)}; r = re.search(r'\tmovq\t0?\((%r\w+),%r\w+,8\)', b); w.to[l] = w.tab[own.get(r[1]) or reg[r[1]]]
        w.first = next(t for t, r in re.findall(r'\tleaq\t(\.L\d+)\(%rip\), (%r\w+)', w.seg[0][1]) if t in w.to)
    def text(w, lay=None):
        """lay None: gcc's own text. Else {label: offset from the function's start}: the code that is no block first, then the blocks there, in the order of their offsets"""
        if lay is None: return w.s
        assert set(lay) == set(w.blocks); T = dict((l, b) for l, b in w.seg if l); o = ''.join(b for l, b in w.seg if not l and b.strip() != '.cfi_endproc'.strip()); k = o.rfind('\t.cfi_endproc'); body, tail = o[:k], o[k:]
        for l, q in sorted(lay.items(), key=lambda z: z[1]): body += '\t.org\t%s__search+%d, 0x90\n' % (w.p, q) + T[l]
        return w.pre + body + tail + w.post
def where(s, w):
    """{block label: (offset of the label, offset of its jump)} from the function's start, read from the assembled object"""
    q = re.sub(r'\.L(?=\d)', 'LL_', s); f = q.index('\n%s__search:' % w.p); e = q.index('\t.size\t%s__search' % w.p); i = [0]
    def mark(m): i[0] += 1; return 'JJ_%d:\n' % i[0] + m[0]
    q = q[:f] + re.sub(r'\tjmp\t\*', mark, q[f:e]) + q[e:]; d = tempfile.mkdtemp(dir=SC); open(d + '/a.s', 'w', encoding='latin-1').write(q); must('as', d + '/a.s', '-o', d + '/a.o')
    A = {l.split()[2]: int(l.split()[0], 16) for l in must('nm', d + '/a.o').splitlines() if len(l.split()) == 3}; b = A[w.p + '__search']; js = sorted(v for k, v in A.items() if k.startswith('JJ_')); out = {}
    for l in w.blocks: a = A['LL_' + l[2:]]; out[l] = (a - b, min(j for j in js if j >= a) - b)
    return out
def pair(a, b):
    """{block of walk a: block of walk b that is the same state}"""
    m = {a.first: b.first}; todo = [a.first]
    while todo:
        x = todo.pop()
        for u, v in zip(a.to[x], b.to[m[x]]):
            if u in a.to and v in b.to:
                if u not in m: m[u] = v; todo.append(u)
                else: assert m[u] == v, (u, m[u], v)
    return m
def rename(s, p, q): return re.sub(r'(?<![\w.])%s_' % p, q + '_', s)
def program(name, arms, lays=8, seed=1):
    """arms {two letters: (text, prefix in it)}; folder of lays programs"""
    d = tempfile.mkdtemp(prefix=name + '.', dir=SC); names = list(arms); R = random.Random('losscause %s %d' % (name, seed)); off = {a: sum((R.sample(PL.OFF, 4) for _ in range(lays // 4)), []) for a in names}
    for a, (s, p) in arms.items():
        s = rename(s, p, a); fs, _, _ = PL.functions(s, a)
        for k in PL.OFF: open('%s/%s.%d.s' % (d, a, k), 'w', encoding='latin-1').write(PL.pad(s, fs, k)); must('as', '%s/%s.%d.s' % (d, a, k), '-o', '%s/%s.%d.o' % (d, a, k))
    for j in range(lays):
        r = j % len(names); open(d + '/arms.h', 'w').write(''.join('X(%s)\n' % a for a in names[r:] + names[:r])); must('gcc', '-O2', '-w', '-I' + d, '-c', L_ + '/freshtext_evidence/fresh.c', '-o', d + '/drv.o'); o = names[:]; R.shuffle(o); fs = []
        for a in o: open('%s/p%s.s' % (d, a), 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (64 * R.randrange(256))); fs += ['%s/p%s.s' % (d, a), '%s/%s.%d.o' % (d, a, off[a][j])]
        must('gcc', d + '/drv.o', *fs, '-o', '%s/x%d' % (d, j), '-z', 'noexecstack')
    return d, off
def run(d, off, n, kinds, core, rounds=8, check=True, texts=None):
    """{(kind, arm): [(cycles, instructions, wrong, offset) a placement]}"""
    fn = lambda z: (texts or '%s/%d' % (P, n)) + '/' + z; lays = len(next(iter(off.values()))); D = collections.defaultdict(list)
    if check:
        for z in kinds: must(d + '/x0', 'check', fn(z), '1')
    for j in range(lays):
        for l in must('setarch', '-R', 'taskset', '-c', str(core), '%s/x%d' % (d, j), 'time', str(j), str(rounds), '8192', *[q for z in kinds for q in (z, fn(z))]).splitlines():
            z, a, *v = l.split('\t'); D[z, a].append((float(v[0]), float(v[1]), float(v[2]), off[a][j]))
    return D
def show(D, kinds, what, out=sys.stdout):
    for z in kinds:
        print('%-4s %-34s %9s %15s %9s %9s %17s' % (z, 'arm', 'cycles', 'lowest-highest', 'instr', 'wrong', 'lowest-highest'), file=out)
        for a, t in what.items():
            v = D[z, a]; c, i, w = ([q[k] for q in v] for k in range(3)); print('     %-34s %9.1f %7.0f-%-7.0f %9.1f %9.2f %8.2f-%-8.2f' % (t, st.median(c), min(c), max(c), st.median(i), st.median(w), min(w), max(w)), file=out)
