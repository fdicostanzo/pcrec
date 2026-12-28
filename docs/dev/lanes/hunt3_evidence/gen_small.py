#!/usr/bin/env python3
"""gen_small.py seq | mix SEED N | utf SEED N : small patterns for hunt_skip -f. seq: EVERY sequence of three items; mix: N of the shapes with an alternation or a loop round items; utf: the same over two-byte and three-byte characters"""
import itertools, random, sys
I = ['a', 'b', '[ab]', 'a*', 'b?', 'a+?', '(?:ab)*', '\\n?', '^', '$', '\\b', '\\B', '(?m:^)', '(?m:$)', '(?<=a)', '(?<!b)', '(?=b)', '\\G', '\\z', '(?<=ab)']
U = ['\\x{e9}', 'b', '[\\x{e9}\\x{20ac}]', '\\x{e9}*', 'b?', '\\x{20ac}+?', '(?:\\x{e9}b)*', '[^b]', '^', '$', '\\b', '\\B', '(?m:^)', '(?<=\\x{e9})', '(?<!\\x{20ac})', '(?=\\x{e9})', '.', '\\K', '(?<=\\x{e9}b)']
Z = ['(?:%s|%s)%s', '%s(?:%s|%s)', '%s|%s%s', '%s%s|%s', '(?:%s%s)*%s', '(?:%s|%s)*%s', '(?:%s%s|)%s', '(%s|%s)+?%s', '(?:%s%s){2}%s', '%s(?:%s%s)*', '(?:%s|%s)%s$', '%s(?>%s|%s)', '%s[^a]*%s%s', '(?:%s%s)?%sb', 'x*%s%s%s', '(?:%s|b%s)%sab']
def ok(p):
    return not any(x in p for x in ('^*', '$*'))
if sys.argv[1] == 'seq': ps = [''.join(t) for t in itertools.product(I, repeat=3)]; fl = ''; al = 'ab\n'
else:
    r = random.Random(int(sys.argv[2])); u = sys.argv[1] == 'utf'; A = U if u else I; ps = []; fl = 'u' if u else ''; al = 'é€b' if u else 'ab\n'
    while len(ps) < int(sys.argv[3]): ps.append(r.choice(Z) % tuple(r.choice(A) for _ in range(3)))
for p in dict.fromkeys(ps): print(fl + '\t' + p + '\t' + al.replace('\n', '\\n'))
