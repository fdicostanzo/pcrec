"""splice.py RDIR CELL K CLASS -- B's UNROLLED-verify variants on pcrec's rendered cover site
(DIRECTIONAL evidence, class_jump.md §4.3). Reads RDIR/a_CELL.c (classscan/render.sh's byte-skip
cover) and, as classscan/splice.py does, replaces ONLY the scan statement of rx__search:

  bf_CELL.c  B-front: B's probe of s[p+K-1] (a miss jumps K: p = e+1); on a hit the window's other
             K-1 positions tested FRONT to back as ONE unrolled chain of `if` (the kit's && chain's
             order and size); a failure at p+i resumes at p+i+1 (any start in [p, p+i] covers it).
  bu_CELL.c  B-unrolled-reverse: the same, the chain BACK to front from e-1 (no remembered
             members: the chain is a constant text); a failure at e-1-i resumes at e-i.
  bft/but_CELL.c: the same with CS_IN a 256-byte membership table (classscan's BT spelling).
  bt_CELL.c (d only; R-8): classscan's b_CELL.c with its CS_IN define swapped for the 256-byte table, so
             the table-vs-range cell exists at \\d too (classscan writes bt_ for h, w only).

CS_IN is pcrec's own predicate lifted from the skip loop (classscan/splice.py's method).
"""
import os
import re
import sys

WF_SPAN_HEAD = 64   # memfn/src/window.h: the span forms' inline head (rev 2: unrolled rows cap here)
MEMBERS = {
    'd': lambda b: 48 <= b <= 57,
    'h': lambda b: 48 <= b <= 57 or 97 <= b <= 102,
    'w': lambda b: 48 <= b <= 57 or 65 <= b <= 90 or 97 <= b <= 122 or b == 95,
}
d, cell, K, cls = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
inm = MEMBERS[cls]
src = open(os.path.join(d, 'a_%s.c' % cell)).read()
m = re.search(r'    scan_position = \(\{ .*? \}\);\n', src)
assert m, 'no scan statement'
stmt = m.group(0)
pm = re.search(r'while \(rx_mf1_c < rx_mf1_n && !\((.*?)\)\) rx_mf1_c\+\+;', stmt)
assert pm, 'no skip loop'
pred = pm.group(1)
assert '(rx_mf1_c + %d < rx_mf1_n)' % (K - 1) in stmt, 'K mismatch'
fn = src.index('int rx__search(const unsigned char *subject, size_t subject_length, size_t search_from, ptrdiff_t (*capture_spans)[2])\n{')
ins = src.rindex('#ifndef __has_attribute', 0, fn)


def poshead(IN):
    """R-11's POS-HEAD (class_jump.md §2.3, rev 2): once per search, the byte AT the start; a member runs A's
    front chain from p + 1 (no probe), a failure resumes past it into the jump; a non-member enters the jump"""
    H = min(K - 1, WF_SPAN_HEAD)
    t = ['if (p <= last && (%s)) { ' % IN('s[p]')]
    for i in range(1, H + 1):
        t.append('if (!(%s)) { p += %d; goto cj_jump; } ' % (IN('s[p + %d]' % i), i + 1))
    if H < K - 1:
        t.append('{ size_t q = p + %d; while (q > p + %d && (%s)) q--; if (q > p + %d) { p = q; goto cj_jump; } } '
                 % (K, H + 1, IN('s[q - 1]'), H + 1))
    t.append('r = p; goto cj_done; } cj_jump: ')
    return ''.join(t)


def body(order, IN):
    """the scan as one statement expression: probe, then the unrolled chain in `order` ('p': POS-HEAD, then 'f')"""
    t = ['({ %sconst unsigned char *s = (const unsigned char *)(subject); size_t n = subject_length; '
         'size_t p = scan_position, r = n; if (n >= %d) { const size_t last = n - %d; %s'
         'while (p <= last) { const size_t e = p + %d; if (!(%s)) { p = e + 1; continue; } '
         % ('__label__ cj_jump, cj_done; ' if order == 'p' else '', K, K, poshead(IN) if order == 'p' else '', K - 1, IN('s[e]'))]
    ph = order == 'p'   # the other rows' text is byte-identical to rev 1's (no labels)
    if ph:
        order = 'f'
    H = min(K - 1, WF_SPAN_HEAD)
    for i in range(H):
        if order == 'f':
            t.append('if (!(%s)) { p += %d; continue; } ' % (IN('s[p + %d]' % i), i + 1))
        else:
            t.append('if (!(%s)) { p = e - %d; continue; } ' % (IN('s[e - %d]' % (i + 1)), i))
    if H < K - 1:   # rev 2 [r216 F6]: past WF_SPAN_HEAD inline positions the row continues as J-loop (class_jump.md §2.3)
        lo, hi = ('p + %d' % H, 'e') if order == 'f' else ('p', 'e - %d' % H)
        t.append('{ size_t q = %s; while (q > %s && (%s)) q--; if (q > %s) { p = q; continue; } } ' % (hi, lo, IN('s[q - 1]'), lo))
    t.append('r = p; break; } } %sr; })' % ('cj_done: ; ' if ph else ''))
    return ''.join(t)


def write(name, helpers, IN, order):
    out = src[:ins] + helpers + src[ins:]
    out = out.replace(stmt, '    scan_position = %s;\n' % body(order, IN), 1)
    open(os.path.join(d, '%s_%s.c' % (name, cell)), 'w').write(out)


P = lambda e: pred.replace('rx_mf1_s[rx_mf1_c]', '(%s)' % e)
write('bf', '', P, 'f')
write('bu', '', P, 'u')
write('bp', '', P, 'p')      # rev 2, R-11: POS-HEAD + J-front
itab = ', '.join('1' if inm(b) else '0' for b in range(256))
th = 'static const unsigned char cj_in_tab[256] = { %s };\n' % itab
T = lambda e: 'cj_in_tab[%s]' % e
write('bft', th, T, 'f')
write('but', th, T, 'u')
write('bpt', th, T, 'p')
extra = ''
if cls == 'd':
    bsrc = open(os.path.join(d, 'b_%s.c' % cell)).read()
    bm = re.search(r'#define CS_IN\(x\) \(.*\)\n', bsrc)
    assert bm, 'no CS_IN define in b_%s.c' % cell
    bt = bsrc.replace(bm.group(0), th + '#define CS_IN(x) (cj_in_tab[(x)])\n', 1)
    open(os.path.join(d, 'bt_%s.c' % cell), 'w').write(bt)
    extra = ' bt'
print('splice %s: K %d class %s; wrote bf bu bp bft but bpt%s' % (cell, K, cls, extra))
