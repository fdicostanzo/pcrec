#!/usr/bin/env python3
"""flipspike variant R: every emitted memchr( call becomes rx_rmemchr(, a scalar SWAR byte search that
keeps its last 8-byte block's match mask (pointer-keyed, per byte value) across calls, so the next
candidate in the same block costs one ctz.  usage: rmemchr.py IN.c OUT.c"""
import sys
src = open(sys.argv[1]).read()
helper = r'''#include <stdint.h>
static const unsigned char *rx_rs_base; static uint64_t rx_rs_mask; static int rx_rs_c = -1;
static inline __attribute__((always_inline)) const void *rx_rmemchr(const void *pv, int c, size_t n)
{
    const unsigned char *p = pv, *end = p + n;
    if (c == rx_rs_c && p >= rx_rs_base && p < rx_rs_base + 8) {
        uint64_t m = rx_rs_mask & (~0ULL << ((p - rx_rs_base) * 8));
        if (m) { const unsigned char *r = rx_rs_base + (__builtin_ctzll(m) >> 3); return r < end ? r : 0; }
        p = rx_rs_base + 8;
    }
    const uint64_t rep = 0x0101010101010101ULL * (unsigned char)c, lo7 = 0x7f7f7f7f7f7f7f7fULL;
    while (p + 8 <= end) {
        uint64_t w; memcpy(&w, p, 8); w ^= rep;
        uint64_t m = ~(((w & lo7) + lo7) | w | lo7);
        if (m) { rx_rs_base = p; rx_rs_mask = m; rx_rs_c = c; return p + (__builtin_ctzll(m) >> 3); }
        p += 8;
    }
    for (; p < end; p++) if (*p == (unsigned char)c) return p;
    return 0;
}
'''
head, sep, body = src.partition('#include <string.h>\n')
assert sep
body = body.replace('memchr(', 'rx_rmemchr(').replace('__rx_rmemchr', '__memchr')
open(sys.argv[2], 'w').write(head + sep + helper + body)
