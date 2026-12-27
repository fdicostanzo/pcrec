#!/usr/bin/env python3
"""r64des2: splice the four placements into a REAL emitted E-find artifact
(throwaway text, never kit text), for reading gcc-16's assembly (r390 F19, F20)
and for (A)'s SIMD-off machine-code census (r390 F1: (A)'s "one-time measured
byte move").

Input: an artifact emitted at -fno-memfn-simd whose E-find statement holds ONE
B-walk piece `while (C[ + d] < N && !(T)) C++;`. Output variants (in OUTDIR,
named <stem>.<v>.c):
  off   the artifact as emitted
  a0    (A) at SIMD-off: the piece replaced by `C = <fn>(S, N, C + d) - d;`,
        <fn> a file-scope always_inline selector whose one call is <fn>__body
        (vany.c's shape: the least i in [pos, n) with s[i] a member, else n)
  b     (B) at q16: the same call, the selector calling <fn>__q16
  c     (C) at q16: OFF unchanged plus ONE line ahead of the frame's statement,
        `scan_position = <fn>(subject, subject_length, scan_position + d) - d;`
        (d >= 0 only: r390 F0)
The q16 helper is vany.c's loop shape (entry test `pos >= n || n - pos < 16`
to the body FIRST, whole blocks, ONE unmasked overlapped final block: its lanes
below i lie in the last whole block, which held no member) over neon_v's bitmap
test, the bit spelled vshlq (rev 0 §4.4). Usage: splice.py ARTIFACT.c OUTDIR
Prints: stem d variants-written."""
import os, re, sys

art, out = sys.argv[1:3]
src = open(art, encoding='latin-1').read()
LOOP = re.compile(r'while \((rx_mf\d+)_c( \+ (\d+))? < (rx_mf\d+)_n && !\((.*?)\)\) rx_mf\d+_c\+\+; ')
m = LOOP.search(src)
assert m and src.count('for (;;) { while (') == 1, 'not one B-walk piece'
p, d, test = m.group(1), int(m.group(3) or 0), m.group(5)
body_test = re.sub(re.escape(p) + r'_s\[[^\]]*\]', 's[i]', test)
xt = re.sub(re.escape(p) + r'_s\[[^\]]*\]', 'x', test).replace('&&', ' and ').replace('||', ' or ').replace('!', ' not ')
xt = re.sub(r'\(unsigned\)', '', xt); xt = re.sub(r'(\d+)u\b', r'\1', xt)
stop = {x for x in range(256) if eval(xt, {}, {'x': x})}
bm = [0] * 32
for x in stop: bm[x >> 3] |= 1 << (x & 7)

FN = 'rx_wv1'
BODY = f'''static inline __attribute__((always_inline)) size_t {FN}__body(const unsigned char *s, size_t n, size_t pos)
{{
    for (size_t i = pos; i < n; i++)
        if ({body_test}) return i;
    return n;
}}
'''
Q16 = f'''#include <arm_neon.h>
static const unsigned char {FN}__bm[32] = {{ {", ".join(map(str, bm))} }};
static inline __attribute__((always_inline)) size_t {FN}__q16(const unsigned char *s, size_t n, size_t pos)
{{
    if (pos >= n || n - pos < 16) return {FN}__body(s, n, pos);
    const uint8x16x2_t t = {{ {{ vld1q_u8({FN}__bm), vld1q_u8({FN}__bm + 16) }} }};
    const uint8x16_t seven = vdupq_n_u8(7), one = vdupq_n_u8(1);
#define RX_WV_BLK(p) ({{ const uint8x16_t x = vld1q_u8(p); \\
        const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3)); \\
        const uint8x16_t z = vshlq_u8(one, vreinterpretq_s8_u8(vandq_u8(x, seven))); \\
        vget_lane_u64(vreinterpret_u64_u8(vshrn_n_u16(vreinterpretq_u16_u8(vtstq_u8(y, z)), 4)), 0); }})
    size_t i = pos;
    for (; n - i >= 16; i += 16) {{
        uint64_t m = RX_WV_BLK(s + i);
        if (m) return i + (size_t)(__builtin_ctzll(m) >> 2);
    }}
    if (i == n) return n;
    uint64_t m = RX_WV_BLK(s + (n - 16));
    return m ? n - 16 + (size_t)(__builtin_ctzll(m) >> 2) : n;
#undef RX_WV_BLK
}}
'''
def sel(callee):
    return f'''static inline __attribute__((always_inline)) size_t {FN}(const unsigned char *s, size_t n, size_t pos)
{{
    return {callee}(s, n, pos);
}}
'''
# file-scope text goes ahead of the first function: after the last #include line
inc = [k.end() for k in re.finditer(r'^#include [^\n]*\n', src, re.M)][-1]
call = f'{p}_c = {FN}({p}_s, {p}_n, {p}_c + {d}) - {d}; ' if d else f'{p}_c = {FN}({p}_s, {p}_n, {p}_c); '
stem = os.path.splitext(os.path.basename(art))[0]
os.makedirs(out, exist_ok=True)
def put(v, s): open(f'{out}/{stem}.{v}.c', 'w', encoding='latin-1').write(s)
put('off', src)
put('a0', src[:inc] + BODY + sel(f'{FN}__body') + src[inc:m.start()] + call + src[m.end():])
put('b', src[:inc] + BODY + Q16 + sel(f'{FN}__q16') + src[inc:m.start()] + call + src[m.end():])
n_written = 3
if d >= 0:
    st = re.search(r'^( *)scan_position = \(\{', src, re.M)
    if st:
        pre = f'{st.group(1)}scan_position = {FN}(subject, subject_length, scan_position + {d}) - {d};\n' if d else \
              f'{st.group(1)}scan_position = {FN}(subject, subject_length, scan_position);\n'
        put('c', src[:inc] + BODY + Q16 + sel(f'{FN}__q16') + src[inc:st.start()] + pre + src[st.start():])
        n_written += 1
print(stem, d, n_written)
