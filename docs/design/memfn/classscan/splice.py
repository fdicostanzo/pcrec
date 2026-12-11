"""classscan arms: splice the versions into pcrec's own rendered cover artifact (NON-BINDING study).

usage: python3 -I splice.py ART_DIR CELL K CLASS

Reads ART_DIR/a_CELL.c, pcrec's rendered COVER artifact with the byte skip loop (render.sh:
`--window-search-width=4095 --memfn=no-window-skip`), and writes beside it, changing ONLY
the scan statement `scan_position = ({ ... });` of rx__search (and adding the helpers the
new statement reads just before rx__search):

  b0t_CELL.c  D-hors as the kit renders it (window_find.c's d_hors_head / hors_skip, seen in
              the rendered [0-9a-f]{32} and \\w{40} artifacts), TRANSPLANTED to this cell's
              class and K: probe c+K-1, a non-member shifts K (sh[]), a member verifies
              c..c+K-2 front to back (the vs0 && chain) and shifts sh[member] = 1.
              Used where D-hors does not fire (\\d: HORS_MIN); at h32/w40 the native render
              is timed too, as the transplant's control.
  b_CELL.c    cs_B, c_CELL.c cs_C, c2_CELL.c cs_C2, ref_CELL.c cs_REF (classscan.h).
  bt_CELL.c, ct_CELL.c  (classes h and w) cs_B and cs_C with a 256-byte membership table.

CS_IN(x) is the class predicate pcrec itself spells in the skip loop, lifted from the text;
CS_TAB the class bitmap from CLASS's members.
"""
import os
import re
import sys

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
assert pm, 'no skip loop: is a_%s.c the byte-skip cover?' % cell
pred = pm.group(1)                     # in terms of rx_mf1_s[rx_mf1_c]
assert '(rx_mf1_c + %d < rx_mf1_n)' % (K - 1) in stmt, 'K mismatch'
P = lambda e: pred.replace('rx_mf1_s[rx_mf1_c]', e)

fn = src.index('int rx__search(const unsigned char *subject, size_t subject_length, size_t search_from, ptrdiff_t (*capture_spans)[2])\n{')
# the attribute block before rx__search's definition starts at the preceding `#ifndef __has_attribute`
ins = src.rindex('#ifndef __has_attribute', 0, fn)

tab = [0] * 32
for b in range(256):
    if inm(b):
        tab[b >> 3] |= 1 << (b & 7)


def write(name, helpers, newstmt):
    out = src[:ins] + helpers + src[ins:]
    out = out.replace(stmt, newstmt, 1)
    open(os.path.join(d, '%s_%s.c' % (name, cell)), 'w').write(out)


# ---- B0: D-hors, transplanted (the rendered form's text, this class and K) ----
sh = ', '.join(str(1 if inm(b) else K) for b in range(256))
terms = ' && '.join(P('rx_mf1_s[rx_mf1_c]' if i == 0 else 'rx_mf1_s[rx_mf1_c + %d]' % i) for i in range(K - 1))
b0_helpers = ('static const unsigned char rx_mf1_sh[256] = { %s };\n'
              'static inline __attribute__((always_inline, unused)) int rx_mf1_hv__body(const unsigned char *rx_mf1_s, size_t rx_mf1_c)\n'
              '{\n    return %s;\n}\n\n' % (sh, terms))
b0_stmt = ('    scan_position = ({ const unsigned char *rx_mf1_s = (const unsigned char *)(subject); size_t rx_mf1_n = subject_length; '
           'size_t rx_mf1_lo = scan_position; size_t rx_mf1_c = rx_mf1_lo; int rx_mf1_f = 0; for (;;) { '
           'if (!(rx_mf1_c + %d < rx_mf1_n)) break; unsigned char rx_mf1_b = rx_mf1_s[rx_mf1_c + %d]; '
           'if (!(%s)) { rx_mf1_c += rx_mf1_sh[rx_mf1_b]; continue; } '
           'if (rx_mf1_hv__body(rx_mf1_s, rx_mf1_c)) { rx_mf1_f = 1; break; } rx_mf1_c += rx_mf1_sh[rx_mf1_b]; } '
           'rx_mf1_f ? rx_mf1_c : (subject_length); });\n' % (K - 1, K - 1, P('rx_mf1_b')))
write('b0t', b0_helpers, b0_stmt)

# ---- B, C, C2, REF: classscan.h's versions on the same site ----
cs_helpers = ('#define CS_K %d\n#define CS_IN(x) (%s)\n'
              'static const unsigned char cs_tab[32] = { %s };\n#define CS_TAB cs_tab\n'
              '#include "classscan.h"\n' % (K, P('(x)'), ', '.join(str(x) for x in tab)))
for name, f in (('b', 'cs_B'), ('c', 'cs_C'), ('c2', 'cs_C2'), ('ref', 'cs_REF')):
    write(name, cs_helpers, '    scan_position = %s(subject, subject_length, scan_position);\n' % f)
# ---- bt, ct (h, w only): B and C with CS_IN a 256-byte table load instead of pcrec's range
#      predicate (the DFA's own scan1[] spelling; a branch-free membership for multi-range classes) ----
if cls in ('h', 'w'):
    itab = ', '.join('1' if inm(b) else '0' for b in range(256))
    tab_helpers = ('static const unsigned char cs_in_tab[256] = { %s };\n#define CS_K %d\n#define CS_IN(x) (cs_in_tab[(x)])\n'
                   'static const unsigned char cs_tab[32] = { %s };\n#define CS_TAB cs_tab\n'
                   '#include "classscan.h"\n' % (itab, K, ', '.join(str(x) for x in tab)))
    for name, f in (('bt', 'cs_B'), ('ct', 'cs_C')):
        write(name, tab_helpers, '    scan_position = %s(subject, subject_length, scan_position);\n' % f)
print('splice %s: K %d class %s; wrote b0t b c c2 ref' % (cell, K, cls))
