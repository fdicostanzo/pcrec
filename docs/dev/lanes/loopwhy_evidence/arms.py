"""loopwhy: one-change spellings of the window search's byte loop, made from the emitted C (test-side; no kit byte moves).
Site: for (;;) { while (C[+d] < N && !(E)) C++;  if (!(BOUND)) break;  if (WIN) { F = 1; break; } C++; }"""
import re
H = r'rx_mf\d+_'
SITE = re.compile(r'for \(;;\) \{ while \((?P<b>(?P<h>%s)c(?: [+-] \d+)? < (?P=h)n) && !\((?P<e>.*?)\)\) (?P=h)c\+\+; '
                  r'(?P<rest>if \(!\((?P=h)c(?: \+ \d+)? < (?P=h)n\)\) break; if \(.*?\) \{ (?P=h)f = 1; break; \}) (?P=h)c\+\+; \} (?=(?P=h)f \? )' % H)
ARMS = 'O B F X L LX S SX P PLX Q R Q0'.split()


def ptr(m, t):
    """the site's text over one cursor: a pointer p = s + c and the end e = s + n, no index beside it"""
    h = m['h']; c = h + 'c'; n = h + 'n'; v = h + 's'; p = h + 'p'; z = h + 'e'
    t = re.sub(r'%s\[%s( [+-] \d+)?\]' % (v, c), lambda x: '%s[%s]' % (p, (x[1] or '0').replace(' ', '')), t)
    t = re.sub(r'%s \+ (\d+) (<|>=) %s' % (c, n), lambda x: '(size_t)(%s - %s) %s %s' % (z, p, '>' if x[2] == '<' else '<=', x[1]), t)
    t = re.sub(r'%s (<|>=) %s\b' % (c, n), lambda x: '%s %s %s' % (p, x[1], z), t)
    t = re.sub(r'\b%s\b' % c, '(size_t)(%s - %s)' % (p, v), t)
    return t


def bounded(a, m):
    """one loop whose only bound is the last start a match can have: Q over a pointer, R over the index, Q0 = Q without the hint"""
    h = m['h']; c, p = h + 'c', h + 'p'
    x = re.match(r'if \(!\(%s(?: \+ (\d+))? < %sn\)\) break; (.*)' % (c, h), m['rest']); w = int(x[1] or 0); r = x[2]; e = m['e']
    n = '%sn' % h if not w else '(%sn > %d ? %sn - %d : 0)' % (h, w, h, w)
    if a == 'R': return 'size_t %sl = %s; for (; %s < %sl; %s++) { if (__builtin_expect(!(%s), 1)) continue; %s } ' % (h, n, c, h, c, e, r)
    d = 'const unsigned char *%s = %ss + %s, *%se = %ss + %sn, *%sl = %ss + %s; ' % (p, h, c, h, h, h, h, h, n)
    t = '!(%s)' % ptr(m, e)
    return d + 'for (; %s < %sl; %s++) { if (%s) continue; %s } %s = (size_t)(%s - %ss); ' % (
        p, h, p, t if a == 'Q0' else '__builtin_expect(%s, 1)' % t, ptr(m, r), c, p, h)


def form(a, m, k):
    if a in ('Q', 'R', 'Q0'): return bounded(a, m)
    if a in ('P', 'PLX'):
        h = m['h']; c, p = h + 'c', h + 'p'
        d = 'const unsigned char *%s = %ss + %s, *%se = %ss + %sn; ' % (p, h, c, h, h, h)
        b, e, r = (ptr(m, m[x]) for x in ('b', 'e', 'rest'))
        if a == 'P': return d + 'for (;;) { while (%s && !(%s)) %s++; %s %s++; } %s = (size_t)(%s - %ss); ' % (b, e, p, r, p, c, p, h)
        return d + 'for (;; %s++) { if (!(%s)) break; if (__builtin_expect(!(%s), 1)) continue; %s } %s = (size_t)(%s - %ss); ' % (p, b, e, r, c, p, h)
    h, b, e, r = m['h'], m['b'], m['e'], m['rest']; c = h + 'c'
    w = 'while (%s && !(%s)) %s++; ' % (b, e, c)
    if a in 'ON': return m[0]
    if a == 'B': return 'for (;;) { %s__asm__("" : "+r"(%s)); %s %s++; } ' % (w, c, r, c)                 # barrier after the loop
    if a == 'F': return 'for (;;) { %s = lw_w%d(%ss, %sn, %s); %s %s++; } ' % (c, k, h, h, c, r, c)       # always-inline function
    if a == 'X': return 'for (;;) { while (__builtin_expect(%s && !(%s), 1)) %s++; %s %s++; } ' % (b, e, c, r, c)
    if a == 'L': return 'for (;; %s++) { if (!(%s)) break; if (!(%s)) continue; %s } ' % (c, b, e, r)     # one loop, one step
    if a == 'LX': return 'for (;; %s++) { if (!(%s)) break; if (__builtin_expect(!(%s), 1)) continue; %s } ' % (c, b, e, r)
    if a == 'S': return '%s--; for (;;) { do %s++; while (%s && !(%s)); %s } ' % (c, c, b, e, r)          # step first
    if a == 'SX': return '%s--; for (;;) { do %s++; while (__builtin_expect(%s && !(%s), 1)); %s } ' % (c, c, b, e, r)
    raise KeyError(a)


def make(src, a):
    """(text, sites)"""
    n = [0]; fn = []
    def sub(m):
        n[0] += 1; h = m['h']
        if a == 'F':
            fn.append('static inline __attribute__((always_inline)) size_t lw_w%d(const unsigned char *%ss, size_t %sn, size_t %sc)\n{ while (%s && !(%s)) %sc++; return %sc; }\n'
                      % (n[0], h, h, h, m['b'], m['e'], h, h))
        return form(a, m, n[0])
    t = SITE.sub(sub, src)
    if fn:
        i = t.index('\n#include <') if '\n#include <' in t else 0
        j = [m.end() for m in re.finditer(r'^#include .*\n', t, re.M)][-1]
        fs = ''.join(fn)
        t = t[:j] + fs + t[j:]
    return t, n[0]
