#!/usr/bin/env python3
"""runs148.py -- lane predfix148's runs (libpcre2 through ../rxmodel_evidence/pcre2h.py, the callout model).

The kit (the predicate model of r148's probe kit, carried): a program `P & B1 & ~N1 & test` is the pattern P with an
end callout that checks every `&` pattern operand WHOLE on the stretch (core/filters/and), every `~` operand matching
it nowhere whole, then the conditions; labels are read through a per-pass marker group `p` (only a setting at or after
the marker counts). The DOMAIN of a label is the values it holds on every path that reaches the end of the FINAL
pattern (every `&` pattern operand and `~` applied; conditions excluded), over a finite pool (LIMIT below). `(h ?: S)`
is: present and in S, or absent and some value of the domain in S (core/conditions/form/optional-entry). Numbers are
canonical numerals (`05` is no number).
LIMITS: domains are over a finite pool (every string to length 3 on the pattern's alphabet); a label is read through
libpcre2's capture, so a label set at two depths is modelled by naming the outer setting apart (the inner, looped
one is what pcrec's loop rule leaves at the read: core/labels "does not survive the loop"); libpcre2 cannot compile a
duplicate name without `(?J)` and pcre2h cannot read one with it (r148 GENFORM-8).
Run: python3 -I -B runs148.py  (prints every line; the model imports LINES)."""
import itertools, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402

def canon(v): return v is not None and v.isdigit() and (v == '0' or v[0] != '0')
def num(op, n): return lambda v: canon(v) and op(int(v), n)
LT5, GT4, GT6 = num(int.__lt__, 5), num(int.__gt__, 4), num(int.__gt__, 6)

def labels(c, names):
    p = c.span('p'); out = {}
    for n in names:
        sp = c.span(n)
        out[n] = c.get(n) if sp is not None and p is not None and sp[0] >= p[0] else None
    return out

def prog(pat, ops=(), negops=(), test=lambda L: True, names=('h',)):
    O = [P.Pcre(q, {}) for q in ops]; N = [P.Pcre(q, {}) for q in negops]
    def e(c):
        st = c.subject[c.start:c.pos]
        if not all(o.whole(st) for o in O): return False
        if any(n.whole(st) for n in N): return False
        return test(labels(c, names))
    return P.Pcre('(?<p>)' + pat + '(?C"e")', {'e': e})

def domain(pat, ops=(), negops=(), name='h', alpha='0123456789x,', n=3):
    seen = set()
    def t(L):
        if L[name] is not None: seen.add(L[name])
        return False
    rx = prog(pat, ops, negops, t, names=(name,))
    for k in range(n + 1):
        for s in itertools.product(alpha, repeat=k): rx.whole(''.join(s))
    return sorted(seen)

def opt(S, dom, name='h'):
    some = any(S(v) for v in dom)
    return lambda L: S(L[name]) if L[name] is not None else some

def modes(rx, whole, srch, fa):
    a = 'WHOLE ' + ', '.join('`%s` %s' % (w, 'HOLDS' if rx.whole(w) else 'FAILS') for w in whole)
    r = rx.search(srch)
    b = 'SEARCHED `%s` ' % srch + ('FAILS' if r is None else '`%s`@%d' % (srch[r[0]:r[1]], r[0]))
    c = 'FIND-ALL `%s` [' % fa + ', '.join('`%s`@%d' % (fa[i:j], i) for i, j, _ in rx.findall(fa)) + ']'
    return ' / '.join((a, b, c))

W3, S1, F1 = ['x', '3x', '7x'], '7x x', '7x 3x x'
D09 = domain(r'(?<h>\d)?x')
LINES = {}
# R1 / EXAMPLES-1 = GENFORM-4: the domain over the FINAL pattern (a second `&` pattern operand, a `~` operand)
D_and = domain(r'(?<h>\d)?x', ops=[r'(?:[5-9])?x'])
LINES['A second `&` operand'] = modes(prog(r'(?<h>\d)?x', ops=[r'(?:[5-9])?x'], test=opt(LT5, D_and)), W3, S1, F1)
LINES['ALT: the left operand alone'] = modes(prog(r'(?<h>\d)?x', ops=[r'(?:[5-9])?x'], test=opt(LT5, D09)), W3, S1, F1)
D_not = domain(r'(?<h>\d)?x', negops=[r'[0-4]x'])
LINES['A `~` operand'] = modes(prog(r'(?<h>\d)?x', negops=[r'[0-4]x'], test=opt(LT5, D_not)), W3, S1, F1)
LINES['ALT: `~` left alone'] = modes(prog(r'(?<h>\d)?x', negops=[r'[0-4]x'], test=opt(LT5, D09)), W3, S1, F1)
LINES['CONTROL: the plain spelling'] = modes(prog(r'(?:(?<h>[5-9]))?x', test=opt(LT5, domain(r'(?:(?<h>[5-9]))?x'))), W3, S1, F1)
# EXAMPLES-2: a condition does not narrow the domain
LINES['A narrowing written as a condition'] = modes(prog(r'(?<h>\d)?x', test=lambda L: opt(GT4, D09)(L) and opt(LT5, D09)(L)), W3, S1, F1)
LINES['ALT: plain condition (h: >4)'] = modes(prog(r'(?<h>\d)?x', test=lambda L: GT4(L['h']) and opt(LT5, D09)(L)), W3, S1, F1)
LINES['ALT: regex (?<h>[5-9])x'] = modes(prog(r'(?<h>[5-9])x', test=opt(LT5, domain(r'(?<h>[5-9])x'))), W3, S1, F1)
# GENFORM-1: the "0" identity on the narrowed pattern parts from `?:`
NARROW = r'(?:(?<h>\d)(?<=[5-9]))?x'
D_nar = domain(NARROW)
LINES['GENFORM-1 ?: narrowed'] = modes(prog(NARROW, test=opt(LT5, D_nar)), W3, S1, F1)
LINES['GENFORM-1 = "0" narrowed'] = modes(prog(NARROW, test=lambda L: LT5(L['h'] if L['h'] is not None else '0')), W3, S1, F1)
LINES['GENFORM-1 = "5" narrowed'] = modes(prog(NARROW, test=lambda L: LT5(L['h'] if L['h'] is not None else '5')), W3, S1, F1)
# GENFORM-8: a label at two depths, read after the loop (pcrec: the outer setting does not survive the loop)
TWO = r'(?<o>[0-4])(?:,(?<h>[5-9]))*'
D_two = domain(TWO, alpha='0123456789,', n=3)
LINES['A label at two depths'] = modes(prog(TWO, test=opt(LT5, D_two)), ['3', '3,7'], '3,7 4', '3 3,7')
D_union = sorted(set(D_two) | set(domain(TWO, name='o', alpha='0123456789,', n=3)))
LINES['ALT: two depths, every group'] = modes(prog(TWO, test=opt(LT5, D_union)), ['3', '3,7'], '3,7 4', '3 3,7')
# GENFORM-2: the `!` identity on a joint with SOME parts absent (a residual set over the present parts)
JP = r'(?<a>\d)?,(?<b>\d)?'
DA, DB = domain(JP, name='a'), domain(JP, name='b')
def joint_some(S):
    def t(L):
        av = [L['a']] if L['a'] is not None else DA
        bv = [L['b']] if L['b'] is not None else DB
        return any(S(x, y) for x in av for y in bv)
    return t
EQ53 = lambda x, y: (x, y) == ('5', '3')
JW = ['4,', ',9', '4,1', '5,', ',3', ',']
LINES['GENFORM-2 !((a, b) ?: ("5", "3"))'] = modes(prog(JP, test=lambda L: not joint_some(EQ53)(L), names=('a', 'b')), JW, '5, 4,', ',3 4, ,9')
LINES['GENFORM-2 ((a, b): ~("5", "3"))'] = modes(prog(JP, test=lambda L: L['a'] is not None and L['b'] is not None and not EQ53(L['a'], L['b']), names=('a', 'b')), JW, '5, 4,', ',3 4, ,9')
# GENFORM-7: `!` maps (some, D, S) to (every, D, ~S), on three domains
for nm, pat in (('0-9', r'(?<h>\d)?x'), ('5-9', NARROW), ('{}', r'(?:(?<h>\d)(?!))?x')):
    d = domain(pat)
    neg = prog(pat, test=lambda L, d=d: not opt(LT5, d)(L))
    every = prog(pat, test=lambda L, d=d: (not LT5(L['h'])) if L['h'] is not None else all(not LT5(v) for v in d))
    LINES['GENFORM-7 D %s !(h ?: <5)' % nm] = modes(neg, ['x', '3x', '7x'], S1, F1)
    LINES['GENFORM-7 D %s every' % nm] = modes(every, ['x', '3x', '7x'], S1, F1)
DOMAINS = {'0-9': D09, '& operand': D_and, '~ operand': D_not, 'narrowed': D_nar, 'two depths': D_two, 'two depths, every group': D_union}

if __name__ == '__main__':
    for k, v in DOMAINS.items(): print('domain %s: %s' % (k, v))
    for k, v in LINES.items(): print('%s: %s' % (k, v))
