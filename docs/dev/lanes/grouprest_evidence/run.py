"""grouprest: builds, times and reads the lane's two parts with the night's own program (capnight_evidence/night.py, drv.c; not changed).
  python3 -B run.py build TREE OUT gcc|clang [J]      -> OUT/<cc>/p1/<id>, OUT/<cc>/p2/<id>.{grp,free}; every answer checked against libpcre2
  python3 -B run.py buildx TREE OUT gcc|clang [J]     -> OUT/<cc>/px/<id>.{grp,free}: the cells way (d) loses, one change each
  python3 -B run.py time OUT gcc|clang p1|p2 [LAYOUTS] (or px) -> OUT/<part>.<cc>.tsv   core 6, one process at a time; thread 14 watched, a busy layout run again
  python3 -B run.py read OUT gcc|clang p1|p2           -> the tables (grouprest_rule.md for p1)
Part 1 arms: ta OFF, tb OFF2, sc SCAN (way d), wi WINDOW. Part 2, grp: ta OFF, tb OFF2, sp today's DFA form, ca.. = sp with one change; free: the
pattern without its group, ta/tb its default, sp the old scan by a deny flag, ca.. = ta with the same change.
The one difference from the night's drv.c is part 1's subject buffer (512 KB for 128 KB: the natural texts are 256 KB)."""
import collections, csv, json, os, re, statistics as st, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../capnight_evidence'); import night
NT = '/var/tmp/pcrec-pcrec/scratch/r68a/run-x86-gcc-O2-86e0f37e2/bundle/t/'; NAT = ('prose', 'log', 'source', 'records'); CC, DRV = 'gcc', None; real = night.tool
def tool(*a, **k):
    a = [DRV if DRV and x == night.H + '/drv.c' else x for x in a]
    if a[0] == 'gcc' and '-c' in a and any(re.search(r'/(ta|tb|sc|wi|sp|c[a-c])\.c$', x) for x in a): a[0] = CC      # the matchers only; the caller is gcc's in both
    return real(*a, **k)
night.tool = tool
LOOP = lambda a, v, t, x: '{ static const unsigned char tt[256] = { %s }; size_t c = scan_position; for (;;) { while (c < subject_length && !tt[subject[c]]) c++; if (c%s >= subject_length) { c = subject_length; break; } if (%s) break; c++; } scan_position = c; }' % (v, x, t)
def one_loop(t, x, bs):
    def f(s, a): return sub(r'    scan_position = \(\{ .*?\}\);\n', '    ' + LOOP(a, ', '.join('[%d] = 1' % b for b in bs), t, x) + '\n', s)
    return f
def sub(p, r, s):
    s, n = re.subn(p, lambda m: r, s, flags=re.S); assert n == 1, 'the change found %d sites: %s' % (n, p); return s
def apart(s, a):
    m = re.search(r'while \(landmark_position < subject_length && !\w+\[subject\[landmark_position\]\]\) landmark_position\+\+;', s); return s[:m.end()] + ' __asm__("" : "+r"(landmark_position));' + s[m.end():]
floor = lambda s, a: sub(r'            if \(subject_length - scan_position < 2ULL\) return 0;\n', '', s)
head = lambda s, a: sub(r'    size_t handoff_position = \(\{.*?handoff_position = search_from;\n', '    size_t handoff_position = search_from; size_t landmark_position = search_from;\n', s)
P2 = {'w92': ('SN', r'\p{Lowercase}+\p{Uppercase}', ['-fno-landmark-walk'], {'ca': apart}),
      'g66': ('F', 'b|c', ['--memfn=no-window-search'], {'ca': one_loop('1', '', b'bc')}),
      'w80': ('F', r'[+-]\d', ['--memfn=no-window-search'], {'ca': one_loop('(unsigned)(subject[c + 1] - 48) <= 9u', ' + 1', b'+-')}),
      'g69': ('S', '(?:a(?!b)|ab)(?:cd){0,3}b', None, {'ca': floor, 'cb': head, 'cc': lambda s, a: floor(head(s, a), a)})}
anyfloor = lambda s, a: sub(r'            if \(subject_length - scan_position < \d+ULL\) return 0;\n', '', s)      # the test in the scan's start-state block
nofloor = lambda s, a: sub(r'    if \(subject_length - search_from < \d+ULL\) return 0;\n', '', anyfloor(s, a))   # and the one at the search's head
# part x, after part 1's reading: the cells way (d) loses, one change each. ca: the change on SCAN; cb: a second one
X = {'p09': ([], apart, ['-fno-landmark-walk'], None), 'p10': ([], apart, ['-fno-landmark-walk'], None), 'p16': ([], anyfloor, [], nofloor), 'p15': ([], anyfloor, [], nofloor), 'p03': ([], anyfloor, [], nofloor)}
def px(tree, out, i, free):
    a = json.load(open(f'{out}/p1/{i}/args.json')); x = a['args']; T = {x[k]: open(x[k + 2], 'rb').read() for k in range(0, len(x), 3)}; K = {x[k]: x[k + 1] for k in range(0, len(x), 3)}
    e1, ca, e2, cb = X[i]; w = ['--memfn=no-window-search']; pat = bytes.fromhex(a['pat'])
    if free: pat = re.sub(rb'\(([^()]*)\)', rb'\1', pat); assert b'(' not in pat
    old = [] if free else ['-fno-vm-free-search']; arms = {'ta': old, 'tb': old, 'sc': w, 'ca': w + e1, 'cb': w + e2}; ch = {'ca': ca, **({'cb': cb} if cb else {})}
    s, m = night.program(f"{out}/px/{i}.{('grp', 'free')[free]}", tree, pat, '-', arms, T, K, False, ch); return ' '.join('%s:%s' % (k, s[k]['DFA_SCAN']) for k in arms) + ' ' + ' '.join('%s:%s' % x for x in m.items())
def p1(tree, d, r):
    import ctypes; pat = night.dec(r['pattern_esc']); fill = bytes.fromhex(r['fill']); ws = [bytes.fromhex(x) for x in r['words'].split(',')]
    T = {n: open(NT + n, 'rb').read() for n in NAT}; T['dense'] = (b''.join(w + fill for w in ws) * 4096)[:4096]; K = dict.fromkeys(NAT, 'e'); K['dense'] = 'n'
    for n, t in (('fill', fill * 4096), ('fox', night.FOX)): T[n] = t; K[n] = 's'
    arms = {'ta': ['-fno-vm-free-search'], 'tb': ['-fno-vm-free-search'], 'sc': ['--memfn=no-window-search'], 'wi': []}
    for go in (0, 1):
        s, m = night.program(d, tree, pat, '-', arms, T, K, False)
        gone = [n for n in ('fill', 'fox') if n in m and int(m[n])]
        if not gone: break
        for n in gone: del T[n], K[n]
    a = json.load(open(d + '/args.json'))['args']; made = [y for k in range(0, len(a), 3) if a[k] not in NAT for y in a[k:k + 3]]; assert int(m['dense']) > 0
    night.must(real(d + '/x0', 'check', '-', pat.hex(), '1', *made), 'check from every start')
    f = {k: (s[k]['VM_SEARCH'], s[k]['DFA_SCAN']) for k in arms}; assert f['ta'][0] == f['tb'][0] == 'vm' and f['sc'][0] == f['wi'][0] == 'dfa' and f['sc'][1] != 'cover' and f['wi'][1] == 'cover', f
    return f['sc'][1] + ' ' + ' '.join('%s:%s' % x for x in m.items())
def p2(tree, d, i, free):
    r = {x['id']: x for x in night.the_set()}[i]; reg, bare, old, ch = P2[i]; T = {k: t for k, t in night.texts(r).items() if k in reg}; K = {k: night.MATCH[k] for k in T}
    if free: arms = {'ta': [], 'tb': [], **({'sp': old} if old else {}), **dict.fromkeys(ch, [])}
    else: arms = {'ta': ['-fno-vm-free-search'], 'tb': ['-fno-vm-free-search'], 'sp': [], **dict.fromkeys(ch, [])}
    s, m = night.program(d, tree, bare.encode() if free else night.dec(r['pattern_esc']), '-', arms, T, K, True, ch)
    return ' '.join('%s:%s' % (k, s[k]['DFA_SCAN']) for k in arms) + ' ' + ' '.join('%s:%s' % x for x in m.items())
def buildx(tree, out, cc, J=8):
    global CC, DRV; CC = cc; DRV = f'{out}/{cc}/drv.c'; L = [(i, f) for i in X for f in (0, 1)]
    with ThreadPoolExecutor(int(J)) as ex:
        for q, x in zip(L, ex.map(lambda q: px(tree, f'{out}/{cc}', *q), L)): print(cc, *q, x, flush=True)
    print('buildx', cc, 'COMPLETE programs', len(L)); return 0
def build(tree, out, cc, J=8):
    global CC, DRV; CC = cc; o = f'{out}/{cc}'; os.makedirs(o); s = open(night.H + '/drv.c').read(); assert s.count('buf[1 << 17]') == 1
    open(o + '/drv.c', 'w').write(s.replace('buf[1 << 17]', 'buf[1 << 19]')); red = 0
    def go(f, *a):
        try: return f(tree, *a)
        except Exception as e: return 'RED %r' % (str(e)[:400] or e)
    with ThreadPoolExecutor(int(J)) as ex:
        R = list(csv.DictReader(open(H + '/set17.tsv', encoding='latin-1'), delimiter='\t', quoting=3)); DRV = o + '/drv.c'
        for r, x in zip(R, ex.map(lambda r: go(p1, f"{o}/p1/{r['id']}", r), R)): print(cc, r['id'], r['pattern_esc'][:30], x, flush=True); red += x.startswith('RED')
        DRV = None; L = [(i, f) for i in P2 for f in (0, 1)]
        for (i, f), x in zip(L, ex.map(lambda q: go(p2, f"{o}/p2/{q[0]}.{('grp', 'free')[q[1]]}", *q), L)): print(cc, i, ('grp', 'free')[f], x, flush=True); red += x.startswith('RED')
    print('build', cc, 'COMPLETE programs', len(R) + len(L), 'red', red); return red
def busy(): v = [int(x) for l in open('/proc/stat') if l.startswith('cpu14 ') for x in l.split()[1:9]]; return sum(v) - v[3] - v[4], sum(v)
def timeit(out, cc, part, n=16):
    d = f'{out}/{cc}/{part}'; ids = sorted(os.listdir(d)); bad = void = 0; t0 = time.time(); R, NS = (7, 1e6) if part == 'p2' else (5, 1e6)
    with open(f'{out}/{part}.{cc}.tsv', 'w') as f:
        for j in range(int(n)):
            for go in range(3):
                b0 = busy(); T = ''
                for i in ids if j % 2 else ids[::-1]:
                    a = json.load(open(f'{d}/{i}/args.json')); q = subprocess.run(['timeout', '300', 'setarch', '-R', 'taskset', '-c', '6', f'{d}/{i}/x{j}', 'time', a['flags'], a['pat'], str(j), str(R), str(NS), *a['args']], capture_output=True, text=True)
                    bad += q.returncode != 0; T += ''.join(f'{i}\t{j}\t{l}\n' for l in q.stdout.splitlines())
                b1 = busy(); w = (b1[0] - b0[0]) / max(1, b1[1] - b0[1]); print(part, cc, 'layout', j, 'thread 14 busy %.3f' % w, '%.0f s' % (time.time() - t0), flush=True)
                if w <= .10: f.write(T); break
            else: void += 1; print('VOID layout', j)
    print('time', part, cc, 'COMPLETE programs', len(ids) * int(n), 'bad', bad, 'void', void); return bad + void
med = st.median
def cells(out, cc, part):
    D = collections.defaultdict(lambda: collections.defaultdict(dict)); M = {}
    for l in open(f'{out}/{part}.{cc}.tsv'): i, j, g, m, a, ns, cy = l.rstrip('\n').split('\t'); D[i, g][a][int(j)] = float(cy); M[i, g] = int(m)
    return D, M
def noise(D, u):
    g = [[D['tb'][j] / u for j in D['tb'] if j // 4 == k] for k in range(4)], [[D['ta'][j] / u for j in D['ta'] if j // 4 == k] for k in range(4)]; return max(abs(med(x) - med(y)) for x, y in zip(*g) if x and y)
def hold(D, a, b, u): return sum(med([D[a][j] for j in D[a] if j // 4 == k]) > med([D[b][j] for j in D[b] if j // 4 == k]) for k in range(4))
def verdict(new, old, z):
    d = new - old
    if abs(d) <= .10 or abs(d) <= .05 * old: return 'even'
    return 'UNDECIDED' if abs(d) <= z else 'LOSS' if d > 0 else 'gain'
def read(out, cc, part):
    D, M = cells(out, cc, part)
    if part == 'px':
        for (i, g), d in sorted(D.items()):
            u = os.path.getsize(f'{out}/{cc}/px/{i}/{g}.txt'); b = med(d['ta'].values()) / u; print('%-9s %-8s cycles a byte  ta %.3f  ' % (i, g, b), '  '.join('%s %.3f (%+.3f)' % (a, med(v.values()) / u, med(v.values()) / u - b) for a, v in d.items() if a[0] != 't'), ' noise %.3f' % noise(d, u))
        return 0
    if part == 'p2':
        for (i, g), d in sorted(D.items()):
            u = M[i, g] if g == 'F' else 1; print('%-9s %s matches %5d cycles %s:' % (i, g, M[i, g], 'a match' if g == 'F' else 'a call '), '  '.join('%s %.1f [%.1f..%.1f]' % (a, med(v.values()) / u, min(v.values()) / u, max(v.values()) / u) for a, v in d.items()), ' noise %.1f' % noise(d, u))
        return 0
    R = {r['id']: r for r in csv.DictReader(open(H + '/set17.tsv', encoding='latin-1'), delimiter='\t', quoting=3)}; L = []; C = collections.Counter(); G = NAT + ('fill', 'fox', 'dense')
    print('cycles a byte: OFF, SCAN - OFF, WINDOW - OFF, noise; a match in brackets for dense')
    for i in sorted(R):
        print(i, R[i]['pattern_esc'][:60])
        for g in G:
            if (i, g) not in D: continue
            d = D[i, g]; u = os.path.getsize(f'{out}/{cc}/p1/{i}/{g}.txt'); o, s, w = (med(d[a].values()) / u for a in ('ta', 'sc', 'wi')); z = noise(d, u); vs, vw = verdict(s, o, z), verdict(w, o, z); C['SCAN', g, vs] += 1; C['WINDOW', g, vw] += 1
            print('   %-8s matches %6d  OFF %7.3f  SCAN %7.3f (%+.3f %-9s)  WINDOW %7.3f (%+.3f %-9s)  noise %.3f' % (g, 0 if g[0] == 'f' else M[i, g], o, s, s - o, vs, w, w - o, vw, z), '[%.1f %.1f %.1f]' % tuple(x * u / M[i, g] for x in (o, s, w)) if g == 'dense' else '')
            for n, a, x, v in (('SCAN', 'sc', s, vs), ('WINDOW', 'wi', w, vw)):
                if v in ('LOSS', 'UNDECIDED'): L.append((n, v, i, R[i]['pattern_esc'][:28], g, '%.3f -> %.3f, %+.3f a byte, %.2f times, noise %.3f, slower in %d of 4 groups' % (o, x, x - o, x / o, z, hold(d, a, 'ta', u))))
    print('\nCOUNTS', *('%s %s %s' % (n, g, dict((v, C[n, g, v]) for v in ('LOSS', 'UNDECIDED', 'even', 'gain') if C[n, g, v])) for n in ('SCAN', 'WINDOW') for g in G), sep='\n  '); print('\nEVERY LOSS AND UNDECIDED CELL', *(' '.join(x) for x in sorted(L)), sep='\n  ')
if __name__ == '__main__': a = sys.argv; sys.exit(bool({'build': build, 'buildx': buildx, 'time': timeit, 'read': read}[a[1]](*a[2:])))
