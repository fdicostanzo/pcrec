r"""tests/bool_ops/span_answers.py FAMILY PART PARTS [STRIDE] -- [CHECKERS] U7c, U7d: the reference answers span_check.c
compares pcrec's machines with, and emit_check.c the emitted C, for part PART of PARTS of one family of `A & B` programs (every STRIDE-th program).

Two arms answer every program, and they must agree or this exits 1: libpcre2, with each filter run by a callout on the
captured text (it does not judge an anchor inside a LEFT OPERAND by itself: the model resolves those first), and the
Python definition, which does. Both are docs/design/checkers/checkers_model/span/spanmodel.py's; this file adds what
that model leaves out, as three node kinds: ('look', text, python) a zero-width piece beside the span, asked of
libpcre2 as written and of Python's `re` at that position; ('G',) `\G`; and UTF-8 letters. Exit 77: no libpcre2.

Families: the model's core ctx anch loop nl split, and
  utf8   ctx and core with a, b, c as letters of two, three and one bytes | outer  `^` `\G` before the span, `$` `\z` after
  look   lookarounds and `\b` beside it, and in a loop with it          | alts   alternations around and as left operand
  chain  the nested forms that flatten to one filter list
Two families give each program its own subjects, and never leave one out (PART, PARTS and STRIDE do not apply):
  route  a program for every way the emitted C searches, and for each retry of the size ladder
  census the 23 working programs of census_programs.tsv; the answer must be the one the predicate documents print
Output: `U subject` lines, then per program `P enc pattern R|-` and, unless refused (R: an anchor on some paths only),
one answer per subject: WHOLE:SEARCHED:FIND-ALL, `-` for no match."""
import itertools, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../docs/design/checkers/checkers_model/span'))
sys.dont_write_bytecode = True
import spanmodel as M
import run_span as F
from run_span import A, B, C, AB, ANY, E, R, cat, alt, AND, IN, OUT, BOL, EOL, END

look = lambda t, py=None: ('look', t, py or t.replace(r'\z', r'\Z'))      # py: Python's spelling of it
G = ('G',)

# ---- the added node kinds, in the model's own functions (each recurses through its module's name) ----
gpos = [None]                              # where the running search began: `\G`
def wrap(name, f):
    old = getattr(M, name)
    setattr(M, name, lambda a, *r, **k: f(old, a, *r, **k))
def ends(old, a, s, i, lo):
    if a[0] == 'look': return iter([(i, None)] if re.compile(a[2]).match(s, i) else [])
    if a[0] == 'G': return iter([(i, None)] if i == gpos[0] else [])
    return old(a, s, i, lo)
wrap('ends', ends)
wrap('txt', lambda old, a, *r: a[1] if a[0] == 'look' else r'\G' if a[0] == 'G' else old(a, *r))
wrap('bits', lambda old, a: M.E_ if a[0] in ('look', 'G') else old(a))
wrap('resolve', lambda old, a, *r: a if a[0] in ('look', 'G') else old(a, *r))
def d_search(old, a, s, frm):
    gpos[0] = frm
    try: return old(a, s, frm)
    finally: gpos[0] = None
wrap('d_search', d_search)
def d_first(old, a, s, i, *r):
    if gpos[0] is not None: return old(a, s, i, *r)
    gpos[0] = i
    try: return old(a, s, i, *r)
    finally: gpos[0] = None
wrap('d_first', d_first)

# ---- the package's spelling of a program (docs/spec/pattern_language.md 7.13) ----
def pkg(a):
    k = a[0]
    one = lambda x: '(?:%s)' % pkg(x) if x[0] == 'alt' else pkg(x)
    if k == 'c': return (a[1] if len(a[1]) == 1 else '[%s]' % a[1]).replace('\n', r'\n')
    if k == 'cat': return ''.join(one(x) for x in a[1:])
    if k == 'alt': return '|'.join(pkg(x) for x in a[1:])
    if k == 'rep': return M.txt(('rep', ('c', 'Q')) + a[2:]).replace('Q', pkg(a[1]), 1)
    if k == 'and': return '(?:%s%s)' % (one(a[1]), ''.join('&%s%s' % ('~' if n else '', one(c)) for n, c in a[2]))
    return M.txt(a)

# ---- the added families ----
def hosts(): return [R(AB, 1), R(AB, 1, None, False), alt(A, cat(A, B)), R(A), cat(A, R(ANY)), R(alt(A, E))]
def filters(): return [cat(A, R(ANY)), R(cat(AB, AB)), alt(A, cat(A, B)), cat(R(ANY), B)]
def spans(): return [AND(h, (n, c)) for h in hosts() for c in filters() for n in (False, True)]
UTF = {'a': 'é', 'b': '€', 'c': 'c'}
def letters(a):
    if a[0] == 'c': return ('c', ''.join(UTF[x] for x in a[1]))
    return tuple(letters(x) if isinstance(x, tuple) and x and isinstance(x[0], str) else
                 tuple((n, letters(c)) for n, c in x) if isinstance(x, tuple) else x for x in a)
def outer():
    H, D, Z = look('^'), look('$'), look(r'\z')
    out = []
    for x in spans():
        out += [cat(H, x), cat(G, x), cat(x, D), cat(x, Z), cat(H, x, D), cat(G, x, Z), alt(cat(H, x), C), alt(cat(G, x), cat(x, B)),
                cat(alt(H, C), x), cat(x, alt(D, B)), cat(H, x, R(ANY, 0, 1), Z), R(cat(x, alt(Z, C)), 1), cat(x, x, D), alt(cat(H, C), cat(x, D))]
    return out
def looks():
    before = [r'(?<=a)', r'(?<!a)', r'(?<=ab)', r'(?<!ab)', r'\b']
    after = [r'(?=b)', r'(?!b)', r'(?=bc)', r'(?!bc)', r'(?=c|ab)', r'\b', r'(?=[ab]c?b)']
    # one letter a pass, so no longer pass hides a lost verdict: a lookahead is pending when the loop comes round to START
    one = [AND(AB, IN(R(AB, 1))), AND(AB, OUT(cat(A, B))), AND(AB, IN(ANY), OUT(cat(A, B)))]
    out = [R(cat(x, look(t)), 1) for x in one for t in (r'(?!ba)', r'(?!bb)', r'(?=[ab]b|bc)')]
    out += [R(cat(look(t), x), 1) for x in one for t in (r'(?<!ab)', r'(?<=ab|bb|ca)')]
    for x in spans():
        out += [cat(look(t), x) for t in before] + [cat(look(r'(?<=a|bc)', r'(?:(?<=a)|(?<=bc))'), x)] + [cat(x, look(t)) for t in after]
        out += [cat(look(r'(?<=ab)'), x, look(r'(?=ba)')), R(cat(look(r'(?<!ab)'), x), 1), R(cat(x, look(r'(?!ba)')), 1), cat(look(r'(?=abc)'), x),
                cat(x, look(r'(?<=ab)')), alt(cat(x, look(r'(?=bc)')), cat(A, x)), cat(x, look(r'(?!ab)'), x)]
    return out
def alts():
    ps = [alt(A, B, C), alt(cat(A, B), cat(A, C), A), alt(cat(A, B, C), cat(A, B, B), A), alt(A, cat(A, B), cat(A, B, C)), alt(B, cat(B, A), R(A, 1)),
          alt(cat(A, B), cat(B, B), cat(C, B)), alt(E, A, cat(A, A)), alt(cat(A, R(B)), cat(A, R(C)))]
    fs = [ANY, cat(ANY, ANY), A, cat(A, R(ANY)), cat(R(ANY), B), alt(cat(A, B), cat(A, C)), E]
    out = []
    for p, f, n in itertools.product(ps, fs, (False, True)):
        x = AND(p, (n, f))
        out += [x, R(x, 1), cat(x, B), alt(x, A), alt(cat(A, B), x), alt(A, x, C), alt(cat(A, x), cat(A, C), A), alt(x, AND(p, (not n, f)))]
        out += [alt(*[AND(q, (n, f)) for q in p[1:]]), alt(*[cat(AND(q, (n, f)), C) for q in p[1:]])]
    return out
def chain():
    out = []
    for h, b, c, n in itertools.product(hosts(), filters(), filters(), (False, True)):
        out += [AND(h, IN(AND(b, (n, c)))), AND(AND(h, (n, b)), OUT(c)), cat(AND(AND(h, IN(b)), (n, c)), B), AND(AND(h, (n, b)), IN(AND(c, OUT(b))))]
    return out
def family(name):
    """(encoding, programs, subjects)"""
    if name == 'utf8':
        ps = [letters(p) for p in F.fam('ctx') + F.fam('core')[::7]]
        return 'utf8', ps, [''.join(UTF[c] for c in s) for s in F.subjects(4)[::2] + ['ababa', 'aabab', 'abc', 'cabc', 'aacab']]
    if name in ('outer', 'look', 'alts', 'chain'):
        ps = {'outer': outer, 'look': looks, 'alts': alts, 'chain': chain}[name]()
        ss = F.subjects(3) + ['ababa', 'abab', 'aabb', 'abc', 'abcab', 'cabc', 'aabca', 'babc', 'aacab', 'ababbc', 'bcab', 'cabba']
        return 'byte', ps, ss + (['a\n', 'ab\n', 'ab\na', '\n', 'a\nb\n'] if name in ('outer', 'look') else [])
    F.setup(name)
    return 'byte', F.fam(name), F.SUBJ

# ---- libpcre2's offsets are bytes, and its find-all steps over whole characters ----
def findall_bytes(s, search, retry):
    b = s.encode(); out = []; p = 0
    while p <= len(b):
        m = search(p)
        if m is None: break
        out.append(m); p = m[1]
        while m is not None and m[0] == m[1]:
            e = retry(p)
            if e is not None: m = (p, e); out.append(m); p = e
            else:
                p += 1
                while p < len(b) and b[p] & 0xC0 == 0x80: p += 1
                m = None
    return out
def in_bytes(d, s):
    at = [len(s[:i].encode()) for i in range(len(s) + 1)]
    f = lambda m: m and (at[m[0]], at[m[1]])
    return d[0], f(d[1]), [f(m) for m in d[2]]

# ---- the families whose programs bring their own subjects: (text, encoding word, tree, subjects, printed match or '-') ----
def beside(a):
    """The anchors outside every span, which the model leaves to its caller, as this file's zero-width pieces."""
    if a[0] in ('^', '$', 'z'): return look({'z': r'\z'}.get(a[0], a[0]))
    return a if a[0] == 'and' else tuple(beside(x) if isinstance(x, tuple) else x for x in a)
def route():
    import cells
    words = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight']
    text = ' '.join(words)
    t = lambda p, *ss: (p, 'byte', beside(cells.parse(p, False, True)), list(ss), '-')
    ab = ['', 'a', 'ab', 'ba', 'bba', 'aab', 'c', 'cba', 'caba', 'abcba', 'ab ba']
    mail = ['x@y', 'x@bar', 'x@bra ab@c', 'far@far', '@a', 'a@', 'a b@car c@cat', 'aa@@bb']
    return [
        t(r'(?:[ab]+&~.*ab.*)$', *ab), t(r'(?:[ab]+&~.*ab.*)\z', *ab), t(r'[ab]+(?:c&.)$', *ab, 'abc', 'cabc'),
        t(r'\w+@(?:\w+&~.*ar.*)', *mail), t(r'\w+@(?:\w+&.*ar.*)', *mail),
        t(r'^c|(?:[ab]+&~.*ab.*)$', *ab), t(r'^(?:[ab]+&~.*ab.*)', *ab), t(r'^(?:(?:[ab]+&~.*ab.*))$|c', *ab),
        t(r'.+&..', *ab), t(r'.*&..', *ab), t(r'.*&.*a.*', *ab), t(r'a*&~aa', *ab, 'aaaa'), t(r'a*&~(?:)', *ab), t(r'(?:a*&~a)(?:b*&~b)', *ab, 'aabb'),
        # dropped the match-here machine; then the premultiplied table too
        t('@(?:[a-z0-9 ]*&%s)' % '&'.join('.*%s.*' % w for w in ('alpha', 'bravo', 'charlie', 'delta', 'echo', 'foxtrot', 'golf')),
          '@golf foxtrot echo delta charlie bravo alpha', 'x @alpha bravo charlie delta echo foxtrot gol', '@@alphabravocharliedeltaechofoxtrotgolf!'),
        t('@(?:[a-z0-9 ]*&%s)' % '&'.join('.*%s.*' % w for w in words), 'x@' + text, '@' + text[1:], '@@' + text + ' @' + text + '.', '@' + text[::-1]),
        # a lookbehind beside an `&` past the lookaround DFA's cells budget (16,384)
        ('(?<=ab{120})(?:b*&~bb)', 'byte', cat(look('(?<=ab{120})'), AND(R(B), OUT(cat(B, B)))), ['a' + 'b' * n + t for n in (119, 120, 121, 122, 124) for t in ('', 'a')], '-'),
        # an option inside a filter ends with the group, so it covers what stands after the next `|` [H3]
        ('a&(?i)b|c', 'byte', alt(AND(A, IN(('c', 'bB'))), ('c', 'cC')), ['C', 'c', 'a', 'B', 'xC'], '-'),
    ]
def census():
    import cells
    out = []
    for l in open(os.path.join(os.path.dirname(cells.__file__), 'census_programs.tsv'), encoding='utf-8'):
        if l.startswith('#'): continue
        src, prog, where, verdict, row, pat, opt, subj, want = l.rstrip('\n').split('\t')
        if verdict != 'works': continue
        def fold(a):
            if a[0] == 'c': return ('c', ''.join(sorted({y for x in a[1] for y in ((x.lower(), x.upper()) if x < '\x80' else x)})))
            return tuple(fold(x) if isinstance(x, tuple) else x for x in a)
        P = cells.parse(pat, False, True)
        some = ['12 7 a', 'ab Ab aB', 'bx', '07 1', 'abc']
        out.append((pat, 'byte,i' if opt == 'i' else 'byte', fold(P) if opt == 'i' else P, some if subj == '-' else [subj] + some, want))
    return out
def by_program(name):
    import cells
    out = []
    for pat, enc, P, ss, want in {'route': route, 'census': census}[name]():
        M.SIGMA = ''.join(sorted({c for s in ss for c in s})); M._cc.clear(); M.P2.__defaults__[0].clear()
        P = cells.clip(P)
        out += ['U\t' + s.replace('\n', r'\n') for s in ss] + ['P\t%s\t%s\t-' % (enc, pat)]
        for i, s in enumerate(ss):
            d, p = M.DEF(P, s), M.P2(P, s)
            if p != d: sys.exit('span_answers: %s on %r: the definition says %s, libpcre2 %s' % (pat, s, d, p))
            if i == 0 and want != '-':
                w = None if want == 'FAILS' else (int(want.split('@')[1]), int(want.split('@')[1]) + len(want.split('@')[0]))
                if d[1] != w: sys.exit('span_answers: %s on %r: printed %s, the definition says %s' % (pat, s, want, d))
            out.append(answer(d))
    return out
def answer(d): return '%d:%s:%s' % (d[0], '%d,%d' % d[1] if d[1] else '-', ';'.join('%d,%d' % m for m in d[2]) or '-')

def main():
    name, part, parts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    stride = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    try: own = M.P2(AND(R(ANY), IN(cat(B, R(ANY)))), 'ab')
    except OSError: print('span_answers: libpcre2-8 absent', file=sys.stderr); sys.exit(77)
    if own[1] != (1, 2): sys.exit('span_answers: libpcre2 control: .*&b.* on ab is (1,2), got %s' % (own[1],))
    if name in ('route', 'census'): print('\n'.join(by_program(name))); return
    enc, ps, ss = family(name)
    utf = enc == 'utf8'
    if utf:
        import p2cb
        p2cb.NO_OPT |= p2cb.UTF; M.P2.__defaults__[0].clear()
    chars = M.findall
    out = ['U\t' + s.replace('\n', r'\n') for s in ss]
    for P in ps[::stride][part::parts]:
        try: M.prep(M.unfold(P)); refused = False
        except M.Mixed: refused = True
        out.append('P\t%s\t%s\t%s' % (enc, pkg(P), 'R' if refused else '-'))
        if refused: continue
        for s in ss:
            d = M.DEF(P, s)
            if utf: d = in_bytes(d, s); M.findall = findall_bytes
            p = M.P2(P, s); M.findall = chars
            if p != d: sys.exit('span_answers: %s on %r: the definition says %s, libpcre2 %s' % (pkg(P), s, d, p))
            out.append(answer(d))
    sys.stdout.reconfigure(encoding='utf-8')
    print('\n'.join(out))
main()
