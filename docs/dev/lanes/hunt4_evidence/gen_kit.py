#!/usr/bin/env python3
"""gen_kit.py SEED N : patterns the kit switches `no-span-loop` (a fixed window with a stretch of 17 or more places of one class) and
`no-pres-ctx` (a needed byte or run with known characters before it) change; for group 3's hunt_skip -f, whose texts are long enough."""
import random, sys
r = random.Random(int(sys.argv[1])); c = r.choice; seen = set()
while len(seen) < int(sys.argv[2]):
    if r.random() < .5:
        cl = c(['[0-9a-f]', '[0-9a-f]', '[ab]', '[0-9]', '[a-c]', '[^b]', '\\w']); n = r.randrange(17, 34); o = c(['', '', '-', '[-x]', '[g-z]', 'x'])
        p = c(['%s{%d}%s', '%s{%d}%s', '(?<!a)%s{%d}%s', '%s{%d}(?!b)%s', '(?<=b)%s{%d}%s']) % (cl, n, o) + (c(['[g-z]{18}', '[ab]{2}', '']) if o else ''); al = 'ab-x'
    else:
        b = ''.join(c(['a', 'b', '[ab]', 'c']) for _ in range(r.randrange(1, 7))); z = c(['z', 'zy', '[xy]z', 'z\\w', 'zb*', 'xz?y', 'z(?=b)'])
        p = c(['(?<=%s)%s', '(?<=%s)%s', '(?<=%s)%s', 'a*(?<=%s)%s', '(?:(?<=%s)|b)%s', '[ab]+(?<=%s)%s', '(?<=%s)(?<!cb)%s', '(?<=%s)%s$']) % (b, z); al = 'abczxy'
    seen.add((p, al))
for p, al in sorted(seen): print('\t' + p + '\t' + al)
