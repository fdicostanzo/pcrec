#!/usr/bin/env python3
"""lane capu4d3: the OFF gate against the lane's base. Every distinct corpus pattern, at the default engine, --engine=vm and
--engine=dfa, plus -fcomments: base's artifact equals this tree's but for the abi digits and the RX_VM_SEARCH line; a refusal equals.
  python3 -I off.py BASEPCREC PCREC [-j N]"""
import collections, os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tests/captures'))
import split_check as C
F = C.F; base, new = sys.argv[1:3]; t = C.T(new, new, '/nonexistent', None) if 0 else None
class Q(C.T):
    def __init__(self): self.t_cc = 60
t = Q(); pop = {}
for rel, row in F.emit_sweep.corpus_rows(new, F.ROOT, 60):
    p = F.emit_sweep.decode_escape(row['pattern']); fl = row['flags']
    if b'\0' not in p: pop[('u' if row['encoding'].startswith('utf') else '') + ('i' if 'i' in fl else '') + ('p' if 'u' in fl else ''), p] = 1
def norm(x, new):
    s = x.text if isinstance(x, C.Art) else 'REFUSED ' + x
    if new and isinstance(x, C.Art):
        s, n = re.subn(r'^#define RX_VM_SEARCH "vm"\n', '', s, flags=re.M)
        if n != ('\n#define RX_ENGINE "vm"' in s): return 'STAMP COUNT %d' % n
    return re.sub(r'\babi \(?12[01]\b|(?<=PCREC_RX_ABI_H )12[01]|(?<=!= )12[01]$|(?<=\.abi = )12[01]', lambda m: re.sub('12[01]', 'N', m[0]), s, flags=re.M)
def one(j):
    (o, p), a = j
    x, y = norm(t.art(base, o, p, a), 0), norm(t.art(new, o, p, a), 1)
    if x == y: return ('refused alike' if x.startswith('REFUSED') else 'equal'), None
    d = next((l for l in zip(x.split('\n'), y.split('\n')) if l[0] != l[1]), (x[-80:], y[-80:]))
    return 'DIFFERS', (o, p, a, d)
arms = [[], ['--engine=vm'], ['--engine=dfa'], ['-fcomments']]
n = collections.Counter(); shown = 0
with ThreadPoolExecutor(int(sys.argv[4]) if len(sys.argv) > 4 else 4) as pool:
    for (k, a), (v, d) in zip([(k, a) for a in arms for k in pop], pool.map(one, [(k, a) for a in arms for k in pop])):
        n[' '.join(a) or 'default', v] += 1
        if d and shown < 10: print('DIFFERS', *d); shown += 1
for k, v in sorted(n.items()): print(v, *k)
