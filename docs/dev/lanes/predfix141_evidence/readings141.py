#!/usr/bin/env python3
"""readings141.py -- lane predfix141: the manager's readings the r141 RULED section names, tested where a run can.
C3: a backreference name from a hole, one name known at compile time, is the literal name: `/(?<n>a)\\k<${m}>/`,
m := "n", is `(?<n>a)\\k<n>` (libpcre2: the inserted text compiles and matches as the written one).
C11: the per-entry default: `/(a)\\1/` as pcrec proper's pattern (a backreference: not a regular language, PCRE
matches it) vs as a predicate program (refused by the no-VM default): the run shows only the PCRE side.
Run from the worktree root: python3 -I -B <this>."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'rxmodel_evidence'))
import pcre2h as P
m = 'n'; inserted = '(?<n>a)\\k<' + m + '>'; written = '(?<n>a)\\k<n>'
for s in ('aa', 'ab', 'a'):
    a, b = bool(P.Pcre(inserted).whole(s)), bool(P.Pcre(written).whole(s))
    print('C3  `%s` whole %-3s inserted %s written %s %s' % (inserted, s, a, b, 'same' if a == b else 'DIFFER'))
r = P.Pcre('(a)\\1')
print('C11 libpcre2 `(a)\\1`: whole `aa` %s, `ab` %s (pcrec proper\'s entry: today\'s engine choice; a backreference has no DFA, so a predicate program needs the VM, refused by the no-VM default)' % (bool(r.whole('aa')), bool(r.whole('ab'))))
