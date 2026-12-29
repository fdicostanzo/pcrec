#!/usr/bin/env python3
"""bigcases.py : PATTERN<TAB>TEXT.. for hand.sh, counts next to a limit: 255..257, unroll widths, nested products past the size caps, counted groups that are called."""
def near(unit, m, n, pre='', post=''):
    ks = sorted({max(0, k) for k in (m-1, m, m+1, n-1, n, n+1) if k is not None})
    return [pre + unit*k + post for k in ks]
out = []
def add(p, *t): out.append((p, [x for x in dict.fromkeys(t) if x]))
for m, n in ((255,255),(256,256),(257,257),(254,257),(0,256),(127,129),(63,65),(31,33)):
    q = '{%d}' % m if m == n else '{%d,%d}' % (m, n)
    add('a%sb' % q, *near('a', m, n, 'xa', 'b')); add('^[ab]%s$' % q, *near('a', m, n)); add('(?:ab)%sa' % q, *near('ab', m, n, 'b', 'a')); add('(a)%s\\1' % q, *near('a', m, n))
    add('(?:(a)|b)%sc' % q, *near('ab', m//2, n//2, '', 'c'), *near('b', m, n, 'a', 'c')); add('(?:a|(b)c)%s?\\1?$' % q, *near('a', m, n), *near('bc', m, n)); add('x[ab]%s+a' % q, *near('b', m, n, 'x', 'a'), *near('a', m, n, 'x', 'a')); add('(?>a|ab)%sb' % q, *near('a', m, n, '', 'b'))
for a in (7,8,9,15,16,17):
  for b in (7,8,9,16):
    add('(?:(?:(a)|b){%d}c){%d}' % (a, b), ('ab'*20)[:a].join(['']*1) + (('b'*a+'c')*b), ('ab'*20)[:a]*0 + (('ab'*20)[:a]+'c')*b, (('ab'*20)[:a]+'c')*(b-1), (('ab'*20)[:a]+'c')*(b+1))
    add('^(?:(?:ab|(c)){%d,%d}d){%d,}?\\1' % (a, a+2, b), ('ab'*a+'d')*b+'c', ('c'*(a+1)+'d')*b+'c', ('c'*(a+2)+'d')*(b+1)+'cc', ('c'*(a+3)+'d')*b+'c')
for k in (8, 9, 12, 14, 16): add('(?:a|b)*a(?:a|b){%d}' % k, 'b'*5+'a'+'b'*k, 'b'*5+'a'+'b'*(k-1), 'ab'*k); add('(a|b)*?a((a|b){%d})$' % k, 'ab'*k, 'b'*5+'a'+'b'*k, 'b'*9+'a'+'b'*(k-1))
for q in ('{8,12}','{9}','{7,}','{8,12}?','{8,12}+'):
    add('((?:a|(bc))%s)d(?1)\\2' % q, 'a'*8+'bcd'+'a'*9+'bc', 'bc'*9+'d'+'bc'*10, 'a'*12+'d'+'a'*13+'bc'); add('^((?:a(?1)?b|(c))%s)$' % q, 'c'*9, 'ab'*9, 'a'+'c'*9+'b'+'ab'*8, 'ab'*4+'acccccccccb'+'c'*4)
    add('(?:(x(?:a|bc)%s)|y)(?1)' % q, 'x'+'a'*9+'x'+'bc'*9, 'y'+'x'+'a'*20, 'yx'+'a'*7); add('(?=((?:a|bc)%s))a+\\1' % q, 'a'*20, 'a'*30, 'a'*9+'bc'*3, 'a'*17); add('(?<!(?:a|b)%s)c' % q.rstrip('?+') if q[-1] != '}' or ',}' not in q else 'c%s' % q, 'a'*9+'c', 'c', 'a'*7+'c')
for p, t in out: print(p, *t, sep='\t')
