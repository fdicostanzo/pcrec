#!/usr/bin/env python3
"""capu4d6 R-1: what an emit_sweep arm lost when the VM-free search became the default. Over emit_sweep's own population
(distinct corpus patterns, stream c-default): the patterns an arm's flag changes by default, and with -fno-vm-free-search on
BOTH sides; and for each one that only the second has, the search its default artifact says it runs.
  J=8 python3 -B armloss.py TREE > OUT.tsv"""
import os, re, sys
from multiprocessing import Pool
T = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.join(T, 'scripts'))
import emit_sweep as es
BIN = os.path.join(T, 'build/pcrec')
ARMS = [('byte', '--harness=no-end-window'), ('byte', '-fno-run-prefilter'), ('byte', '-fno-start-set'),
        ('utf8', '-fno-start-set')]
DENY = ['-fno-vm-free-search']


def c(p, *args):
    exe, a = es.lever_argv(BIN, list(args))
    ok, out = es.compile_stream_c(exe, p, 60, extra=a)[:2]
    return out if ok else None


def one(p):
    res = []
    for base, flag in ARMS:
        b = list(es.ARM_BASES[base])
        d0, d1, n0, n1 = c(p, *b), c(p, *b, flag), c(p, *b, *DENY), c(p, *b, *DENY, flag)
        how = [n for n, x, y in (('default', d0, d1), ('denied', n0, n1)) if x is not None and y is not None and x != y]
        say = lambda k: (re.findall(r'(?m)^#define RX_%s "(.*)"$' % k, d0.decode('latin-1') if d0 else '') or ['-'])[0]
        if how:
            res.append((base, flag, '+'.join(how), say('ENGINE'), say('VM_SEARCH'), say('DFA_SCAN'),
                        p.decode('latin-1').encode('unicode_escape').decode()))
    return res


if __name__ == '__main__':
    pats = es.distinct_patterns(es.enumerate_corpus(BIN, T, 120))
    n = {}
    with Pool(int(os.environ.get('J', '8'))) as pool:
        for rs in pool.imap(one, pats, chunksize=16):
            for r in rs:
                n[r[:5]] = n.get(r[:5], 0) + 1
                if r[2] != 'default+denied':
                    print(*r, sep='\t')
    print('#', len(pats), 'distinct patterns; base, flag, differs in, the default artifact\'s ENGINE and VM_SEARCH')
    for k, v in sorted(n.items()):
        print('#', v, *k, sep='\t')
