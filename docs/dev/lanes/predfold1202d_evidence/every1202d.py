"""predfold1202d: `every`'s item form with `?:` (review r142 GENFORM-7's last bullet), run two independent ways.

REFERENCE: `every(@d, S)` by its definition (every SETTING of d in S; a pass that sets nothing is not judged), over
the paths of `(?:(?<d>\\d)?,)+` and its siblings enumerated in PCRE's order by hand in Python (greedy loop: one more
pass first; `(\\d)?` greedy: the digit first), the first path that holds reported.
SUBJECT: the item form `/(?:(?<d>\\d)?${(d ?: S)},)+/` run through libpcre2 (pcre2h), the condition a callout after
the optional group, d read through a per-pass marker group `p` (set in this pass only when its span starts at or
after the marker); absent: some member of d's DOMAIN in S (core/conditions/form/optional-entry, absent-domain (a)).
"""
import itertools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402

SHAPES = ((True, 1, ''), (True, 0, 'x'), (False, 0, 'x'), (False, 1, ''))   # (d optional, loop min, tail)
DOMAIN = [str(i) for i in range(10)]
SETS = (('"7"', lambda v: v == '7'), ('<5', lambda v: v.isdigit() and int(v) < 5), ('"x"', lambda v: v == 'x'))


def body_paths(s, i, opt):
    if i + 1 < len(s) and s[i].isdigit() and s[i + 1] == ',':
        yield i + 2, s[i]
    if opt and i < len(s) and s[i] == ',':
        yield i + 1, None


def paths(s, i, opt, mn, tail):
    def loop(i, sets, n):
        for j, v in body_paths(s, i, opt):
            yield from loop(j, sets + [v], n + 1)
        if n >= mn and s.startswith(tail, i):
            yield i + len(tail), sets
    yield from loop(i, [], 0)


def every_ref(s, shape, S):
    opt, mn, tail = shape
    ok = lambda sets: all(S(v) for v in sets if v is not None)
    whole = any(e == len(s) and ok(st) for e, st in paths(s, 0, opt, mn, tail))
    def first(pos):
        for st in range(pos, len(s) + 1):
            for e, sets in paths(s, st, opt, mn, tail):
                if ok(sets):
                    return st, e
        return None
    fa, pos = [], 0
    while pos <= len(s):
        r = first(pos)
        if r is None:
            break
        fa.append(r)
        pos = r[1] if r[1] > r[0] else r[1] + 1
    return whole, first(0), fa


def item_rx(shape, S, absent_D=DOMAIN):
    opt, mn, tail = shape
    pat = '(?:(?<p>)(?<d>\\d)%s(?C"e"),)%s%s' % ('?' if opt else '', '+' if mn else '*', tail)
    def t(c):
        sp, p = c.span('d'), c.span('p')
        if sp is not None and sp[0] >= p[0]:
            return S(c.get('d'))
        return any(S(v) for v in absent_D)
    return P.Pcre(pat, {'e': t})


def run(rx, s):
    r = rx.search(s)
    return rx.whole(s), (None if r is None else (r[0], r[1])), [(a, b) for a, b, _ in rx.findall(s)]


def pool(n=6, alpha='71,x'):
    return [''.join(t) for k in range(n + 1) for t in itertools.product(alpha, repeat=k)]


def modes_line(rx, whole, srch, fa):
    a = 'WHOLE ' + ', '.join('`%s` %s' % (w, 'HOLDS' if rx.whole(w) else 'FAILS') for w in whole)
    r = rx.search(srch)
    b = 'SEARCHED `%s` ' % srch + ('FAILS' if r is None else '`%s`@%d' % (srch[r[0]:r[1]], r[0]))
    c = 'FIND-ALL `%s` [' % fa + ', '.join('`%s`@%d' % (fa[i:j], i) for i, j, _ in rx.findall(fa)) + ']'
    return ' / '.join((a, b, c))


def ref_line(shape, S, whole, srch, fa):
    a = 'WHOLE ' + ', '.join('`%s` %s' % (w, 'HOLDS' if every_ref(w, shape, S)[0] else 'FAILS') for w in whole)
    r = every_ref(srch, shape, S)[1]
    b = 'SEARCHED `%s` ' % srch + ('FAILS' if r is None else '`%s`@%d' % (srch[r[0]:r[1]], r[0]))
    c = 'FIND-ALL `%s` [' % fa + ', '.join('`%s`@%d' % (fa[i:j], i) for i, j in every_ref(fa, shape, S)[2]) + ']'
    return ' / '.join((a, b, c))


SUBJ = (['7,7,', '7,,', '7,1,', ','], '1, 7,,', '7,, 7,1, 7,7,')   # the subjects of every's line "Every setting"
