#!/usr/bin/env python3
"""fliparch: re-classify the fliploss1 population (555 dfa/vm keys) at tree T.
usage: pop_at_T.py PCREC census.tsv outdir  -> prints tallies, writes outdir/pop.tsv"""
import sys, subprocess, os, re, collections
from concurrent.futures import ThreadPoolExecutor
P, tsv, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
rows = [l.rstrip('\n').split('\t') for l in open(tsv, encoding='utf8', errors='replace')]
rows = [r for r in rows if len(r) >= 7 and r[2] == 'dfa' and r[3] == 'vm']

def g(t, k):
    m = re.search(r'#define RX_' + k + r' "([^"]*)"', t)
    return m.group(1) if m else '-'

def one(r):
    h, src, _, _, flags, enc, pat = r[:7]
    o = f'{out}/{h}.c'
    cmd = [P, '--features', 'all', '-p', 'rx', '-o', o, '--pattern-esc', '--pattern', '"' + pat + '"']
    if 'i' in flags: cmd.append('-i')
    if enc: cmd += ['-e', enc]
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        return [h, src, 'TIMEOUT'] + ['-'] * 5 + [pat]
    if p.returncode: return [h, src, 'ERR'] + ['-'] * 5 + [pat]
    t = open(o, errors='replace').read()
    seed = ('primed' if re.search(r'rx_forward_primed_seed_state\[', t) else
            'seeded' if re.search(r'rx_forward_seed_state\[', t) else 'constant')
    # the NEXT block's entry test (pf_open): `if (forward_state == N && ...== (size_t)-1)`
    entry = len(re.findall(r'if \(forward_state == -?\d+ && last_accept_position == \(size_t\)-1\)', t))
    return [h, src, g(t, 'ENGINE'), g(t, 'DFA_PREFILTER'), g(t, 'REQ_HANDOFF'), seed, str(entry),
            g(t, 'DFA_TABLE'), pat]

with ThreadPoolExecutor(12) as ex:
    res = list(ex.map(one, rows))
with open(out + '/pop.tsv', 'w') as w:
    for x in res: w.write('\t'.join(x) + '\n')
print('rows', len(res))
c = collections.Counter((x[3], x[5]) for x in res)
for k, v in sorted(c.items(), key=lambda kv: -kv[1]): print(v, 'prefilter=%s seed=%s' % k)
print('handoff K>0:', sum(1 for x in res if x[3] == 'handoff' and x[4] not in ('0', '-', 'none')))
print('handoff K values:', collections.Counter(x[4] for x in res if x[3] == 'handoff'))
print('engine:', collections.Counter(x[2] for x in res))
print('NEXT entry test present:', sum(1 for x in res if x[6] != '0'))
