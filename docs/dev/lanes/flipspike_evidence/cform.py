#!/usr/bin/env python3
"""flipspike variant C: the state-0 byte-class skip loop over rx_can_begin_match becomes a scalar SWAR
search for its 2-3 member bytes (memchr2/memchr3 in the scalar layer, D210).  usage: cform.py IN.c OUT.c"""
import re, sys
src = open(sys.argv[1]).read()
v = [int(x) for x in re.findall(r'\d+', re.search(r'rx_can_begin_match\[256\] = \{(.*?)\};', src, re.S).group(1))]
B = [i for i in range(256) if v[i]]; assert 1 <= len(B) <= 3, B
terms = ' | '.join('rx_zb(w ^ (0x0101010101010101ULL * %d))' % b for b in B)
eqs = ' || '.join('c == %d' % b for b in B)
helper = r'''#include <stdint.h>
static inline uint64_t rx_zb(uint64_t x) { const uint64_t lo7 = 0x7f7f7f7f7f7f7f7fULL; return ~(((x & lo7) + lo7) | x | lo7); }
static inline __attribute__((always_inline)) size_t rx_memchrk(const unsigned char *s, size_t n, size_t p)
{
    while (p + 8 <= n) {
        uint64_t w; memcpy(&w, s + p, 8);
        uint64_t m = %s;
        if (m) return p + (__builtin_ctzll(m) >> 3);
        p += 8;
    }
    for (; p < n; p++) { unsigned c = s[p]; if (%s) return p; }
    return n;
}
''' % (terms, eqs)
head, sep, body = src.partition('#include <string.h>\n'); assert sep
loop1 = 'while (scan_position < subject_length && !rx_can_begin_match[subject[scan_position]]) scan_position++;'
loop2 = 'while (scan_position + 1 < subject_length && !rx_can_begin_match[subject[scan_position]]) scan_position++;'
if loop1 in body: body = body.replace(loop1, 'scan_position = rx_memchrk(subject, subject_length, scan_position);', 1)
elif loop2 in body: body = body.replace(loop2, '{ size_t rx_q = rx_memchrk(subject, subject_length, scan_position); scan_position = rx_q + 1 < subject_length ? rx_q : (scan_position + 1 < subject_length ? subject_length - 1 : scan_position); }', 1)
else: sys.exit('no loop')
open(sys.argv[2], 'w').write(head + sep + helper + body)
