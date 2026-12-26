#!/usr/bin/env python3
"""lane capu4d3: N made-up patterns with this lane's own alphabet (seeded), one line `opts TAB pattern_hex TAB text_hex,..` each on stdout.
Groups go at every kind of place; fillers are loops, classes, counted repeats, alternations, atomic and possessive pieces,
lookarounds, anchors, \\G, \\K, boundaries; utf8 rows use characters of two, three and four bytes. The texts are walks through the
pattern (which its zero-width pieces may still refuse).  python3 -I gen.py N [SEED]"""
import random, sys
N = int(sys.argv[1]); R = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 26); C = R.choice
# a piece is (pattern, a function giving one text it takes)
def L(p, *t): return p, lambda: C(t)
BY = [L(c, c) for c in list('pqr') + ['pq', 'qr', 'rpq', '7', ' ']] + [L('\\n', '\n'), L('[pq]', 'p', 'q'), L('[^p]', 'q', '7', '\n'), L('\\d', '7', '4'),
      L('\\w', 'p', '7', 'r'), L('.', 'q', ' '), L('[p-r7]', 'r', '7'), L('\\s', ' ', '\n'), L('\\W', ' ', '-')]
U8 = [L(c, c) for c in ['é', 'ß', 'ж', '€', '漢', '😀', 'éж', 'p', 'q']] + [L('[éж]', 'é', 'ж'), L('[^é]', 'ß', 'p', '漢'), L('[à-ÿ]', 'é', 'ÿ'), L('[€漢]', '€', '漢'),
      L('.', '😀', 'é', 'q'), L('\\w', 'p', 'q'), L('\\n', '\n')]
def seq(*x): return ''.join(p for p, _ in x), lambda: ''.join(f() for _, f in x)
def alt(x, y, w='(?:%s|%s)'): return w % (x[0], y[0]), lambda: C((x, y))[1]()
def rep(x, q, lo, hi): return x[0] + q, lambda: ''.join(x[1]() for _ in range(R.randint(lo, hi)))
def wrap(a, x, b=')'): return a + x[0] + b, x[1]
def atom(u): return C(U8 if u and R.random() < .7 else BY)
def one_char(u):
    a = atom(u)
    return a if len(a[0]) == 1 or a[0][0] in '[\\' else wrap('(?:', a)
def fix(u, d=0):
    """a piece of one length more often than not"""
    k = R.random()
    if k < .55 or d > 2: return atom(u)
    if k < .7: return seq(atom(u), atom(u))
    if k < .8: n = C([1, 2, 3, 5]); return rep(wrap('(?:', atom(u)), '{%d}' % n, n, n)
    if k < .9: return alt(atom(u), atom(u))
    return wrap('(?:', seq(fix(u, d + 1), fix(u, d + 1)))
QU = [('*', 0, 3), ('+', 1, 3), ('?', 0, 1), ('*?', 0, 3), ('+?', 1, 3), ('??', 0, 1), ('{1,3}', 1, 3), ('{2,}', 2, 4), ('{0,2}?', 0, 2), ('*+', 0, 3), ('++', 1, 3), ('{8,12}', 8, 12)]
def var(u):
    a = one_char(u); k = R.randrange(8)
    if k < 5: return rep(a, *C(QU))
    if k == 5: return rep(alt(fix(u), fix(u)), *C(QU[:3] + QU[6:7]))
    if k == 6: return wrap('(?>', rep(a, *C(QU)))
    return rep(wrap('(?:', seq(rep(a, *C(QU[:3])), fix(u))), *C(QU[:3]))
def zero(u):
    f = fix(u)[0]
    return L(C(['\\b', '\\B', '(?=%s)' % f, '(?!%s)' % f, '(?<=%s)' % atom(u)[0], '(?<!%s)' % atom(u)[0], '(?=%s%s)' % (var(u)[0], f), '\\K', '(?m:^)', '(?m:$)']), '')
def group(u, d=0):
    b = fix(u) if R.random() < .75 else var(u)
    if d < 2 and R.random() < .25: b = C([lambda: seq(group(u, d + 1), b), lambda: seq(b, group(u, d + 1)), lambda: seq(fix(u), group(u, d + 1), fix(u))])()
    if R.random() < .1: b = seq(zero(u), b)
    return wrap(C(['('] * 9 + ['(?<n%d>' % R.randrange(10 ** 6)]), b)
def one():
    u = R.random() < .3; p = []
    for _ in range(R.randint(1, 4)):
        if R.random() < .6: p.append(C([fix, fix, var, zero])(u))
        k = R.random()
        if k < .75: p.append(group(u))
        elif k < .85: p.append(rep(wrap('(?:', seq(group(u), fix(u))), *C([('+', 1, 2), ('{2}', 2, 2), ('{1,3}', 1, 3), ('', 1, 1), ('*', 0, 2)])))
    if R.random() < .5: p.append(C([fix, var, zero])(u))
    head = L(C([''] * 9 + ['^', '\\A', '\\G', '(?m)^', '(?s)']), '')
    tail = C([L('', '')] * 8 + [L('$', '', '\n'), L('\\z', ''), L('\\Z', '', '\n'), L('(?:\\n|\\n\\n)?$', '', '\n', '\n\n'), L('(?:p|pq)?$', '', 'p', 'pq')])
    s = seq(head, *p, tail)
    return ('u' if u else '') + ('i' if R.random() < .12 else '') or '-', s[0], [s[1]() for _ in range(6)]
seen = set()
while len(seen) < N:
    o, p, s = one()
    if '(' in p and (o, p) not in seen: seen.add((o, p)); print(o, p.encode('utf8').hex(), ','.join(x.encode('utf8').hex() for x in dict.fromkeys(s) if len(x) < 100), sep='\t')
