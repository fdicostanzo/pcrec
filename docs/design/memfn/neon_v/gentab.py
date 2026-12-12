import sys
sets = {'hex': set(b'0123456789abcdef'), 'word': set(b'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_')}
o = []
for name, s in sets.items():
    bm = [0]*32
    lo = [0]*16; hi = [0]*16
    for x in s:
        bm[x >> 3] |= 1 << (x & 7)
        if x >> 4 < 8: lo[x & 15] |= 1 << (x >> 4)
        else: hi[x & 15] |= 1 << ((x >> 4) - 8)
    o.append(f"static const unsigned char {name}_bm[32] = {{{', '.join(map(str, bm))}}};")
    o.append(f"static const unsigned char {name}_nb[32] = {{{', '.join(map(str, lo + hi))}}};")
    o.append(f"static const unsigned char {name}_in[256] = {{{', '.join('1' if x in s else '0' for x in range(256))}}};")
open(sys.argv[1], 'w').write('\n'.join(o) + '\n')
