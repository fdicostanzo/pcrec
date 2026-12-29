#!/usr/bin/env python3
"""gen_back.py seq3 | seq4 | nl3 | same3 | two SEED N | rnd SEED N | utf SEED N | alt SEED N | long SEED N | edge SEED N : pattern lists for hunt_back.
seq3, seq4: EVERY sequence of three (four) items; nl3: the same over `a` and newline, round the
final newline; same3: every order of one body as a lookbehind and a lookahead, required, refused or optional, with a run; two: two different lookarounds with a run before, between and after them;
alt: branches that end or begin with lookarounds of different lengths; edge: a lookbehind that may be left out, a
counted run and an end (K277, wider than group 3's); rnd: nested mixes; long: lookbehinds and
lookaheads of 4 to 14 characters beside runs of up to 14 (ask with LEN=7 RUNS3=1); utf: rnd over a two-byte and a
three-byte letter. Where a pattern has \\b, \\B or \\w its second letter is `-`, so that two letters still have two kinds."""
import itertools, random, sys
I3 = ['a', 'b', 'a*', 'a+', 'a{1,2}', 'a{2,4}', '[ab]{1,3}', 'a{0,3}?', '(?:ab)*', 'b?', '(?<=aa)', '(?:(?<=aaa)|)', '(?:(?<=ab)|)', '(?<!aa)', '(?=aa)', '(?!ab)', '(?:(?=aab)|)', '(?=a{2,3})',
      '\\b', '$', '\\z', '\\Z', '\\K', '\\n?', '^', '\\G']
I4 = ['a', 'b?', 'a{1,3}', 'a+', '[ab]{2}', '(?:(?<=aaa)|)', '(?<=ba)', '(?<!aba)', '(?:(?=aab)|b)', '(?=ba)', '(?!aa)', '$', '\\K', '\\b']
N3 = ['a', 'a{1,3}', '\\n', '\\n?', '\\n{1,2}', '$', '\\Z', '\\z', '(?m:$)', '(?m:^)', '(?=\\n?\\n)', '(?!\\n?\\n)', '(?=\\n|aa)', '(?:(?=\\n\\n)|)', '(?<=a\\n)', '(?:(?<=aa)|)', '(?<!\\na)', '[^a]', '\\b', '\\K', '(?=a?\\n)', '(?!\\na)', '(?:a|\\n)*']
def out(p, u=False):
    if '\\n' in p and 'b' not in p.replace('\\b', ''): return '\t' + p + '\ta\\n'
    dash = '\\b' in p or '\\B' in p or '\\w' in p
    if dash: p = p.replace('\\b', '\0').replace('b', '-').replace('\0', '\\b')
    al = 'a-' if dash else 'ab'
    if u: p = p.replace('a', 'é').replace('b', '€').replace('\\€', '\\b'); al = al.replace('a', 'é').replace('b', '€')
    return ('u' if u else '') + '\t' + p + '\t' + al
def main():
    k = sys.argv[1]; ps = []; u = k == 'utf'
    if k in ('seq3', 'seq4'):
        for t in itertools.product(*[I3 if k == 'seq3' else I4] * int(k[3])):
            ps.append(''.join(t))
    elif k == 'nl3': ps = [''.join(t) for t in itertools.product(N3, repeat=3)]
    elif k == 'same3':
        for b in ['aa', 'ab', 'ba', 'aba', 'aab', 'baa', 'a|ba', 'ab|b', 'aa?', 'a?b', 'a[ab]b', 'a{2,3}', '[ab]a']:
            L = [x % (w, b) for w in ('?<=', '?<!', '?=', '?!') for x in ('(%s%s)', '(?:(%s%s)|)', '(?:(%s%s)a|b)')]
            for x, y in itertools.product(L, repeat=2):
                for f in ['%sa{1,3}%s', '%s%sa*$', 'a{0,2}%s%s', '(?:%sa|b%s)+', '%s[ab]{2}%s$']: ps.append(f % (x, y))
    else:
        r = random.Random(k + sys.argv[2]); c = r.choice
        ch = lambda: c(['a', 'a', 'a', 'b', '[ab]', '.', '\\w'] if r.random() < .3 else ['a', 'a', 'b', '[ab]'])
        def cnt():
            lo = r.randrange(0, 5); return c(['{%d,%d}' % (lo, lo + r.randrange(1, 6))] * 5 + ['{%d}' % (lo + 1), '{%d,}' % lo, '*', '+']) + c(['', '', '', '?', '+'])
        def run(): return c(['a', 'a', 'a', '[ab]', 'b', '(?:ab)', '(?:a|ba)', '(?:aa|b)', '[^b]', '(?:a(?=a)|b)']) + cnt()
        def body(d=0):
            x = r.random()
            if x < .7: return ''.join(ch() for _ in range(r.randrange(1, 7)))
            if x < .85: return '|'.join(''.join(ch() for _ in range(r.randrange(1, 5))) for _ in range(2))
            return ch() + c(['a{1,3}', 'a{2}', 'b?', '[ab]{1,2}', 'a*' ]) + ch()
        def look(way=None):
            w = way or c(['<=', '<=', '<=', '<!', '=', '=', '!']); return '(?' + w + body() + ')'
        def opt(x): return c(['%s', '%s', '(?:%s|)', '(?:|%s)', '(?:%s)?', '(?:%s|b)', '(?:%sa|)', '(?:%s|a)', '(?:%s)??', '(?:%s|b?)']) % x
        def end(): return c(['', '', '$', '$', '$', '\\z', '\\Z', '\\b', 'b', 'a?$', '\\n?$', '(?m:$)', '\\n?\\z', '\\K', '(?=b|$)'])
        def nest(d):
            x = r.random()
            if d == 0 or x < .35: return run()
            if x < .6: return opt(look())
            if x < .72: return '(?:%s|%s)' % (nest(d - 1), nest(d - 1))
            if x < .8: return '(?:%s)%s' % (nest(d - 1) + nest(d - 1), c(['*', '+', '?', '{1,3}', '{2}']))
            if x < .84: return '(%s)' % nest(d - 1)
            if x < .87: return '(?>%s)' % nest(d - 1)
            if x < .9: return c(['\\K', '\\b', '\\B', '(?m:^)', '(?m:$)', '\\G'])
            return nest(d - 1) + nest(d - 1)
        n = int(sys.argv[3]); seen = set()
        while len(seen) < n:
            if k == 'two':
                p = c(['', run(), 'b', 'b?']) + opt(look()) + c(['', run(), run(), 'a', 'a?']) + opt(look()) + c(['', run(), run(), 'a']) + end()
            elif k == 'alt':
                m = r.randrange(2, 4); br = [c(['', 'a', 'ab', run()]) + c([look, lambda: ''])() + c(['', 'a', 'b', run()]) + c([look, lambda: ''])() for _ in range(m)]
                p = c(['', 'a', 'b?', run(), '^', '(?m:^)']) + '(?:' + '|'.join(br) + ')' + c(['', '', '+', '{1,3}', '?']) + c(['', 'a', run()]) + end()
            elif k == 'long':
                def lb():
                    n = r.randrange(4, 15); m = r.randrange(0, n); b = c(['a{%d}' % n, 'a{%d,%d}' % (max(1, n - 3), n), 'a{%d}b' % (n - 1), 'ba{%d}' % (n - 1), 'a{%d}[ab]a{%d}' % (m, n - m), '[ab]{%d}' % n, 'a{%d}ba{%d}' % (m, n - m)])
                    return opt('(?' + c(['<=', '<=', '<!', '=', '!']) + b + ')')
                def lr():
                    lo = r.randrange(0, 9); return c(['a', 'a', 'a', '[ab]', '(?:a|b(?=a))']) + c(['{%d,%d}' % (lo, lo + r.randrange(1, 9))] * 4 + ['{%d,}' % lo, '*']) + c(['', '', '', '?'])
                p = c(['', lr(), 'b?', 'b']) + lb() + c(['', lr(), lr(), 'a']) + c(['', lb()]) + c(['', lr(), lr()]) + end()
            elif k == 'edge':
                def lb1():
                    n = r.randrange(1, 8); b = ''.join(c('aaaaaab') for _ in range(n)); h = c(['(?<=%s)', '(?<=%s)', '(?<=%s)', '(?<!%s)']) % c([b, b, b, b + '|' + b[1:] + 'a', b[:-1] + '[ab]', 'a{1,%d}' % n])
                    return c(['(?:%s|)', '(?:|%s)', '(?:%s|b)', '(?:%s|b?)', '%s', '(?:%s|(?<=b))', '(?:%sa|)', '(?:%s)?', '(?:%s|a)', '(?:%s|(?=ab))']) % h
                def r1():
                    lo = r.randrange(0, 4); return c(['a', 'a', 'a', '[ab]', '[^b]']) + '{%d,%d}' % (lo, lo + r.randrange(1, 8)) + c(['', '', '', '?', '+'])
                p = c(['', '', 'b?', 'a?', 'b', r1()]) + lb1() + c(['', '', 'a', 'b?']) + r1() + c(['', '', '', lb1(), 'b?']) + c(['', '$', '$', '\\z', '\\Z', 'b', 'a?$', '(?=b|$)', '[ab]$', '(?!a)', '\\n?$'])
            else: p = nest(3) + c(['', nest(2)]) + end()
            if len(p) < 150: seen.add(p)
        ps = sorted(seen); r.shuffle(ps)
    for p in dict.fromkeys(ps): print(out(p, u))
main()
