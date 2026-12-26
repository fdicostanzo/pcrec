#!/usr/bin/env python3
"""review_patterns.py BASE NEW SCRATCH -- the patterns of reviews r377, r379 and r381 (price_patterns.tsv) and of K262,
each run by the sweep's own code against libpcre2 with a raised limit, groups included, from every start of the sweep's
texts and of texts that hold a match, a part of one, or neither. Gates as the sweep's: WRONG, NEW, ABSENT-new 0."""
import collections, os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sw = runpy.run_path(ROOT + '/tests/lookaround/k262_giveup_sweep.py')
g = sw['one'].__globals__
A = b'a' * 16
MORE = [A + b'@' * 12 + b'7', b'"' + b'12' * 6 + b'@' * 12 + b'ok', b'"12@@@', b'xab@' + A + b'.', b'=ab&' + A + b'!',
        b'ab@' + A + b'\nab@abcd.', b'12-' + A + b'.', b'12-abcd', b'aa bb 12', b'aa ' * 5 + b'1', b'Zaa ABC7', b'Zaa ABC',
        b'Zabcdeabcdefg7', b'ca' + b'a' * 15 + b'b' * 17 + b'z', b'qbcabcdefgh', b'bcabcdefghzq', b' 1234 ', b'12345',
        b'@@@', b'@@', b'x' * 12 + b'aak@aa', b'x' * 12 + b'a' * 14, b'b' * 16, b'ab@\n', b'a@' + A, A + b'@@@', A + b'@@']
old = g['subjects']
g['subjects'] = lambda pat, lit: old(pat, lit) + MORE
os.makedirs(sys.argv[3], exist_ok=True)
rows = [l.rstrip('\n').split('\t') for l in open(HERE + '/price_patterns.tsv')] + [['', '^(?=([a-z]+)+@)a(?=(@))'], ['', '^(?=([a-z]+)+@)a']]
tot = collections.Counter()
for fl, pat in rows:
    for enc in ((), ('-e', 'utf8')):
        kind, _, _, x = g['one']((pat, tuple(fl.split()) + enc, '', sys.argv[1], sys.argv[2], True, sys.argv[3], []))
        c = x[0] if isinstance(x, tuple) else {}
        tot[kind] += 1
        tot.update(c)
        print(kind, dict(c), fl, *enc, pat, *(x[1].get('WRONG', ()) if c else [x]))
bad = tot['WRONG'] + tot['NEW'] + tot['ABSENT-new'] + tot['REFUSED-new']
print(dict(tot))
print('review_patterns: DONE rc=%d' % bool(bad))
sys.exit(bool(bad))
