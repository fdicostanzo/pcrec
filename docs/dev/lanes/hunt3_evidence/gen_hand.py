#!/usr/bin/env python3
"""gen_hand.py : hand-aimed patterns, one family a sentence of hunt3_assumptions.md; FLAGS TAB PATTERN [TAB ALPHABET] on stdout, for hunt_skip -f"""
import itertools
out = []
def add(fl, alpha, *ps):
    for p in ps: out.append((fl, p, alpha))
F = ['', 'i', 'u', 'iu']
# run inside a lookbehind (K < 0), start positions inside and past the run
for h, b in itertools.product(['(?<=foobar)', '(?<=xfoo)', '(?<=foo)(?<!xfoo)', '(?<=foo\\b)', '(?<=(?:foo|bar)baz)', '(?<!z)(?<=foobar)', '(?:(?<=foo)|^)', '(?<=foo.)'], ['\\d*x', '', 'b?', '(?:bar)*x', '\\w*$', '(?=b)', '\\b', '(b|)(?:foo)?', '.*?z']):
    add('', 'fobarxz1 ', h + b)
# landing / pinned with a look before or after
add('', 'abcx \n', '(?<!ab)c*', '(?<=a)b*', '\\b', '\\B', '(?:\\b|xy)a', '(?:\\b|b)a', '(?<!b)(?:ab)*', '(?<=\\w) *a', '(?:a|c(?<=xac))', 'a(?:|c(?<=xac))', '(?:a|b(?!c))', '[ab](?=c|$)', '(?:^|a)b*', '(?:^|(?<=a))b?', '(?:$|a)', '(?:\\b|(?<=c))x*', '[^a]?(?<!b)', 'a?(?<!b)', '(?:a|b\\b)', '\\Ba|b', '(?:a\\b|b\\B)')
# a machine whose loop comes back to its start state (K182's class)
for ctx, r in itertools.product(['(?<!b)', '\\b', '\\B', '(?<!\\w)', '(?m:^)', '(?<=c|b)', '(?:^|(?<=b))'], ['XYZ(?:bXYZ)*c', 'XYZ(?: XYZ)*c', 'XY(?:\\nXY)*c', '[XY]Z(?:b[XY]Z)*c', '(?:XYZ)?(?:bXYZ)*c']):
    add('', 'XYZbc \n', ctx + r)
# end window and the walk from the end
for h, m, e in itertools.product(['', '\\b', '(?<!a)', '(?<=\\n)', '(?m:^)'], ['abc', 'a{0,3}', '[ab]{1,3}', '(?:a|bc|)', '\\n?', 'c\\n', '[^a]{2}', '(?:ab|\\n)'], ['$', '\\Z', '\\z', '\\b$', '\\n?$', '$\\n?', '(?:$|\\z)', '(?:c|$)', '(?=\\z)', '(?=c?$)', '\\B$']):
    add('', 'abc\n ', h + m + e)
# start anchors by a weak way, \G and the character before
add('', 'abxy\n ', '(?m)^ab', '(?m)^a*$', '(?m)(?:^|x)ab', '(?m)(?:^a|^b)y', '(?m)(?:^a|(?<=\\n)b)y', '(?<=\\n)a|(?m:^)b', '(?<=x)a|(?<=x)b', '(?<=x)a|b', '(?<=x)a|(?<=y)b', '(?<=\\n)a|(?<=y)b', '(?:(?<=x)|(?<=y)|(?<=b))[ab]+', '(?:(?<=x)|(?<!y))a', '(?:(?<=x)|(?<!x))a', '(?:(?<=x)|\\b)a', '(?:(?<=x)|)a', '(?<=x|\\n)a+', '(?:(?m:^)|\\b)x*y', '(?:x|)^y', '(?:^)?y', '(?:^){0,2}y', '(?:^x|y)', '(?:^x|\\Gy)', '\\Gx|y', '\\Gx|^y', '(?:\\G|a)b', '(?=\\G)a', '(?=^)a|b', '(?<!x)\\Ga*', '\\G(?<=a)b*', '\\A\\Ga', '(?m)^$', '(?m)$\\n^', '(?m)$.*?^b', '(?m)^(?<=\\n)a', '(?m)(?<!a)^b', '(?s)^.*b', '(?s).*b', '.*b', '.*?b$', '(?>.*)b?', '(?<=\\n).*b', '(?:.*)+b', '(.*)b\\1', '(?>.*?a)(?<=ba)', '(?m)^.*?b', '\\K^a', 'x\\K(?m:^)?a')
# landmark: the text before it may, may not, may just touch it
for p, l, r in itertools.product(['[^@]*', '[a-z]+', '\\w*?', '(?:a|b@)*', '[^@#]*', '\\b\\w+', '(?<!a)\\w+', '(?<=@)\\w*', '\\w{0,3}', '(?:\\w|#)+', '(?:^|\\w+)', '\\s*\\w+\\s*'], ['@', '[@#]', '(?=@)', '(?:@|#)'], ['\\w+', '\\w*$', '(?<=a@)\\w', 'a?#', '\\b', '[^@]*@', '']):
    add('', 'ab@# c0', p + l + r)
# needed run and byte: optional, alternated, looked at, across zero-width things
add('', 'fobarxz ', '(?:foo)?bar', '(?:foo|)bar', '(?:foo|bar)z', '(?:xfoo|zfoo)', '(?:foo(?=b)|foo)a', 'f(?=oob)o', 'fo(?!ob)o', 'foo(?=bar)b', '(?=foobar)foo', '(?=.*foo)b', '(?=.*bar)f', '(?!foo)...bar', '(?<=foo)bar', '(?:(?=foo)|b)a?', '(?:fo){2}b', '(?:fo){1,2}b', '(?:fo){0,2}b', '(?:fo)*b', '(?>fo|foo)bar', '(?>foo|fo)bar', '(foo)?bar(?:\\1)?', '(f)(o)\\2bar', 'fo\\Kobar', '(?:f\\Ko|x)obar', '(?:x|foobar)*z', '\\w*foobar', '\\w*?foobar\\w*', '[^o]*foo', '(?:[^b]*b)?ar', 'f.*bar|f.*baz', 'x*(?:foo)+(?:bar)*$', 'foo\\b.bar', '(?:foo\\b|bar).', '(?:oo)+f', 'o*oof', 'o?oob', '(?:a|fo)?oba', 'foobar|foobaz|xoobar', '(?:foo|zoo)bar(?<!foobar)', '(?<!foo)bar', '(?s)(?=.{0,3}bar)f.')
add('i', 'sSkKaA', 'ask', 'kiss', '[sk]a', '(?:s|k)ss', 'a*sk', '(?-i:s)k', '(?-i:k)sa|KS', '[^s]k', '(?<=k)s', '(?<!s)kk', 'ss(?=k)')
for f in ('iu',): add(f, '', '\\x{17f}k', 'ask', 'kiss', '(?<=\\x{212a})s', '[\\x{212a}s]a', '[^\\x{17f}]k', '(?:k|\\x{17f})+a', 'ss$', '\\bsk', 'k{2}s?', '\\x{df}s', '(?<!k)\\x{17f}', '(?-i:\\x{17f})k', 'x*\\x{212a}+$', '(?:s|kk){2}', '\\x{e9}\\x{c9}', '\\x{3b1}\\x{391}?s')
add('u', '', '\\x{e9}\\x{20ac}', '\\x{e9}*\\x{20ac}', '[\\x{e8}\\x{e9}]b', '[^\\x{e9}]b', '(?<=\\x{e9})b', '(?<!\\x{20ac})\\x{e9}', '.\\x{e9}', '..$', '\\b\\x{e9}', '\\B.', '(?<=.)\\x{1f600}', '\\x{1f600}|\\x{e9}a', '[\\x{80}-\\x{7ff}]a', '[^a]*a', '[^\\x{20ac}]*\\x{20ac}b', '\\x{e9}?\\x{e8}?a', '(?:\\x{e9}|a)*b$', '\\x{80}', '[\\x{80}\\x{81}]+$', '(?m)^\\x{e9}', '\\K\\x{e9}', '\\G\\x{e9}|a', '(\\x{e9}|a)\\1b', '.{2,3}\\x{e8}', '(?=\\x{e9})..', '(?!\\x{e9})..b')
add('', '\0\x7f'.replace('\0', '') + 'a', '\\x00a', 'a\\x00', '\\x00*a', '[\\x00\\xff]a', '\\xff\\xfe', '\\xff*\\xfe', '[^\\x00]a', '\\x80\\x7f', '[\\x80-\\xff]\\x00', '\\x00{2}$', '\\x00$', '(?<=\\x00)\\xff', '(?<!\\xff)\\x00', '\\x7f+\\x80', '\\w\\xff', '\\W\\x00', '\\xff\\xff\\xff\\x00', '(?:\\x00|\\xff)+\\n')
add('', 'abc \n', '(?s).{3}$', '\\R'.replace('\\R', '(?:\\r\\n|\\n)a'), '(?<=(a|b))c', '(?<=ab|b)c', '(?*a)b?', '(?<*ab|b)c?')
# \K, calls
add('', 'abcx ', 'a\\Kb*', '(?:a\\K)*b', 'x*\\K', 'a\\K(?=b)', '(?:x\\K|a)b', '\\Kx?', '(a)(?1)b', '(ab|)(?1)c', '(?:(a)|b)(?1)', '(?1)c(ab)', '(a|(?1)b)c', '(?(DEFINE)(ab))x?(?1)c', '(x(?1)?a)b', '(\\b)(?1)a', '(^)?(?1)a', '(?1)a(^|b)', '($|a)(?1)')
seen = set()
for fl, p, a in out:
    if (fl, p) in seen: continue
    seen.add((fl, p)); print(fl + '\t' + p + ('\t' + a.replace('\n', '\\n') if a else ''))
