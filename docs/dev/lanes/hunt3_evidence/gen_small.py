#!/usr/bin/env python3
"""gen_small.py seq | mix SEED N | utf SEED N : small patterns for hunt_skip -f. seq: EVERY sequence of three items; mix: N of the shapes with an alternation or a loop round items; utf: the same over two-byte and three-byte characters; back SEED N: a look or gate, a word, then a loop that comes back to where the word may start; edge SEED N: a lookbehind that may be left out, then a counted run (K277); one SEED N: one character with an assertion after or beside it"""
import itertools, random, sys
I = ['a', 'b', '[ab]', 'a*', 'b?', 'a+?', '(?:ab)*', '\\n?', '^', '$', '\\b', '\\B', '(?m:^)', '(?m:$)', '(?<=a)', '(?<!b)', '(?=b)', '\\G', '\\z', '(?<=ab)']
U = ['\\x{e9}', 'b', '[\\x{e9}\\x{20ac}]', '\\x{e9}*', 'b?', '\\x{20ac}+?', '(?:\\x{e9}b)*', '[^b]', '^', '$', '\\b', '\\B', '(?m:^)', '(?<=\\x{e9})', '(?<!\\x{20ac})', '(?=\\x{e9})', '.', '\\K', '(?<=\\x{e9}b)']
Z = ['(?:%s|%s)%s', '%s(?:%s|%s)', '%s|%s%s', '%s%s|%s', '(?:%s%s)*%s', '(?:%s|%s)*%s', '(?:%s%s|)%s', '(%s|%s)+?%s', '(?:%s%s){2}%s', '%s(?:%s%s)*', '(?:%s|%s)%s$', '%s(?>%s|%s)', '%s[^a]*%s%s', '(?:%s%s)?%sb', 'x*%s%s%s', '(?:%s|b%s)%sab']
def chance(r, p): return r.randrange(100) < p
if sys.argv[1] == 'seq': ps = [''.join(t) for t in itertools.product(I, repeat=3)]; fl = ''; al = 'ab\n'
elif sys.argv[1] == 'edge':
    r = random.Random(int(sys.argv[2])); ps = []; fl = ''; al = 'aaaab \n'; c = r.choice
    while len(ps) < int(sys.argv[3]):
        k = r.randrange(1, 7); b = ''.join(c('aaaaaab') for _ in range(k)); lo = r.randrange(0, 4); hi = lo + r.randrange(1, 7); q = c(['', '', '', '?', '+'])
        h = c(['(?:(?<=%s)|)', '(?:|(?<=%s))', '(?:(?<=%s)|b)', '(?:(?<=%s)|b?)', '(?<=%s)', '(?<!%s)', '(?:(?<=%s)|(?<=b))', '(?:(?<=%s)a|)', '(?:(?<=%s)|\\b)', '(?:(?<=%s))?', '(?:(?<!%s)|a)']) % b
        ps.append(c(['', '', '', 'b?', 'a?', '(?m:^)?']) + h + c(['a', 'a', '[ab]', '\\w', '[^b]']) + '{%d,%d}' % (lo, hi) + q + c(['', '$', '$', '\\z', '\\Z', 'b', '\\b', 'a?$', '(?=b|$)', '[ab]$', '(?!a)', '\\n?$']))
elif sys.argv[1] in ('back', 'one'):
    r = random.Random(int(sys.argv[2])); ps = []; fl = ''; c = r.choice
    while len(ps) < int(sys.argv[3]):
        if sys.argv[1] == 'back':
            w = c(['XYZ', 'XY', '[XY]Z', 'X[YZ]Z', 'XXY', 'XYX', 'X.Z', 'XYZY']); x = c('bc '); al = 'XYZbc '
            h = c(['(?<!%s)', '(?<!%s)(?<!Z)', '(?<![%sc])', '(?:(?<!%s)|(?<=c))', '(?<!X%s)', '(?<!Z%s)']) % x if chance(r, 75) else c(['\\b', '\\B', '(?<!\\w)', '(?m:^)', '(?:\\b|c)'])
            ps.append(h + w + c(['(?:%s%s)*', '(?:%s%s)+', '(?:%s%s)*?', '(?:%s%s|c)*', '(?:%s%s)?', '(?:%s%s){0,3}']) % (x, c([w, w, w, 'XY'])) + c(['c', 'cc', 'Z', '$', 'c$', 'bX', '[c ]', '']))
        else:
            al = 'abc '; o = lambda: c(['a', 'b', '[ab]', 'c', '[^a]', '\\w']); g = lambda: c(['', '', '\\b', '\\B', '$', '(?=c)', '(?!b)', '(?=c|$)', '(?<=a)', '(?<!c)', '(?=\\w)'])
            ps.append(c(['(?:%s%s|%s%s)', '%s%s|%s%s', '(?:%s%s|%s%s)$?', '(?:%s%s|%s%s)(?:|%s)' % ('%s', '%s', '%s', '%s', o())]) % (o(), g(), o(), g()))
else:
    r = random.Random(int(sys.argv[2])); u = sys.argv[1] == 'utf'; A = U if u else I; ps = []; fl = 'u' if u else ''; al = 'é€b' if u else 'ab\n'
    while len(ps) < int(sys.argv[3]): ps.append(r.choice(Z) % tuple(r.choice(A) for _ in range(3)))
for p in dict.fromkeys(ps): print(fl + '\t' + p + '\t' + al.replace('\n', '\\n'))
