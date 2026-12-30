"""capnight: builds, checks, times and reads the captures timing night.   python3 -B night.py COMMAND ..   (commands: see main below)
  build TREE OUT [-j N] [--only id,..]   three arms a pattern from TREE's compiler, 48 code layouts, every answer checked against libpcre2
  run OUT PASS [ROUNDS NS]               PASS 0, 1, 2: layouts 0-15, 16-31, 32-47; 1 and 2 time only what the rule sends to a re-run; core 6
  judge OUT                              section 6's verdicts (rule.py), what is to run again, and the tables; again.json for the next pass
  movers OUT PASS / moversjudge OUT      part three: the default patterns captures repair 1 moved; moverule.py's reading
  stores OUT / storesjudge OUT           the [VM-CAP-STORES] part: timing, and vmrule.py's reading
ARMS, all from TREE/build/pcrec-harness at --features all, gcc -O2. Part 1: ta TWIN (the default), tb TWIN2 (the same again under
another name), sp SPLIT (--harness=vm-free-search). Part 2: ta, tb as above, nw = ta's own text with one change: in
_report_captures each end is stored through the unsigned type (caprepb's spelling), so that gcc writes two 8-byte stores.
Part 3 (default patterns, no lever): nw = today's text, ta and tb = the same with caprepb's spelling undone, so the joined stores are back.
A LAYOUT links the SAME objects with a pad of nops before each arm and in a drawn order (capwhy_evidence/lay.py's method). One
layout is one trial. The programs hold nothing of the tree but its artifacts; OUT is a fresh directory a tree."""
import collections, hashlib, json, os, random, re, statistics as st, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import moverule, rule, vmrule
L, CORE, MATCH = 16, '6', {'S': 's', 'N': 's', 'F': 'n', 'M': 'm'}
FOX = (b'the quick brown fox jumps over lazy dogs and then it was gone into the wild ' * 60)[:4000]   # capdesign5_evidence/cost.py's prose
U = 'unsigned __PTRDIFF_TYPE__'
hexs = lambda s: [] if s == '-' else [bytes.fromhex(x) for x in s.split(',')]
dec = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1')
def table(name):
    l = [x for x in open(H + '/' + name).read().split('\n') if x and x[0] != '#']; k = l[0].split('\t'); return [dict(zip(k, x.split('\t'))) for x in l[1:]]
def the_set():
    assert open(H + '/set.tsv').readline().split()[3].rstrip(',') == hashlib.sha256(open(H + '/manifest.tsv', 'rb').read()).hexdigest(), 'manifest.tsv is not the one set.tsv names'
    R = table('set.tsv')
    for r in R: r['accepted'] = '' if r['accepted'] == '-' or r['accepted'].endswith('?') else r['accepted']
    return R
def texts(r):
    """The regimes' texts, as split3.py's cells sparse4096, one, none4096, dense4096, herelong; the guards' as section 6 says."""
    fill, w, ws, T = (hexs(r['fill']) or [None])[0], (hexs(r['w']) or [None])[0], hexs(r['words']), {}
    dense = (b''.join(x + fill for x in ws) * 4096)[:4096] if fill and w else None
    if r['role'] == 'guard':
        g, t = r['regimes'], r['text']
        T[g] = {'fill': lambda: fill * 4096, 'fox': lambda: FOX, 'late:fox': lambda: FOX + b' ' + w + b' ', 'late:dash': lambda: b'-' * 4000 + w, 'long': lambda: w, '-': lambda: dense}[t]()
    else:
        T['S'] = fill * (4096 - len(w) - 8) + w + fill * 8 if w else ws[0]
        if fill: T['N'] = fill * 4096
        T['F'] = dense or ws[0]
    return T
def tool(*a, **k): return subprocess.run(a, capture_output=True, timeout=600, **k)
def must(q, what):
    if q.returncode: raise RuntimeError('%s: %s' % (what, (q.stdout + q.stderr).decode('latin-1')[-300:]))
    return q.stdout
def joins(d, a):   # 16-byte values put together from two registers in one arm's assembly
    return len(re.findall(r'\b(?:v?punpcklqdq|v?movhps|v?pinsrq)\b', must(tool('gcc', '-O2', '-w', '-S', f'{d}/{a}.c', '-o', '-'), 'gcc -S').decode()))
def program(d, tree, pat, flags, arms, T, kinds, every, alter=None):
    """One pattern: its arms, its layouts, its check. arms: name -> compiler options. T: name -> text; kinds: name -> the caller."""
    os.makedirs(d, exist_ok=True); st_ = {}
    for a, o in arms.items():
        must(tool(tree + '/build/pcrec-harness', *o, '-p', a, '--features', 'all', *(['-i'] if 'i' in flags else []), *(['-e', 'utf8'] if '8' in flags else []), '-o', f'{d}/{a}.c', '--pattern', pat), 'pcrec ' + a)
        if alter and a in alter: s = alter[a](open(f'{d}/{a}.c').read(), a); open(f'{d}/{a}.c', 'w').write(s)
        st_[a] = dict(re.findall(r'^#define %s_(\w+) "?(.*?)"?\s*$' % a.upper(), open(f'{d}/{a}.c').read() + open(f'{d}/{a}.h').read(), re.M))
        must(tool('gcc', '-O2', '-w', '-c', f'{d}/{a}.c', '-o', f'{d}/{a}.o'), 'gcc ' + a)
    open(d + '/arms.h', 'w').write(''.join('X(%s)\n' % a for a in arms)); must(tool('gcc', '-O2', '-w', *(['-DUTF8'] if '8' in flags else []), '-I', d, '-c', H + '/drv.c', '-o', d + '/drv.o'), 'gcc drv.c')
    args = []
    for n, t in T.items(): open(f'{d}/{n}.txt', 'wb').write(t); args += [n, kinds[n], f'{d}/{n}.txt']
    ks = list(arms)
    for j in range(3 * L):
        R = random.Random('%s %d' % (os.path.basename(d), j)); o = ks[:]; R.shuffle(o); fs = []
        for n, a in enumerate(ks): open(f'{d}/pad_{a}.s', 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (16 * ((j + n * (j // 4)) % 4) + 64 * R.randrange(256)))
        for a in o: fs += [f'{d}/pad_{a}.s', f'{d}/{a}.o']
        must(tool('gcc', d + '/drv.o', *fs, '-o', f'{d}/x{j}', '-lpcre2-8', '-z', 'noexecstack'), 'link')
    fl, out = flags.replace('-', '') or '-', ''
    for j in range(3 * L if every else 1):   # the first layout from every start; the others once each, the timed calls only
        q = tool(f'{d}/x{j}', 'check', fl, pat.hex(), '1' if every and not j else '0', *args)
        if q.returncode: raise RuntimeError('CHECK x%d rc %d %s' % (j, q.returncode, q.stdout.decode('latin-1')[-300:]))
        out = out or q.stdout.decode()
    json.dump(dict(flags=fl, pat=pat.hex(), args=args), open(d + '/args.json', 'w'))
    return st_, dict(re.findall(r'(\w+) (\d+);', out))
def two_stores(s, a):
    m = re.search(r'^static [^\n;]*\b%s_report_captures\(.*?^\}' % a, s, re.S | re.M)
    b, k = re.subn(r'(\bcapture_spans\[[^\]]+\]\[1\]) = ([^;]*);', lambda q: '*(%s *)&%s = (%s)(%s);' % (U, q[1], U, q[2]), m[0]); assert k >= 1, 'no store of an end found'
    return s[:m.start()] + b + s[m.end():]
def one_set(tree, out, r):
    pat = dec(r['pattern_esc']); T = texts(r); kinds = {k: MATCH[k] for k in T}
    if 'F' in T and r['role'] != 'guard': T['Fcopy'] = T['F']; kinds['Fcopy'] = 'c'   # reported only: the copying loop (D245)
    s, m = program(f"{out}/set/{r['id']}", tree, pat, r['flags'], {'ta': [], 'tb': [], 'sp': ['--harness=vm-free-search']}, T, kinds, True)
    assert s['ta']['VM_SEARCH'] == 'vm' and s['sp']['VM_SEARCH'] == 'dfa', 'the arms are not TWIN and SPLIT: %s %s' % (s['ta']['VM_SEARCH'], s['sp']['VM_SEARCH'])
    assert all((int(m[k]) > 0) == (k != 'N') for k in T), 'a text does not do what its regime says: %s' % m
    c = s['sp']['DFA_SCAN']; note = '' if r['class'] in (c, 'bench') else 'CLASS MOVED %s -> %s' % (r['class'], c)
    return m, note
def store_rows():
    sys.path.insert(0, H + '/../../../../tests/captures'); import finish_big
    R = [(r['id'], dec(r['pattern_esc']), None, r) for r in table('stores.tsv')]
    return R + [('b%02d' % i, (b'(?m)' if 'm' in f else b'') + p, t, dict(name=n)) for i, (n, f, p, _, t) in enumerate(finish_big.rows())]
def one_store(tree, out, q):
    i, pat, t, r = q
    if t is None:
        R = random.Random('stores ' + i); w, f, t = hexs(r['words']), hexs(r['fill'])[0], b''
        while len(t) < 1 << 16: t += R.choice(w) + f * R.randint(1, 24)   # a word, a gap
        if i == 'h00': t = open(tree + '/docs/spec/tuning.md', 'rb').read()[:1 << 16]   # the control, on the text r66why saw its gain on
    t = t[:120000]; T = {k: t for k in ('end', 'read', 'copy', 'late', 'next')}
    s, m = program(f'{out}/stores/{i}', tree, pat, '-', {'ta': [], 'tb': [], 'nw': []}, T, dict(end='e', read='r', copy='c', late='l', next='n'), False, {'nw': two_stores})
    assert s['ta']['ENGINE'] == 'vm' and s['ta']['VM_SEARCH'] == 'vm', 'not a VM artifact'; assert int(m['end']) > 1
    d = f'{out}/stores/{i}'; return m, 'joined stores %d -> %d' % (joins(d, 'ta'), joins(d, 'nw'))
def joined_back(s, a):
    sys.path.insert(0, H + '/../caprepb_evidence'); import sweep
    b = sweep.undo(s); assert b != s and not re.search(r'\*\(unsigned __PTRDIFF_TYPE__ \*\)&', b), 'the spelling is not undone'
    return b
def one_mover(tree, out, r):
    R = random.Random('movers ' + r['id']); w, t, u = hexs(r['tokens']), b'', '8' in r['flags']
    while len(t) < 120000: t += R.choice(w)
    K = dict(end='e', next='n', nextn='b', copy='c'); T = {k: t for k in K}
    s, m = program(f"{out}/movers/{r['id']}", tree, dec(r['pattern_esc']), r['flags'], {'ta': [], 'tb': [], 'nw': []}, T, K, False, {'ta': joined_back, 'tb': joined_back})
    assert s['nw']['ENGINE'] == 'dfa', 'not a DFA artifact'; assert int(m['end']) >= 100, 'few matches: %s' % m
    d = f"{out}/movers/{r['id']}"; return m, 'joined stores %d -> %d' % (joins(d, 'ta'), joins(d, 'nw'))
def build(tree, out, jobs, only):
    tree = os.path.abspath(tree); os.makedirs(out); t0 = time.time(); red = moved = 0; rows = [(one_set, r['id'], r) for r in the_set()] + [(one_store, q[0], q) for q in store_rows()] + [(one_mover, r['id'], r) for r in table('movers.tsv')]
    rows = [x for x in rows if not only or x[1] in only]
    def go(x):
        try: return x[0](tree, out, x[2]), ''
        except Exception as e: return ({}, ''), 'RED ' + (repr(e) if not str(e) else str(e)).replace('\n', ' ')[:400]
    with ThreadPoolExecutor(jobs) as ex:
        for (_, i, _), ((m, note), bad) in zip(rows, ex.map(go, rows)): red += bool(bad); moved += 'MOVED' in note; print(i, ' '.join('%s:%s' % x for x in m.items()), note, bad, flush=True)
    sha = tool('git', '-C', tree, 'rev-parse', 'HEAD').stdout.decode().strip(); json.dump(dict(tree=tree, sha=sha, n=len(rows), red=red), open(out + '/built.json', 'w'))
    print('night.py build COMPLETE programs %d red %d moved %d, tree %s, %.0f s' % (len(rows), red, moved, sha[:9], time.time() - t0)); return red
def launch(out, part, i, j, R, NS, want=None):
    d = f'{out}/{part}/{i}'; a = json.load(open(d + '/args.json')); x = a['args']; x = [y for k in range(0, len(x), 3) if not want or x[k] in want for y in x[k:k + 3]]
    q = subprocess.run(['timeout', '300', 'setarch', '-R', 'taskset', '-c', CORE, f'{d}/x{j}', 'time', a['flags'], a['pat'], str(j), str(R), str(NS), *x], capture_output=True, text=True)
    return q.returncode, ''.join(f'{i}\t{j}\t{l}\n' for l in q.stdout.splitlines())
def run(out, k, R=7, NS=1e6):
    want = None
    if k:
        want = collections.defaultdict(set); [want[i].add(g) for i, g in json.load(open(out + '/again.json'))]
    ids = [i for i in sorted(os.listdir(out + '/set')) if want is None or i in want]; bad = n = 0; t0 = time.time()
    with open(f'{out}/pass{k}.tsv', 'w') as f:
        for j in range(k * L, k * L + L):
            for i in (ids if j % 2 else ids[::-1]): c, t = launch(out, 'set', i, j, R, NS, want and want[i]); bad += c != 0; n += 1; f.write(t)
            print('layout %d done, load %.1f, %.0f s' % (j, os.getloadavg()[0], time.time() - t0), flush=True)
    print('night.py pass %d COMPLETE programs %d bad %d, %.0f s' % (k, n, bad, time.time() - t0)); return bad
def stores(out, R=9, NS=1e6):
    bad = n = 0; t0 = time.time()
    with open(out + '/stores.tsv', 'w') as f:
        for j in range(L):
            for i in sorted(os.listdir(out + '/stores')): c, t = launch(out, 'stores', i, j, R, NS); bad += c != 0; n += 1; f.write(t)
    print('night.py stores COMPLETE programs %d bad %d, %.0f s' % (n, bad, time.time() - t0)); return bad
def movers(out, k, R=9, NS=1e6):
    want = collections.defaultdict(set); [want[i].add(c) for i, c in (json.load(open(out + '/movers_again.json')) if k else [])]; bad = n = 0; t0 = time.time()
    with open(f'{out}/movers{k}.tsv', 'w') as f:
        for j in range(k * L, k * L + L):
            for i in (sorted(want) if k else sorted(os.listdir(out + '/movers'))): c, t = launch(out, 'movers', i, j, R, NS, want.get(i)); bad += c != 0; n += 1; f.write(t)
    print('night.py movers pass %d COMPLETE programs %d bad %d, %.0f s' % (k, n, bad, time.time() - t0)); return bad
def moversjudge(out):
    P = [load(f'{out}/movers{k}.tsv') for k in (0, 1) if os.path.exists(f'{out}/movers{k}.tsv')]; again = moverule.report(P, {r['id']: r['pattern_esc'].replace('\\\\', '\\') for r in table('movers.tsv')})
    json.dump(again, open(out + '/movers_again.json', 'w'))
def load(path):
    D, C, M = [collections.defaultdict(lambda: collections.defaultdict(list)) for _ in 'ab'] + [{}]
    for l in open(path): i, j, g, m, a, ns, cy = l.rstrip('\n').split('\t'); D[i, g][a].append(float(ns)); C[i, g][a].append(float(cy)); M[i, g] = int(m)
    return D, C, M
def judge(out):
    SET = the_set(); P = [load(f'{out}/pass{k}.tsv') for k in range(3) if os.path.exists(f'{out}/pass{k}.tsv')]; RUNS = [p[0] for p in P]; name = {r['id']: r for r in SET}
    judged = [r for r in SET if (r['id'], r['regimes'][0]) in RUNS[0]]; cells, guards, again = rule.judge(judged, RUNS); json.dump(again if len(P) < 3 else [], open(out + '/again.json', 'w'))
    esc = lambda i: name[i]['pattern_esc'].replace('\\\\', '\\')[:46]
    print('SECTION 6, after %d run(s). Tree %s. %d code layouts a run.\n' % (len(P), json.load(open(out + '/built.json'))['sha'][:9], L))
    for c in cells:
        a = c['runs'][-1]; print('%-10s %s  %2d patterns  mean %.3f  floor %.3f  TWIN2/TWIN %.3f  sees 1.08 %s 1.10 %s | row %d %s%s%s' % (c['cls'], c['regime'], a['n'], a['mean'], a['floor'], a['null'], *('yes' if v else 'NO' for v in a['seen'].values()), c['row'], c['verdict'], ' (%s)' % '; '.join(a['void']) if a['void'] else '', ' | row 3, TO THE OWNER: ' + ', '.join(esc(i) for i in c['owner']) if c['owner'] else ''))
    print()
    for g in guards: print(('watch' if g.get('watch') else 'guard') + ' %-46s %s  %s | row %d %s' % (esc(g['id']), g['regime'], ' then '.join('%.3f' % x['ratio'] for x in g['runs']), g['row'], g['verdict']))
    D, C, M = P[0]; med = st.median
    for g, what in (('S', 'one search, one match'), ('N', 'one search, no match'), ('F', 'find-all by _next, a match'), ('M', 'match-here on a long run'), ('Fcopy', 'find-all by the copying loop, a match (reported only)')):
        print('\n== %s: ns before -> after; noise = the larger of |TWIN2 - TWIN| and TWIN\'s quartile range; cycles before -> after' % what)
        for r in SET:
            k = (r['id'], g)
            if k in D:
                n = max(1, M[k]) if g[0] == 'F' else 1; d, c = D[k], C[k]; t, s = med(d['ta']) / n, med(d['sp']) / n; z = max(abs(med(d['tb']) / n - t), rule.iqr(d['ta']) / n)
                print('%-5s %-13s %-46s %5d  %10.1f -> %10.1f  noise %7.1f  %10.1f -> %10.1f  %s' % (r['role'], r['class'], esc(r['id']), M[k] if g != 'N' else 0, t, s, z, med(c['ta']) / n, med(c['sp']) / n, '' if abs(s - t) <= z else 'faster' if s < t else 'SLOWER'))
    todo = [c for c in cells if c['row'] in (0, 1) or c['owner']] + [g for g in guards if g['row'] in (2, 3)]
    print('\nnight.py judge COMPLETE again %d open %d' % (len(again), len(todo)))
def main(a):
    c = a[0] if a else ''
    if c == 'build': o = a[a.index('--only') + 1].split(',') if '--only' in a else None; return build(a[1], a[2], int(a[a.index('-j') + 1]) if '-j' in a else 4, o)
    if c == 'run': return run(a[1], int(a[2]), *map(int, a[3:5]))
    if c == 'judge': return judge(a[1])
    if c == 'movers': return movers(a[1], int(a[2]))
    if c == 'moversjudge': return moversjudge(a[1])
    if c == 'stores': return stores(a[1])
    if c == 'storesjudge': return vmrule.report(load(a[1] + '/stores.tsv'), {q[0]: q[1].decode('latin-1') for q in store_rows()})
    sys.exit(__doc__)
if __name__ == '__main__': sys.exit(bool(main(sys.argv[1:])))
