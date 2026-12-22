r"""run_span.py FAMILY [JOBS] -- the span model's three answers (spanmodel.py) over an enumerated family.

named  the programs the record names, with their ruled lines | core  HOST & [~]OPERAND, all pairs of small patterns
ctx    `&` inside a program: around it, in loops, chained, nested | anch  operands and hosts holding `^` / `$`
loop   loops whose body can be empty, counted ones included, in hosts, operands and around the `&` (r266 F16)
nest   an `&` inside an operand (r266 F8) | nl  `$` and `\z` in operands over subjects holding newlines (r266 F1)
flat   `A & (B & [~]C)` against `A & B & [~]C`, by the definition (r270 G11)
call   subroutine calls in and into operands (r270 G1) | split  an outer `^` beside operands holding `^` (r270 G2)
pins   built/minimized states of the pinned programs (r266 F17; from the round's READY critic)
Prints cases, the mismatches of MACH and P2 against DEF, and the first witness of each. P2=0 skips libpcre2.
JOBS=1 is the serial control. Programs the anchor rule refuses are counted, by reason, and not run."""
import itertools, os, sys, multiprocessing as mp
import spanmodel as M
A, B, C, AB, ANY, E = ('c','a'), ('c','b'), ('c','c'), ('c','ab'), ('c','abc'), ('e',)
R = lambda x, lo=0, hi=None, g=True: ('rep', x, lo, hi, g)
cat = lambda *x: ('cat',) + x
alt = lambda *x: ('alt',) + x
AND = lambda h, *c: ('and', h, tuple(c))
IN = lambda c: (False, c)
OUT = lambda c: (True, c)
BOL, EOL, END, NL = ('^',), ('$',), ('z',), ('c', '\n')
def small():
    at = [A, B, AB, ANY]
    q = [(0,None,True),(1,None,True),(0,1,True),(0,None,False),(1,None,False),(0,1,False),(2,2,True),(1,2,False)]
    l1 = at + [E]
    l2 = [('rep', x) + y for x in (A, AB, ANY) for y in q] + [cat(x, y) for x in (A, AB, ANY) for y in (B, AB, ANY)] \
        + [alt(A, cat(A, B)), alt(cat(A, B), A), alt(E, A), alt(A, E), alt(A, B)]
    l3 = [cat(R(AB), B), cat(A, R(ANY)), cat(R(ANY, g=False), B), R(alt(A, cat(A, B))), R(alt(cat(A, B), A), 1),
          R(cat(A, B)), R(alt(A, E)), R(alt(E, A)), R(cat(R(A), R(B)), 1), cat(alt(A, cat(A, B)), alt(B, cat(B, A))),
          R(cat(AB, AB)), cat(R(ANY), A, R(ANY)), R(alt(A, cat(A, B)), 0, None, False), R(R(A, 0, 1), 0, 2, False),
          cat(R(ANY), A, ANY, ANY)]
    return l1 + l2 + l3
def fam(name):
    s = small()
    if name == 'core':
        return [AND(h, (n, c)) for h in s for c in s for n in (False, True)]
    if name == 'ctx':
        hs = [R(AB, 1), R(AB, 1, None, False), alt(A, cat(A, B)), alt(cat(A, B), A), R(ANY), R(A, 0, 1), R(alt(A, E)), cat(A, R(ANY))]
        cs = [cat(A, R(ANY)), R(cat(AB, AB)), alt(A, cat(A, B)), R(A), cat(R(ANY), B)]
        out = []
        for h, c, n in itertools.product(hs, cs, (False, True)):
            x = AND(h, (n, c))
            out += [cat(B, x, A), cat(x, R(ANY, 0, 1)), cat(R(A), x), alt(x, B), alt(C, x), alt(cat(A, A), x), R(x, 1), R(x),
                    R(x, 1, None, False), R(x, 0, 2), R(cat(x, C), 1), cat(x, x)]
            for c2 in cs[:3]:
                out += [AND(h, (n, c), (not n, c2)), AND(h, (n, c), (n, c2)), AND(cat(x, R(B)), IN(c2)), AND(R(x, 1), OUT(c2))]
        return out
    if name == 'anch':
        an = [cat(BOL, A), cat(A, EOL), cat(BOL, ANY, EOL), alt(cat(BOL, A), B), alt(cat(A, EOL), cat(A, B)), cat(A, BOL, B),
              cat(BOL, R(A), EOL), cat(alt(A, E), BOL, B), R(alt(cat(BOL, A), B), 1), R(alt(A, cat(B, EOL)), 1), cat(R(AB), EOL),
              alt(BOL, A), alt(A, EOL), cat(alt(BOL, A), B), cat(B, R(cat(BOL, A), 0, 1)), cat(BOL, BOL, AB), R(cat(BOL, A), 0, 1),
              cat(A, R(cat(B, EOL), 0, 1)), cat(EOL, A), cat(R(BOL), A)]
        pl = [R(ANY, 1), R(ANY), cat(A, R(ANY)), ANY, alt(A, cat(A, B)), R(AB, 1, None, False)]
        ps = [AND(h, (n, c)) for h, c in [(x, y) for x in an for y in pl + an] + [(y, x) for x in an for y in pl] for n in (False, True)]
        return ps + [R(p, 1) for p in ps] + [cat(C, p) for p in ps] + [R(cat(p, B), 1) for p in ps]
    if name == 'loop':
        bodies = [alt(R(A), B), alt(E, A), alt(A, E), R(A, 0, 1), R(A, 0, 1, False), cat(R(A, 0, 1), R(B, 0, 1)), alt(E, B), alt(R(A, 0, None, False), B),
                  cat(R(A, 0, 1), alt(E, B))]
        cnt = [(0, 2), (1, 2), (2, 3), (0, 3), (2, 2), (0, 1), (0, None), (1, None), (2, None)]
        ops = [OUT(E), OUT(A), IN(R(AB, 1)), OUT(cat(A, B)), OUT(B), IN(R(cat(AB, AB))), OUT(cat(A, A))]
        out = []
        for b, (lo, hi), g in itertools.product(bodies, cnt, (True, False)):
            l = R(b, lo, hi, g)
            for o in ops: out += [AND(l, o), R(AND(b, o), lo, hi, g), cat(AND(l, o), B)]
            out += [AND(R(AB, 1), IN(l)), AND(R(AB), OUT(l)), AND(R(AB, 1, None, False), IN(l))]
        return out
    if name == 'nest':
        hs = [R(AB, 1), R(AB, 1, None, False), alt(A, cat(A, B)), R(A), R(alt(A, E))]
        cs = [R(A, 1), A, cat(A, R(ANY)), R(cat(AB, AB)), cat(R(ANY), B)]
        inner = [AND(h, (n, c)) for h in (R(A, 1), R(AB), cat(A, R(AB)), alt(E, cat(A, B))) for c in cs for n in (False, True)]
        out = []
        for h, i, n in itertools.product(hs, inner, (False, True)):
            x = AND(h, (n, i)); out += [x, cat(x, B), R(x, 1), AND(h, (n, i), IN(cs[2])), AND(h, (n, cat(R(B, 0, 1), i)))]
        return out
    if name == 'call':
        # the operand holds the group and its call, or the call alone (its group stands outside: a DEFINE)
        CAP = lambda x: ('cap', 1, x)
        CALL = lambda x: ('call', 1, x)
        gs = [cat(BOL, A), cat(A, EOL), alt(cat(BOL, A), B), alt(A, cat(B, EOL)), A, R(AB, 1), alt(A, cat(A, B)), cat(BOL, AB), cat(AB, END)]
        out = []
        for g in gs:
            here = [cat(CAP(g), CALL(g)), cat(CALL(g), CAP(g)), cat(CAP(g), R(CALL(g))), cat(CAP(g), R(AB), R(CALL(g), 0, 1)), cat(R(CAP(g), 0, 1), CALL(g), B)]
            for p in here + [cat(CALL(g), R(AB)), cat(R(AB), CALL(g))]:
                for o in (R(ANY, 1), cat(ANY, ANY), cat(A, R(ANY)), cat(R(ANY), B)):
                    for n in (False, True):
                        for P in (AND(p, (n, o)), AND(o, (n, p))): out += [P, R(P, 1), cat(P, B), alt(C, P)]
        for h, o in ((R(AB, 1), cat(A, R(ANY))), (alt(A, cat(A, B)), R(A)), (cat(BOL, R(AB, 1)), cat(R(ANY), B, EOL))):   # the callee holds the `&`
            for n in (False, True):
                x = AND(h, (n, o)); out += [cat(CAP(x), C, CALL(x)), cat(CAP(x), CALL(x)), alt(cat(CALL(x), C), CAP(x))]
        return out
    if name == 'split':
        an = [cat(BOL, A), cat(BOL, R(AB, 1)), alt(cat(BOL, A), B), cat(A, EOL), R(AB, 1), cat(BOL, ANY, EOL)]
        fl = [C, A, cat(A, B), R(AB), E]
        xs = [AND(h, (n, c)) for h, c in itertools.product(an, an + [ANY]) for n in (False, True)]
        return [alt(cat(BOL, f), cat(x, t)) for f in fl for x in xs for t in (E, B)] + [alt(cat(x, B), cat(BOL, f)) for f in fl for x in xs] + \
               [cat(alt(BOL, C), x) for x in xs] + [cat(BOL, x, R(ANY)) for x in xs]
    if name == 'nl':
        AN, X = ('c', 'a\n'), ('c', 'ab\n')
        hs = [R(X, 1), R(X), R(AN, 1, None, False), cat(A, R(NL, 0, 1)), cat(A, NL), alt(A, cat(A, NL)), cat(A, EOL), cat(A, END), cat(A, EOL, NL), R(cat(A, EOL), 1)]
        cs = [cat(A, EOL), cat(A, EOL, NL), cat(A, END), cat(A, END, NL), cat(R(X), EOL), cat(BOL, R(AB), EOL), cat(A, EOL, B), cat(alt(A, B), EOL, R(NL, 0, 1)),
              alt(cat(A, EOL), B), cat(R(AN), NL, EOL), cat(EOL, NL), cat(R(A), END), cat(A, EOL, AB), R(cat(A, EOL)), cat(A, ('c', 'b\n'), EOL), X]
        ps = [AND(h, (n, c)) for h in hs for c in cs for n in (False, True)]
        return ps + [R(p, 1) for p in ps] + [cat(p, NL) for p in ps] + [cat(B, p, R(X, 0, 1)) for p in ps]
def subjects(n, sig='ab'):
    return [''.join(t) for k in range(n + 1) for t in itertools.product(sig, repeat=k)]
SUBJ = subjects(4) + ['ababa', 'aabab', 'bbbaa', 'abc', 'cab', 'cabc', 'aabca', 'babab', 'aacab', 'abababab', 'caabb', 'abcab']
def setup(name):
    # called in every worker too: a pool that does not fork (python 3.14's default) starts each worker on a fresh module
    global SUBJ
    if name == 'nl': M.SIGMA = 'ab\n'; SUBJ = subjects(4, 'a\nb')
P2 = os.environ.get('P2', '1') == '1'
def one(P):
    r = [0, 0, 0, 0, None, None, 0]       # cases, refused (an anchor on some paths), machine wrong, libpcre2 differs, their witnesses, matching
    try: ms = M.mach(P)
    except M.Mixed: r[1] = 1; return r
    for s in SUBJ:
        d = M.DEF(P, s); r[0] += 1; r[6] += d[1] is not None
        m = M.MACH(P, s, ms)
        if m != d: r[2] += 1; r[4] = r[4] or (M.txt(P), s, d, m)
        if P2:
            p = M.P2(P, s)
            if p != d: r[3] += 1; r[5] = r[5] or (M.txt(P), s, d, p)
    return r
if __name__ == '__main__':
    name = sys.argv[1]
    if name == 'named':
        rows = [("/^a|b/ & /./", AND(alt(cat(BOL, A), B), IN(ANY)), "b"),
                ("(?:${/^a/ & /./})+", R(AND(cat(BOL, A), IN(ANY)), 1), "aa"),
                ("(?:${/^a|b/ & /./}b)+ & /.+/", AND(R(cat(AND(alt(cat(BOL, A), B), IN(ANY)), B), 1), IN(R(ANY, 1))), "abab"),
                ("/.+/ & /a.*/", AND(R(ANY, 1), IN(cat(A, R(ANY)))), "bab"),
                ("/[ab]+/ & ~/a.*/", AND(R(AB, 1), OUT(cat(A, R(ANY)))), "abb"),
                ("/a|ab|abb/ & ~/a/", AND(alt(A, cat(A, B), cat(A, B, B)), OUT(A)), "abb"),
                ("/a+/ & /(?:aa)*/", AND(R(A, 1), IN(R(cat(A, A)))), "aaaaa"),
                ("/a+?/ & /(?:aa)*/", AND(R(A, 1, None, False), IN(R(cat(A, A)))), "aaaaa"),
                ("/a*/ & ~/a/", AND(R(A), OUT(A)), "ab"),
                ("/(?:a*|b){0,2}/ & ~//", AND(R(alt(R(A), B), 0, 2), OUT(E)), "ba"),
                ("/[ab]+/ & (/a+/ & ~/a/)", AND(R(AB, 1), IN(AND(R(A, 1), OUT(A)))), "aa"),
                ("/a+/ & ~(/a+/ & /aa/)", AND(R(A, 1), OUT(AND(R(A, 1), IN(cat(A, A))))), "aa"),
                ("/.*/ & /b.*/", AND(R(ANY), IN(cat(B, R(ANY)))), "ab")]
        D7, D = ('c', '7'), ('c', '01237')
        rows += [("x${/a$/ & /a/}y", cat(('c', 'x'), AND(cat(A, EOL), IN(A)), ('c', 'y')), "xay"),
                 ("/\\d+/ & /^\\d$/", AND(R(D, 1), IN(cat(BOL, D, EOL))), "a12 1"),
                 ("/\\d+/ & /^\\d$/", AND(R(D, 1), IN(cat(BOL, D, EOL))), "12 3"),
                 ("/\\d+/ & ~/7\\d*/", AND(R(D, 1), OUT(cat(D7, R(D)))), "a7 12"),
                 ("/\\d+/ & ~/7\\d*/", AND(R(D, 1), OUT(cat(D7, R(D)))), "7 12 77 37")]
        G = cat(BOL, A); D, X = R(A, 1), ('c', 'x'); N3 = ('c', 'abx\n')
        rows += [("/(^a)(?1)/ & /../", AND(cat(('cap', 1, G), ('call', 1, G)), IN(cat(ANY, ANY))), "aa"),
                 ("/../ & /(^a)(?1)/", AND(cat(ANY, ANY), IN(cat(('cap', 1, G), ('call', 1, G)))), "aa"),
                 ("(DEFINE)(a+) /(?1)b/ & /a.*/", AND(cat(('call', 1, D), B), IN(cat(A, R(ANY)))), "xaab"),
                 ("^x|${/^a/ & /./}b", alt(cat(BOL, X), cat(AND(cat(BOL, A), IN(ANY)), B)), "cab")]
        rows += [("/a$\\n/ & /(?s:.)+/", AND(cat(A, EOL, NL), IN(R(N3, 1))), "a\n"), ("/a$\\n?/ & /(?s:.)+/", AND(cat(A, EOL, R(NL, 0, 1)), IN(R(N3, 1))), "a\n"),
                 ("/(?s:.)+/ & /a$\\n/", AND(R(N3, 1), IN(cat(A, EOL, NL))), "a\n"), ("/a\\z\\n/ & /(?s:.)+/", AND(cat(A, END, NL), IN(R(N3, 1))), "a\n")]
        F, W = cat(('c', 'f'), ('c', 'o'), ('c', 'o')), ('c', 'fobar')
        rows += [("bare ~foo, longest first", AND(R(W), OUT(F)), "foobar"), ("bare ~foo, longest first", AND(R(W), OUT(F)), "foo"),
                 ("bare ~foo, shortest first", AND(R(W, 0, None, False), OUT(F)), "foobar")]
        M.SIGMA = "abcforxy01237 \n"
        for t, P, s in rows:
            d = M.DEF(P, s)
            print("%-30s on %-7r WHOLE %s SEARCHED %s FIND-ALL %s | machine %s | libpcre2 %s" %
                  (t, s, 'HOLDS' if d[0] else 'FAILS', d[1], d[2],
                   'same' if M.MACH(P, s) == d else 'DIFFERS', 'same' if M.P2(P, s) == d else 'DIFFERS'))
        sys.exit()
    if name == 'flat':
        s_ = small()[:20] + [R(A, 1), cat(A, R(ANY)), R(cat(AB, AB))]; n = bad = 0
        for h, b, c, neg in itertools.product((R(AB, 1), R(AB, 1, None, False), alt(A, cat(A, B)), R(ANY)), s_, s_[::2], (False, True)):
            p, q = AND(h, IN(AND(b, (neg, c)))), AND(h, IN(b), (neg, c))
            for s in subjects(4): n += 1; bad += M.DEF(p, s) != M.DEF(q, s)
        print('flat cases=%d differ=%d' % (n, bad)); sys.exit(bad != 0)
    if name == 'pins':
        for t, P in [('/^a|b/ & /./', AND(alt(cat(BOL, A), B), IN(ANY))), ('/a+/ & /(?:aa)*/', AND(R(A, 1), IN(R(cat(A, A))))), ('/a+/ & ~/a/', AND(R(A, 1), OUT(A))),
                     ('/${/a+/ & /(?:aa)*/}b/', cat(AND(R(A, 1), IN(R(cat(A, A)))), B)), ('/${/a+/ & ~/a/}b/', cat(AND(R(A, 1), OUT(A)), B))]:
            Q = M.prep(P); f = lambda m: '%d/%d' % m.explore()
            print('%-9s %-26s search %-5s match-here %-5s reverse %s' % (M.PLANT or '-', t, f(M.Search(Q)), f(M.Mach(Q, 'here')), f(M.Mach(Q, 'reverse'))))
        sys.exit()
    ps = fam(name)
    with mp.Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 6, setup, (name,)) as pool: res = pool.map(one, ps, chunksize=40)
    c, x, bm, bp, pos = (sum(r[i] for r in res) for i in (0, 1, 2, 3, 6))
    print("%s plant=%s programs=%d mixed-refused=%d cases=%d matching=%d machine-wrong=%d libpcre2-differs=%s" %
          (name, M.PLANT or '-', len(ps), x, c, pos, bm, bp if P2 else 'not run'))
    for i in (4, 5):
        w = min((r[i] for r in res if r[i]), key=lambda t: (len(t[1]), len(t[0])), default=None)
        if w: print("  first %s: %s on %r: definition %s, got %s" % (("machine" if i == 4 else "libpcre2",) + w))
