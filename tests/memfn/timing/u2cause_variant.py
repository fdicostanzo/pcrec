#!/usr/bin/env python3
"""u2cause: the one-change TEXT variant of the cause job (docs/dev/lanes/u2cause_rule.md), made from NEW's emitted C.

    python3 -I u2cause_variant.py guard NEW.c OUT.c     the entry guard: the wrapped walk's first test, written before its call
    python3 -I u2cause_variant.py --selftest

The kit's emitted bytes are never touched: this rewrites an ARTIFACT, test-side, so the default and the deny stay byte for byte
(the lane had no build go for memfn/src, BOILERPLATE "STOP RULE"). One change, and only one:

  guard:  every wrapper call `C = <H>wv(S, N, C); ` becomes `if (COND) C = <H>wv(S, N, C); `, where COND is the walk's own loop
          test read from `<H>wv__body` (`while (COND) C++; `, or R-62's `{ size_t K = C; while (COND[K]) K++; C = K; } ` with K
          read as C). A candidate whose byte is already a stop never enters the walk's loop; every other input enters it as
          before. Same answers: the function returns C unchanged when COND is false on entry.

Exit 0 with OUT written; exit 3 (nothing written) when the text has no wrapper call or a body this reader does not know: the job
lists that row as `variant n/a` and does not judge it.
"""
import re
import sys

BODY = re.compile(r'static inline __attribute__\(\(always_inline, unused\)\) size_t (\w+?_mf\d+_)wv__body\('
                  r'const unsigned char \*(\w+), size_t (\w+), size_t (\w+)\)\n\{\n    (.*)\n    return \4;\n\}\n')
PLAIN = re.compile(r'^while \((.*)\) (\w+)\+\+; $')
KCUR = re.compile(r'^\{ size_t (\w+) = (\w+); while \((.*)\) \1\+\+; \2 = \1; \} $')


def cond_of(interior, c):
    m = PLAIN.match(interior)
    if m and m.group(2) == c:
        return m.group(1)
    m = KCUR.match(interior)
    if m and m.group(2) == c:
        return re.sub(r'\b%s\b' % re.escape(m.group(1)), c, m.group(3))
    return None


def guard(src):
    """Returns (text, sites) or (None, why)."""
    out, n = src, 0
    for m in BODY.finditer(src):
        h, s, nn, c, interior = m.groups()
        cond = cond_of(interior, c)
        if cond is None:
            return None, 'body not read: ' + interior[:60]
        call = '%s = %swv(%s, %s, %s); ' % (c, h, s, nn, c)
        k = out.count(call)
        if k != 1:
            return None, 'call %r found %d times' % (call, k)
        out = out.replace(call, 'if (%s) %s' % (cond, call)); n += 1
    if n == 0:
        return None, 'no wrapper'
    return out, n


def selftest():
    t = ('static inline __attribute__((always_inline, unused)) size_t rx_mf1_wv__body(const unsigned char *rx_mf1_s, size_t rx_mf1_n, '
         'size_t rx_mf1_c)\n{\n    while (rx_mf1_c < rx_mf1_n && !(((rx_mf1_s[rx_mf1_c] >= 48 && rx_mf1_s[rx_mf1_c] <= 57)))) rx_mf1_c++; \n'
         '    return rx_mf1_c;\n}\n x; for (;;) { rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c); if (y) break; }')
    g, n = guard(t)
    ok = [n == 1, 'for (;;) { if (rx_mf1_c < rx_mf1_n && !(((rx_mf1_s[rx_mf1_c] >= 48 && rx_mf1_s[rx_mf1_c] <= 57)))) '
          'rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c); if (y)' in g]
    t2 = t.replace('    while (rx_mf1_c < rx_mf1_n && !(((rx_mf1_s[rx_mf1_c] >= 48 && rx_mf1_s[rx_mf1_c] <= 57)))) rx_mf1_c++; ',
                   '    { size_t rx_mf1_k = rx_mf1_c; while (rx_mf1_k + 2 < rx_mf1_n && !rx_mf1_st[rx_mf1_s[rx_mf1_k + 2]]) rx_mf1_k++; '
                   'rx_mf1_c = rx_mf1_k; } ')
    g2, n2 = guard(t2)
    ok += [n2 == 1, 'if (rx_mf1_c + 2 < rx_mf1_n && !rx_mf1_st[rx_mf1_s[rx_mf1_c + 2]]) rx_mf1_c = rx_mf1_wv(' in g2]
    ok += [guard('int x;')[0] is None, guard(t.replace(' x; for', ' rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c); for'))[0] is None]
    print('u2cause_variant selftest %d of %d' % (sum(ok), len(ok)))
    return 0 if all(ok) else 1


def main(a):
    if a[:1] == ['--selftest']:
        return selftest()
    if len(a) != 3 or a[0] != 'guard':
        print(__doc__.split('\n\n')[1], file=sys.stderr); return 2
    src = open(a[1], encoding='latin-1').read()
    g, why = guard(src)
    if g is None:
        print('variant n/a: %s: %s' % (a[1], why), file=sys.stderr); return 3
    open(a[2], 'w', encoding='latin-1').write(g)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
