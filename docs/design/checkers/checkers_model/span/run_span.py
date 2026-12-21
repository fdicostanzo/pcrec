"""run_span.py FAMILY [JOBS] -- the span model's three answers (spanmodel.py) over an enumerated family.

named  the programs the record names, with their ruled lines | core  HOST & [~]OPERAND, all pairs of small patterns
ctx    `&` inside a program: around it, in loops, chained, nested | anch  operands and hosts holding `^` / `$`
Prints cases, the mismatches of MACH and P2 against DEF, and the first witness of each. P2=0 skips libpcre2."""
import itertools, os, sys, multiprocessing as mp
import spanmodel as M
A, B, C, AB, ANY, E = ('c','a'), ('c','b'), ('c','c'), ('c','ab'), ('c','abc'), ('e',)
R = lambda x, lo=0, hi=None, g=True: ('rep', x, lo, hi, g)
cat = lambda *x: ('cat',) + x
alt = lambda *x: ('alt',) + x
AND = lambda h, *c: ('and', h, tuple(c))
IN = lambda c: (False, c)
OUT = lambda c: (True, c)
BOL, EOL = ('^',), ('$',)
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
def subjects(n, sig='ab'):
    return [''.join(t) for k in range(n + 1) for t in itertools.product(sig, repeat=k)]
SUBJ = subjects(4) + ['ababa', 'aabab', 'bbbaa', 'abc', 'cab', 'cabc', 'aabca', 'babab', 'aacab', 'abababab', 'caabb', 'abcab']
P2 = os.environ.get('P2', '1') == '1'
def one(P):
    r = [0, 0, 0, 0, None, None]          # cases, refused as mixed, machine wrong, libpcre2 differs, their witnesses
    try: ms = M.mach(P)
    except M.Mixed: r[1] = 1; return r
    for s in SUBJ:
        d = M.DEF(P, s); r[0] += 1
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
                ("/a*/ & ~/a/", AND(R(A), OUT(A)), "ab")]
        D7, D = ('c', '7'), ('c', '01237')
        rows += [("x${/a$/ & /a/}y", cat(('c', 'x'), AND(cat(A, EOL), IN(A)), ('c', 'y')), "xay"),
                 ("/\\d+/ & /^\\d$/", AND(R(D, 1), IN(cat(BOL, D, EOL))), "a12 1"),
                 ("/\\d+/ & /^\\d$/", AND(R(D, 1), IN(cat(BOL, D, EOL))), "12 3"),
                 ("/\\d+/ & ~/7\\d*/", AND(R(D, 1), OUT(cat(D7, R(D)))), "a7 12"),
                 ("/\\d+/ & ~/7\\d*/", AND(R(D, 1), OUT(cat(D7, R(D)))), "7 12 77 37")]
        M.SIGMA = "abxy01237 "
        for t, P, s in rows:
            d = M.DEF(P, s)
            print("%-30s on %-6s WHOLE %s SEARCHED %s FIND-ALL %s | machine %s | libpcre2 %s" %
                  (t, s, 'HOLDS' if d[0] else 'FAILS', d[1], d[2],
                   'same' if M.MACH(P, s) == d else 'DIFFERS', 'same' if M.P2(P, s) == d else 'DIFFERS'))
        sys.exit()
    ps = fam(name)
    with mp.Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as pool: res = pool.map(one, ps, chunksize=40)
    c, x, bm, bp = (sum(r[i] for r in res) for i in (0, 1, 2, 3))
    print("%s plant=%s programs=%d mixed-refused=%d cases=%d machine-wrong=%d libpcre2-differs=%s" %
          (name, M.PLANT or '-', len(ps), x, c, bm, bp if P2 else 'not run'))
    for i in (4, 5):
        w = min((r[i] for r in res if r[i]), key=lambda t: (len(t[1]), len(t[0])), default=None)
        if w: print("  first %s: %s on %r: definition %s, got %s" % (("machine" if i == 4 else "libpcre2",) + w))
