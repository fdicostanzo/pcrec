"""walkfix R-9 (f): the causes of what is left, each shown by changing one thing (D233).   Arms and programs by ../losscause_evidence/lab.py, texts and driver of job 120.
   why.py build OUT PCREC MAIN  one folder of programs a pattern; OUT fresh
   why.py count OUT CORE                 instructions and wrong guesses a call, no cycles (not a timing)
   why.py time OUT CORE                  cycles too: only in a queued job
Each question: main twice, today's text twice, and today's text with one thing changed. Every arm gives main's answer on every text from 0 and 1 (checked at build)."""
import sys, os, re, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/../losscause_evidence', H + '/../walkerc_evidence']; sys.dont_write_bytecode = True
import lab
from lab import *
import kinds as K
sys.path[:0] = [H, H + '/../wordcause_evidence']
P = lab.P = '/var/tmp/pcrec-pcrec/scratch/walkmend/job120b/prog'; X = {x['n']: x for x in json.load(open(P + '/pop.json')) if 'bad' not in x}
def sub(s, a, b, n=1): assert s.count(a) == n, (s.count(a), a); return s.replace(a, b)
def cc(c, a, tag): f = '%s/%s' % (lab.SC, tag); open(f + '.c', 'w', encoding='latin-1').write(c); must('gcc', '-O2', '-w', '-S', f + '.c', '-o', f + '.s'); return open(f + '.s', encoding='latin-1').read(), a
def walk(s, p):
    f = next(f for f in ('%s__search' % p, '%s__find' % p) if '\n%s:' % f in s); i = s.index('\n%s:' % f); return i, s.index('\t.size\t' + f, i)
def packed(s, p, label=r'\.L\d+:\n\tendbr64'): i, j = walk(s, p); return s[:i] + re.sub(r'(?:\t\.p2align [^\n]*\n)+(?=%s)' % label, '', s[i:j]) + s[j:]
def branch(s, p): i, j = walk(s, p); return s[:i] + sub(s[i:j], '\txorl\t%eax, %eax\n\tcmpq\t$-1, %rdx\n\tcmove\t%rax, %rdx\n', '\txorl\t%eax, %eax\n\tcmpq\t$-1, %rdx\n\tjne\t.LXX\n\tmovq\t%rax, %rdx\n.LXX:\n') + s[j:]
LOOP = re.compile(r'    while \(at < end && ([^;]*?)\) at\+\+;\n')
def hold(c): m = LOOP.findall(c); assert len(m) == 1, m; return LOOP.sub(lambda m: '    while (at + 1 < end && ((%s) || subject[at] == 10)) at++;\n' % m[1] + m[0], c)
def own(s, p):
    """`(?m)`: gcc enters the first state and comes back to it by one jump; here the state gets a copy of that code for itself"""
    i, j = walk(s, p); f = s[i:j]; l = re.search(r'\tendbr64\n(?:(?!\tendbr64)[^\n]*\n)*?\tjmp\t(\.L\d+)\n(?=[^\n]*\.LFE|\t\.cfi_endproc)', f)[1]; b = re.search(r'\n%s:\n((?:[^\n]*\n)*?\tjmp\t\*[^\n]*\n)' % re.escape(l), f)[1]
    k = f.rindex('\tjmp\t%s\n' % l); return s[:i] + f[:k] + b + f[k + len('\tjmp\t%s\n' % l):] + s[j:]
SWITCH = re.compile(r'    switch \((\w+\[subject\[at\+\+\]\])\) \{\n((?:    (?:case \d+: )+goto \w+;\n)+)    default: goto (\w+);\n    \}\n')
def table(c):
    """every `switch` of the walk as one jump through a table of addresses"""
    def one(m):
        to = {int(k): g for ks, g in re.findall(r'((?:case \d+: )+)goto (\w+);', m[2]) for k in re.findall(r'\d+', ks)}; classes = max(int(x) for x in re.search(r'\b%s\[256\] = \{([^}]*)\}' % m[1].split('[')[0], c)[1].replace('\n', ' ').split(',') if x.strip()) + 1
        return '    { static const void *const to[%d] = { %s }; goto *to[%s]; }\n' % (classes, ', '.join('&&' + to.get(k, m[3]) for k in range(classes)), m[1])
    assert len(SWITCH.findall(c)) == c.count('switch ('); return SWITCH.sub(one, c)
def noloop(c): assert LOOP.search(c); return LOOP.sub('', c)
LISTS = {191: 'M,PM', 945: 'M,PM', 943: 'M,PM,T', 8307: 'M,PM', 8306: 'M,PM'}; JUMPS = {7258: 'M,L', 203: 'L,PF,M', 8290: 'L,M', 8291: 'L,M', 8292: 'L,M'}; MOVE = {176: 'T'}
def question(n, new):
    k = (X[n]['k'][0], X[n]['k'][1].encode()); t = (rd(n, 'Zt'), 'Zt'); c = K.emit(new, k, 'Zm'); m = cc(c, 'Zm', '%d.now' % n); A = {'ta': t, 'tb': t, 'na': m, 'nb': m}; N = {'ta': 'main', 'tb': 'main, twin', 'na': 'today', 'nb': 'today, twin'}
    if n in LISTS: A['pa'] = (packed(*m), 'Zm'); N['pa'] = 'today, no alignment between states'; A['tp'] = (packed(*t), 'Zt'); N['tp'] = 'main, no alignment between states'
    if n == 943: o = (own(*m), 'Zm'); A['oa'] = o; N['oa'] = 'today, the first state its own jump'; A['op'] = (packed(*o), 'Zm'); N['op'] = 'today, both'
    if n in JUMPS: A['ja'] = cc(table(c), 'Zm', '%d.tab' % n); N['ja'] = 'today, each switch a table'
    if n in JUMPS and n != 203:
        A['la'] = cc(noloop(c), 'Zm', '%d.noloop' % n); N['la'] = 'today, no loop'; A['lj'] = cc(table(noloop(c)), 'Zm', '%d.both' % n); N['lj'] = 'today, no loop, each switch a table'
        A['ha'] = cc(hold(c), 'Zm', '%d.hold' % n); N['ha'] = 'today, the loop holds the newline'
    if n in MOVE: A['ba'] = (branch(*m), 'Zm'); N['ba'] = 'today, a branch for the conditional move'
    return A, N
LARGE = {'capitals': 200, 'digits': 400, 'a capital first': 300}     # lists whose `switch` form is over --max-emit-code-bytes: they ship as tables (row walker-tables)
def large(f, new, main):
    w = most.words(f)[:LARGE[f]]; p = ('^.*(?:%s)' % '|'.join(w)).encode(); R = random.Random(f); X[f] = {'k': ['', p.decode()]}
    def emit(exe, a, *o): r = subprocess.run([exe, '-p', a, '--features', 'all', *o, '-o', '-', '--pattern', p], capture_output=True, text=True); assert r.returncode == 0, r.stderr; return cc(r.stdout, a, '%s.%s' % (f.replace(' ', '_'), a))
    t, m, v, s = emit(main, 'Zt'), emit(new, 'Zm'), emit(new, 'Zv', '--engine=vm'), emit(new, 'Zs', '--max-emit-code-bytes=9000000', '--max-emit-bytes=9000000')
    assert 'goto *to[' in open('%s/%s.Zm.c' % (lab.SC, f.replace(' ', '_'))).read() and 'goto *to[' not in open('%s/%s.Zs.c' % (lab.SC, f.replace(' ', '_'))).read()
    d = '%s/texts.%s' % (lab.SC, f.replace(' ', '_')); os.makedirs(d); M = re.compile(p); T = {'PM': [], 'PF': []}
    for q in dict.fromkeys(x.encode() for x in wc.pieces(False, 65536, 31, 7)): T['PM' if M.match(q) else 'PF'].append(q)
    T['W'] = [(q[:-5] + R.choice(w)[:9]).encode() for q in wc.pieces(False, 128, 2600, 2)]; T['N'] = job122.own(w, 8192, 8, 60, R); T['X'] = job122.own(w, 128, 2600, 2600, R)
    T = {z: v[:8192] for z, v in T.items() if len(v) >= 64}
    for z, l in T.items(): open('%s/%s' % (d, z), 'wb').write(b''.join(len(q).to_bytes(4, 'little') + q for q in l))
    return {'ta': t, 'tb': t, 'na': m, 'nb': m, 'sa': s, 'va': v}, {'ta': 'main, tables', 'tb': 'main, twin', 'na': 'today, tables', 'nb': 'today, twin', 'sa': 'today, switches (limits raised)', 'va': 'today, the VM'}, d, ','.join(T)
if __name__ == '__main__':
    O = sys.argv[2]; Q = {**LISTS, **JUMPS, **MOVE}
    if sys.argv[1] == 'build':
        os.makedirs(O); lab.SC = O; J = {}
        for n in Q:
            A, N = question(n, sys.argv[3]); d, off = program('q%d' % n, A); J[n] = (d, off, N, None, Q[n])
            for z in Q[n].split(','): print(n, z, must(d + '/x0', 'check', '%s/%d/%s' % (P, n, z), '2').strip(), flush=True)
        import most, wc, job122
        for f in LARGE:
            A, N, x, z = large(f, *sys.argv[3:5]); d, off = program(f.replace(' ', '_'), A); J[f] = (d, off, N, x, z)
            for q in z.split(','): print(f, q, must(d + '/x0', 'check', '%s/%s' % (x, q), '2').strip(), flush=True)
        json.dump(J, open(O + '/q.json', 'w'))
    else:
        for n, (d, off, N, x, z) in json.load(open(O + '/q.json')).items():
            z = z.split(','); D = run(d, off, n, z, sys.argv[3], check=False, texts=x or '%s/%s' % (P, n)); print('PATTERN', n, 'a list of %d words, %s' % (LARGE[n], '^.*(..)') if x else X[int(n)]['k'], 'load', os.getloadavg()[0])
            if sys.argv[1] == 'time': show(D, z, N)
            else:
                for q in z: print('  %-3s' % q, '; '.join('%s %.0f instr, %.2f wrong (%.2f-%.2f)' % (t, st.median(v[1] for v in D[q, a]), st.median(v[2] for v in D[q, a]), min(v[2] for v in D[q, a]), max(v[2] for v in D[q, a])) for a, t in N.items()))
            sys.stdout.flush()
        print('CAUSES COMPLETE')
