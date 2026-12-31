"""covchoice facts: python3 -I facts.py TREE OUT -> OUT/facts.tsv    the rule's candidate facts per timed row, from the pattern's window sets, the
kit's default byte frequencies (--list-analysis default) and the emitted search text.  No clock.
k; stop = the set the search looks for (walk: the set at the walk's offset; hop: the last position's; memchr: the named bytes); m_stop its share;
rest = the chance the rest of the window (other positions, and the byte beside it, probed on the program) passes; fail = m_stop * (1 - rest)."""
import csv, ctypes, os, re, subprocess, sys
TREE, D = sys.argv[1:3]; r_ = [0] * 256
for l in subprocess.run([TREE + '/build/pcrec', '--list-analysis', 'default', '--view=decoded'], capture_output=True, text=True, check=True).stdout.splitlines():
    f = l.split('\t')
    if len(f) >= 3 and f[:2] == ['freq', 'row']: b, n = f[2].split(); r_[int(b, 16)] = int(n)
Z = sum(r_); m = lambda s: sum(r_[b] for b in s) / Z; o = []
for r in csv.DictReader(open(D + '/rows.tsv', encoding='latin-1'), delimiter='\t', quoting=3):
    if r['sets'] == '-': o.append([r['id'], r['form']] + ['-'] * 9); continue
    S = [{b for b in range(256) if int(x, 16) >> b & 1} for x in r['sets'].split(';')]; k = len(S); t = open(f"{D}/s/{r['id']}.COV.c", encoding='latin-1').read(); x = ' '.join(l for l in t.split('\n') if 'scan_position = ({' in l)
    if r['form'] == '-': r['form'] = 'hop' if re.search(r'mf\d+_sh\[', x) else 'walk' if '_WV(' in x else 'memchr'
    d = 0; mm = [int(b) for b in re.findall(r'memchr\([^,]*, (\d+),', x if '_ofsskip(' not in x else t)]
    if '_WV(' in x: q = re.search(r'#define \w+_WV\(.*?\) .*?\[\w+_[ck](?: \+ (\d+))?\]', t); d = int(q[1] or 0); stop = S[d]
    elif r['form'] == 'hop': d = k - 1; stop = S[d]
    else: stop = set(mm); d = next((i for i in range(k) if S[i] <= stop), 0)
    g = ctypes.CDLL(f"{D}/so.gcc/{r['id']}.COV.0.so").rx_search; g.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_void_p]; c = (ctypes.c_ssize_t * 128)()
    good = lambda a, z: any(g(a + w + z, len(a + w + z), len(a), c) == 1 and c[0] == len(a) for w in W)
    pick = lambda s: sorted(s & set(range(32, 127)) or s, key=lambda b: -r_[b])[:3]; W = [bytes(pick(s)[min(j, len(pick(s)) - 1)] for s in S) for j in range(3)]
    P = [(a, z) for a in (b' ', b'-', b'a', b'\n', b'1', b'', b'x') for z in (b' ', b'-', b'a', b'\n', b'1', b'', b'x') if good(a, z)]
    if P:
        a, z = P[0]; pre = {b for b in range(256) if good(bytes([b]), z)}; post = {b for b in range(256) if good(a, bytes([b]))}; ctx = m(pre) * m(post)
    else: ctx = 1.0; pre = post = set(range(256))
    rest = ctx
    for i, s in enumerate(S):
        if i != d: rest *= m(s)
    o.append([r['id'], r['form'], k, d, len(stop), '%.4f' % m(stop), '%.4f' % m(S[0]), '%.4f' % rest, '%.4f' % (m(stop) * (1 - rest)), int(len(pre) < 250 or len(post) < 250) if P else '?', int(all(s == S[0] for s in S))])
open(D + '/facts.tsv', 'w').write('id\tform\tk\td\tstop_n\tm_stop\tm_first\trest\tfail\tctx\tsame\n' + ''.join('\t'.join(map(str, x)) + '\n' for x in o)); print('facts', len(o), 'no sets', sum(x[2] == '-' for x in o), 'context unknown', sum(x[-2] == '?' for x in o))
