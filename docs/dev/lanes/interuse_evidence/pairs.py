#!/usr/bin/env python3
"""pairs.py TREE -- are two spellings the same set of texts? `A&~B` and `B&~A` both empty.

1 defs      each `active` text of `pcrec --list-definitions` against the escape it defines, under byte and utf8
2 counts    each pattern of tests/{possessify,counterk,altcls}/patterns.txt against the same text with its counts written out
            (X{2,4} as XX(?:X(?:X)?)?), a respelling made here, by text
3 oneend    each corpus pattern: `A&A(?s:.+)` empty = no match goes on into a longer match, so a start has ONE end and set
            equality is equality of what a search reports
Plants: the class with one character more (1), one copy less (2)."""
import os, re, subprocess, sys, time, collections
from concurrent.futures import ThreadPoolExecutor
TREE = sys.argv[1]
sys.path[:0] = [os.path.join(TREE, 'tests/startset'), os.path.dirname(os.path.abspath(__file__))]
sys.dont_write_bytecode = True
import startset_lib as L, ask as Q
def same(a, b, args=()):
    x, y = Q.ask('(?:%s)&~(?:%s)' % (a, b), args), Q.ask('(?:%s)&~(?:%s)' % (b, a), args)
    return 'equal' if x == y == 'empty' else 'refused' if 'refused' in x + y else 'DIFFER'
def show(n, c, t): print(n, dict(c), '%.1f s' % (time.time() - t))

t, c = time.time(), collections.Counter()
rows = [l.split('\t') for l in subprocess.run([Q.BIN, '--list-definitions'], capture_output=True, text=True).stdout.split('\n') if l and l[0] != '#']
for kind, sel, syn, order, pred, text, app in rows:
    if app != 'active' or text == '<builder>' or not text: continue
    if '= ' in text or not text.isascii(): c['prose, not a pattern'] += 1; continue
    ucp, utf = 'UCP' in pred, 'UTF8' in pred
    for args in ([['-e', 'utf8']] if utf or ucp else [[]]):
        r = same(syn, text, args + (['--ucp'] if ucp else []))
        plant = same(syn, '(?:%s|zz)' % text, args + (['--ucp'] if ucp else []))
        c['pair ' + r] += 1; c['plant ' + plant] += 1
        if r != 'equal': print('  defs', r, syn, pred, text, Q.ask('(?:%s)&~(?:%s)' % (syn, text), args))
show('defs', c, t)

ATOM = r'(\((?:\?:)?(?:[^()\\\[\]]|\\.|\[[^\]]*\])*\)|\[\^?\]?[^\]]*\]|\\.|[^\\(){}\[\]|*+?])'
def unroll(p, less=0):
    def f(m):
        x, lo, comma, hi = m.group(1), int(m.group(2)), m.group(3), m.group(4)
        lo = lo - less if lo else lo; s = x * lo
        if not comma: return s or '(?:)'
        if hi == '': return s + x + '*'
        n = int(hi) - lo - (0 if not less else less if int(m.group(2)) else 0) + (0 if int(m.group(2)) or not less else -less)
        return s + '(?:' + x * (n > 0) + ('(?:' + x) * (n - 1) + ')?' * (n - 1) + ')?' if n > 0 else s or '(?:)'
    q, k = re.subn(ATOM + r'\{(\d+)(,?)(\d*)\}\??', f, p)
    return q if k else None
t, c = time.time(), collections.Counter()
for d in ('possessify', 'counterk', 'altcls'):
    for p in open(os.path.join(TREE, 'tests', d, 'patterns.txt')):
        p = p.rstrip('\n')
        if not p or p[0] == '#': continue
        q, w = unroll(p), unroll(p, 1)
        if q is None: c['no count'] += 1; continue
        r = same(p, q); c['pair ' + r] += 1
        if r == 'equal':
            x = same(p, w); c['plant ' + x] += 1
            if x != 'DIFFER': print('  counts: plant', x, p, w)
        if r == 'refused': print('  counts: refused', p[:60])
        if r == 'DIFFER': print('  counts', p, q)
show('counts', c, t)

t, c = time.time(), collections.Counter()
def oneend(b):
    p, a = b['pattern'].decode('latin-1'), [x for x in b['args'] if not x.startswith('--engine')]
    if '--features' in a: a[a.index('--features') + 1] = 'all,bool-ops'
    else: a += ['--features', 'all,bool-ops']
    if 'bool-ops' in ' '.join(b['args']) or '&' in p or '~' in p: return 'left out (& or ~ in the text)'
    r = Q.ask('(?:%s)&(?:%s)(?s:.+)' % (p, p), a)
    return {'empty': 'one end', 'some': 'several ends'}.get(r, 'refused')
blocks, _ = L.corpus_blocks(Q.BIN, TREE)
with ThreadPoolExecutor(2) as ex: c.update(ex.map(oneend, blocks))
show('oneend', c, t)
print('questions', Q.calls[0])
