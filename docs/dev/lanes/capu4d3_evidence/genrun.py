#!/usr/bin/env python3
"""lane capu4d3: gen.py's patterns with the split on. Each is compiled plain (default) and with the lever; a pattern that is not
split must be the default artifact; a split one goes through split_check.check_split and, 40 to a binary, through genans.c against
libpcre2: the walks through it (alone, doubled, after and before each character), every text up to 3 of its characters and 60 random ones, every start, every group; search, search_in with 1-entry
buffers, match-here, find-all.   python3 -I genrun.py PCREC HARNESS gen.tsv WORKDIR [-j N]"""
import collections, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../../../tests/captures')
import split_check as C
pcrec, harness, tsv, work = sys.argv[1:5]; J = int(sys.argv[6]) if len(sys.argv) > 6 else 4
class Q(C.T):
    def __init__(self): self.t_cc = 60
t = Q()
def q(s): return '"' + ''.join('\\%03o' % c for c in s) + '"'
def alpha(p, u):
    s = re.sub(r'\\[A-Za-z]|\(\?<n\d+>|\{[\d,]*\}|\(\?[a-z]*[:)]', '', p.decode('utf8'))
    a = [c for c in dict.fromkeys(s) if c.isalnum() or ord(c) > 127 or c == ' '][:5]
    if re.search(r'\\n|\$|\\Z|\\s|\\W|\.', p.decode('utf8')): a.append('\n')
    if '\\d' in p.decode('utf8') and '7' not in a: a.append('7')
    a += [c for c in ('p', 'q') if c not in a]
    return [x.encode('utf8') for x in a[:7]]
def text(j):
    i, (o, p) = j
    try:
        d, b = t.art(pcrec, o, p), t.art(harness, o, p, [C.LEVER])
        x, y = (r.text if isinstance(r, C.Art) else r for r in (d, b))
        if not isinstance(b, C.Art) or not isinstance(d, C.Art): return ('refused', None) if x == y else ('WRONG refusals differ', x[:90] + ' / ' + y[:90])
        if not b.split:
            if x == y: return ('not split' if 'VM_SEARCH' in b.st else 'dfa'), None
            if 'VM_SEARCH' in d.st and b.st.get('DFA_SCAN') == '"empty"': return 'empty', None
            return 'WRONG not the default artifact', None
        w = C.check_split(d, b, None)
        return ('WRONG ' + w[0], None) if w else ('split', None)
    except subprocess.TimeoutExpired: return 'SLOW', None
def batch(k):
    n0, ids = k; d = '%s/b%d' % (work, n0); os.makedirs(d, exist_ok=True); inc, tab = '', []
    for i in ids:
        o, p = P[i]; u = 'u' in o
        e = [harness, C.LEVER, '-p', 'p%d' % i, '--features', 'all', '-o', '%s/p%d.c' % (d, i)] + (['-e', 'utf8'] if u else []) + (['-i'] if 'i' in o else []) + ['--pattern', p]
        subprocess.run(e, check=True, timeout=60)
        inc += '#include "p%d.h"\nstatic const char *const a%d[] = {%s, 0}, *const w%d[] = {%s, 0};\n' % (i, i, ', '.join(map(q, alpha(p, u))), i, ', '.join(map(q, W[i])))
        tab.append('{%d,%s,%d,%s,%d,P%d_NCAPS,p%d_search,(SI)p%d_search_in,p%d_match_caps,p%d_next,a%d,w%d}' % (
            i, q(p), len(p), '|'.join(['0'] + ['PCRE2_UTF'] * u + ['PCRE2_CASELESS'] * ('i' in o)), u, i, i, i, i, i, i, i))
    with open(d + '/tab.h', 'w') as f: f.write(inc + '#define ROWS ' + ', \\\n'.join(tab) + '\n')
    g = subprocess.run(['gcc', '-O0', '-w', '-I', d, HERE + '/genans.c'] + ['%s/p%d.c' % (d, i) for i in ids] + ['-lpcre2-8', '-o', d + '/x'], capture_output=True, text=True)
    if g.returncode: return ['CC-FAIL %d %s' % (n0, g.stderr[:400])]
    g = subprocess.run([HERE + '/../../../../scripts/watchdog', '-s', '300', '-m', '2g', '-c', '290', '-S', 'capu4d3', '--', d + '/x'], capture_output=True)
    for i in ids: os.unlink('%s/p%d.c' % (d, i)); os.unlink('%s/p%d.h' % (d, i))
    os.unlink(d + '/x'); os.unlink(d + '/tab.h')
    return g.stdout.decode('utf8', 'replace').splitlines() + (['RUN-FAIL %d rc=%d' % (n0, g.returncode)] if g.returncode else [])
P, W = [], []
for l in open(tsv):
    o, h, w = l.rstrip('\n').split('\t'); P.append((o, bytes.fromhex(h))); W.append([bytes.fromhex(x) for x in w.split(',')])
with ThreadPoolExecutor(J) as pool:
    res = list(pool.map(text, enumerate(P))); n = collections.Counter()
    for (o, p), (v, x) in zip(P, res):
        n['WRONG' if v.startswith('WRONG') else v] += 1
        if v.startswith(('WRONG', 'SLOW')): print(v, o, p, x or '')
    ids = [i for i, r in enumerate(res) if r[0] == 'split']; n['split utf8'] = sum('u' in P[i][0] for i in ids)
    print('TEXT', len(P), dict(n)); sys.stdout.flush()
    tot = collections.Counter()
    for ls in pool.map(batch, [(k, ids[k:k + 40]) for k in range(0, len(ids), 40)]):
        for l in ls:
            if l.startswith('SUM'):
                for f in l.split('\t')[1:]: k, v = f.rsplit(' ', 1); tot[k] += int(v)
            else: print(l)
        sys.stdout.flush()
    print('TOTAL', ' '.join('%s=%d' % x for x in tot.items()))
