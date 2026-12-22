"""count_span.py -- states of `HOST & [~]OPERAND` machines in the model (search: built, minimized; operand DFA states).
The model's counts, never pcrec's: it folds bytes to the few classes each row names (SIGMA)."""
import spanmodel as M
from run_span import R, cat, alt, AND, IN, OUT
def lit(w): return cat(*[('c', ch) for ch in w]) if len(w) > 1 else ('c', w)
def row(t, sig, P):
    M.SIGMA = sig; M._cc.clear()
    ops = []
    def walk(a):
        if a[0] == 'and':
            for _, c in a[2]: ops.append(M.checker(M.resolve(c))[3])
        for x in a[1:]:
            if isinstance(x, tuple) and x and isinstance(x[0], str): walk(x)
    walk(P)
    m = M.Search(M.prep(P)).explore(); v = M.Mach(M.prep(P), 'reverse').explore()
    host = M.Search(M.prep(P[1])).explore() if P[0] == 'and' else None
    f = lambda e: 'past 4000' if e is None else '%d/%d' % e
    print('%-52s operands %-10s host %-8s search %-10s reverse %s' % (t, ','.join(map(str, ops)), f(host) if host else '-', f(m), f(v)))
if __name__ == '__main__':
    print('counts are built/minimized')
    D, L, AN = ('c', '0127'), ('c', 'ab'), ('c', '0127ab,')
    d1 = R(D, 1); w = R(L, 1); S = '0127ab,'
    row(r'/\d+/ & ~/7\d*/', S, AND(d1, OUT(cat(('c', '7'), R(D)))))
    row(r'/\d+/ & /[1-9]\d{0,2}/ (1..999)', S, AND(d1, IN(cat(('c', '127'), R(D, 0, 2)))))
    row(r'/\d+/ & /1?\d?\d|2[01]\d|22[01]/ (0..221)', S,
        AND(d1, IN(alt(cat(R(('c', '1'), 0, 1), R(D, 0, 1), D), cat(('c', '2'), ('c', '01'), D), cat(lit('22'), ('c', '01'))))))
    row('/[a-z]+/ & /b.*/ & ~/.*ab/', S, AND(w, IN(cat(('c', 'b'), R(AN))), OUT(cat(R(AN), lit('ab')))))
    row('/(?:[a-z]+,)+/ & /a[a-z,]*/', S, AND(R(cat(w, ('c', ',')), 1), IN(cat(('c', 'a'), R(('c', 'ab,'))))))
    x = AND(w, OUT(lit('ab')))
    row('(?:${/[a-z]+/ & ~/ab/},)+', S, R(cat(x, ('c', ',')), 1))
    print()
    for n in (2, 4, 6, 8):
        row('/[ab]+/ & /[ab]*a[ab]{%d}/' % n, 'ab', AND(R(L, 1), IN(cat(R(L), ('c', 'a'), R(L, n, n)))))
    for n in (2, 4, 6, 8):
        row('/[ab]{%d,}/ & ~/a{%d}/' % (n, n), 'ab', AND(R(L, n), OUT(R(('c', 'a'), n, n))))
    for n in (2, 4, 8, 16):
        row('/.*/ & /a.{%d}/' % n, 'ab', AND(R(L), IN(cat(('c', 'a'), R(L, n, n)))))
    for k in (1, 2, 3, 4):
        ps = [2, 3, 5, 7][:k]
        row('/a+/ & ' + ' & '.join('/(?:a{%d})*/' % p for p in ps), 'ab', AND(R(('c', 'a'), 1), *[IN(R(R(('c', 'a'), p, p))) for p in ps]))
