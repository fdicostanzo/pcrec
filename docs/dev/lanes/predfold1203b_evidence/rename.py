#!/usr/bin/env python3
r"""rename.py -- lane predfold1203b, step 1 (run once at the cut 9d1d5d06c): the no-shadowing census's renames.
Under `{*} := pcrec` (every printed program's stated convention) `date` is a bare sub-namespace name, so a program
binding `date := …`, a parameter `Y(date)` and a reference parameter `<-date` reuse a name in scope: the no-shadowing
compile error. Each is renamed `ymd` (free in every line touched: the cut's six files carry no `ymd`). Only the
program text is renamed: inside code spans, and the heads / binding names / line names written outside them; his
words (quoted) and the family `date` (`date.weekday_of`, the default-set table) are untouched. Prints each line's
before/after; asserts every listed line changes and nothing else does."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
DP = os.path.join(ROOT, 'docs/design/predicates/')
LINES = {'core.md': [398, 399, 400, 666, 1044, 1292, 1293, 1355, 1360, 1361, 1363, 1711, 1712, 1713, 1715, 1723, 1724, 1725,
                     1729, 1730, 1731, 2944, 3050, 3209, 3221, 3228, 3234, 3235, 3243, 3244, 3249, 3250, 3254,
                     3265, 3270, 3273, 3274, 3275, 3276, 3277, 3284, 3330, 3680, 3850],
         'parked.md': [236, 483, 484]}
OUT = (('(?<=<-)date\\b', 'ymd'), ('\\b(\\w+)\\(date\\) :=', '\\1(ymd) :=', ), ('(?<=, )date(?= :=\\s*$)', 'ymd'),
       ('^date\\.(year|month), from outside', 'ymd.\\1, from outside'), ("(?<!second )\\bdate's(?=\\s*$)", "ymd's"),
       ('the same date:', 'the same ymd:'))
def ren(l):
    parts = l.split('`'); out = []
    for k, p in enumerate(parts):
        if k % 2: p = re.sub(r'(?<![\w.])date\b', 'ymd', p)
        else:
            q = re.split(r'("[^"]*")', p)   # never inside a double-quoted span (his words, line names)
            for j in range(0, len(q), 2):
                for a, b in OUT: q[j] = re.sub(a, b, q[j])
            p = ''.join(q)
        out.append(p)
    return '`'.join(out)
for f, ns in LINES.items():
    path = DP + f; ls = open(path, encoding='utf-8').read().split('\n')
    assert not any('ymd' in l for l in ls), 'ymd already used in %s' % f
    for n in ns:
        old = ls[n - 1]; new = ren(old)
        assert new != old, (f, n, old[:120])
        assert re.sub(r'\bymd\b', 'date', new) == old, (f, n, 'a change other than date -> ymd')
        ls[n - 1] = new
        print('%s:%d\n  - %s\n  + %s' % (f, n, old, new))
    open(path, 'w', encoding='utf-8').write('\n'.join(ls))
print('rename.py: %d lines renamed' % sum(len(v) for v in LINES.values()))
