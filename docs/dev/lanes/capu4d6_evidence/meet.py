#!/usr/bin/env python3
"""capu4d6: a dropped split and a waiting row in one compile. Every pattern of k278_evidence/movers.py's population, both
encodings, compiled by one -DPCREC_CAND_TRACE build by default and with -fno-vm-free-search. Asked:
  - both ship or neither does, and a refusal reads the same;
  - a default whose last run dropped its split ships the denied build's artifact, text for text;
  - with the `decline-split` records taken out, the retry rows of the two are the same where the split was dropped in every run.
  BIN=.. TESTS=tests BENCH=.../pcrec-bench/bench J=8 python3 -B meet.py"""
import collections as C, os, subprocess, sys
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__))
L = os.environ.get('LANES', os.path.join(H, '..'))
sys.path[:0] = [os.path.join(L, 'k278_evidence'), os.path.join(L, 'capdesign_evidence')]
for v in ('BASE', 'TRIAL'): os.environ.setdefault(v, os.environ['BIN'])
import movers as M


def run(k, utf8, *opt):
    pat, fl, _, bo = k
    a = [os.environ['BIN'], '--features', 'all,bool-ops' if bo else 'all', '-p', 'rx']
    a += ['-i'] * ('i' in fl) + ['--ucp'] * ('u' in fl) + ['-e', 'utf8'] * utf8
    try:
        r = subprocess.run(a + list(opt) + ['-o', '-', '--pattern', pat], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=300, preexec_fn=M.lim)
    except subprocess.TimeoutExpired:
        return 'timeout', b'', [], ''
    err = r.stderr.decode('latin-1').split('\n')
    rows = [l.split('\t')[3].split()[0] for l in err if l.startswith('CANDTRACE\tfallback')]
    say = '\n'.join(l for l in err if l.startswith('pcrec: ') or l.startswith('CANDORACLE'))
    return ('ok' if r.returncode == 0 else 'refused' if r.returncode == 1 else 'rc%d' % r.returncode), r.stdout, rows, say


def one(x):
    k, utf8 = x
    a, b = run(k, utf8), run(k, utf8, '-fno-vm-free-search')
    # the split ships; or its lowering showed that nothing matches, and the empty DFA artifact ships (tuning.md 2.63)
    empty = b'#define RX_ENGINE "dfa"' in a[1] and b'#define RX_ENGINE "vm"' in b[1]
    split = b'#define RX_VM_SEARCH "dfa"' in a[1] or empty
    n = a[2].count('decline-split')
    how = 'nothing matches' if empty else 'split ships' if split else 'split dropped' if n else 'no split'
    runs = 'one run' if 'refuse' not in a[2][:-1] else 'more runs'
    waits = 'waited' if 'sel1-collapse' in a[2] and a[2].count('refuse') >= 1 else ''
    bad = []
    if a[0] != b[0]: bad.append('outcome')
    elif a[0] != 'ok' and a[3] != b[3]: bad.append('message')
    if not split and a[0] == b[0] == 'ok':
        if a[1] != b[1]: bad.append('text')
        if a[3] != b[3]: bad.append('notes')
    if not split and [r for r in a[2] if r != 'decline-split'] != b[2]: bad.append('rows')
    if 'CANDORACLE' in a[3]: bad.append('oracle')
    return k, utf8, (a[0], b[0], how, runs, waits, ','.join(bad) or 'same'), a, b


if __name__ == '__main__':
    import recount as RC
    keys = sorted({(k[0], k[1], '', k[3]) for k in RC.population() if len(k[0]) <= 100000}, key=repr)
    c = C.Counter()
    with Pool(int(os.environ.get('J', '4'))) as p:
        for k, utf8, t, a, b in p.imap_unordered(one, [(k, u) for k in keys for u in (False, True)], chunksize=8):
            c[t] += 1
            if t[5] != 'same' or (t[2] == 'split dropped' and t[3] == 'more runs'):
                print(t[5], 'utf8' if utf8 else 'byte', k[0].decode('latin-1').encode('unicode_escape').decode()[:300],
                      '%s/%s' % t[:2], ' '.join(a[2]), ' '.join(b[2]), a[3][:160].replace('\n', ' | '),
                      b[3][:160].replace('\n', ' | '), sep='\t', flush=True)
    print('#', len(keys), 'patterns, two encodings')
    for t, n in sorted(c.items()):
        print('#', n, *t, sep='\t')
