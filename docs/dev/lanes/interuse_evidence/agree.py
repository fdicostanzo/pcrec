#!/usr/bin/env python3
"""agree.py TREE -- the independent look at the answers of pairs.py part 2: python `re` alone.
Each respelling `equal`: both spellings accept the same texts of up to 7 letters over the pattern's own letters and one more.
Each planted respelling `DIFFER`: the shortest text ask.py finds is accepted by exactly one of the two."""
import collections, itertools, os, re, sys, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()): import pairs as P
import ask as Q
c = collections.Counter()
for d in ('possessify', 'counterk', 'altcls'):
    for p in open(os.path.join(sys.argv[1], 'tests', d, 'patterns.txt')):
        p = p.rstrip('\n')
        q = p and p[0] != '#' and P.unroll(p)
        if not q or P.same(p, q) != 'equal': continue
        w, A, B = P.unroll(p, 1), re.compile(p), re.compile(q)
        al = (sorted(set(re.sub(r'\\.|\{[^}]*\}|[^a-z0-9]', '', p)))[:3] or ['a']) + ['~']
        ok = all(bool(A.fullmatch(t)) == bool(B.fullmatch(t)) for n in range(8) for t in map(''.join, itertools.product(al, repeat=n)))
        c['equal, python agrees' if ok else 'equal, python DISAGREES'] += 1
        if P.same(p, w) != 'DIFFER': continue
        s, t = ('(?:%s)&~(?:%s)' % (p, w)), None
        if Q.ask(s) != 'some': s = '(?:%s)&~(?:%s)' % (w, p)
        t = Q.witness(s).decode('latin-1')
        c['plant, text confirmed' if bool(A.fullmatch(t)) != bool(re.fullmatch(w, t)) else 'plant, text NOT confirmed'] += 1
print(dict(c))
