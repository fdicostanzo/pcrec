"""walkutf: the largest count of words a list is still a DFA with, by bisection.   most.py WORDS ENC NAME=PCREC ..   (WORDS, families: range.py)"""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
import range as G
src, enc, *arms = sys.argv[1:]; W = G.words(src); arms = [a.split('=') for a in arms]
def dfa(exe, f, n):
    r = subprocess.run([exe, '-p', 'rx', '--features', 'all', '-e', enc, '-o', '-', '--pattern', G.FAM[f][1] % '|'.join(W[:n])], capture_output=True)
    return b'RX_ENGINE "dfa"' in r.stdout
def most(a):
    exe, f = a; lo, hi = 0, len(W) + 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if dfa(exe, f, m): lo = m
        else: hi = m
    return lo
with ThreadPoolExecutor(8) as X: R = list(X.map(most, [(e, f) for f in G.FAM for _, e in arms]))
print('# %s, %d words, -e %s: %s' % (src.rsplit('/', 1)[-1], len(W), enc, ' / '.join(n for n, _ in arms)))
for i, f in enumerate(G.FAM): print('%-18s %s' % (f, ' / '.join('%d%s' % (n, '+' if n == len(W) else '') for n in R[i * len(arms):(i + 1) * len(arms)])))
