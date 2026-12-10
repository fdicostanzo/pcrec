#!/usr/bin/env python3
"""span_arms L2's answer blocks for tests/litscan/spanarms.rxt, every
expectation libpcre2-8's (tests/assertions/d27/lib_pcre2.py), at every start
offset of every subject, once per route (default and `engine vm`).
usage: gen_l2_blocks.py TREE > blocks.rxt"""
import importlib.util, os, sys
tree = sys.argv[1]
spec = importlib.util.spec_from_file_location("lp", os.path.join(tree, "tests/assertions/d27/lib_pcre2.py"))
lp = importlib.util.module_from_spec(spec); spec.loader.exec_module(lp)
A20 = b"a" * 20
BLOCKS = [
    ("W-L9 (span_arms §14.4 L2): AHEAD's `[a-z]abc` at K 1 on the default (hybrid) route; its K -1 plant (S3678) starts the body late",
     b"[a-z]?[a-z]a(?=bc)", [b"zzabc", b"zabc", b"abc", b"zzabd", b"xyzzabcabc", b"aabcbc", b"q9abc"], []),
    ("REENTRY-2's witness (span_arms §14.4 L2): `[0-9]?xyz(?=abc)` keeps the forward `handoff` row at K 1 with `xyzabc`; the K -1 plant (S3678) misses a match whose digit precedes `xyz`",
     b"[0-9]?xyz(?=abc)", [b"0xyzabc", b"xyzabc", b"00xyzabc", b"0xyzab", b"9xyzabcxyzabc", b"x0xyzabc", b"0xyzabd0xyzabc"], []),
    ("W-T2a (span_arms §5.7, §14.4 L2): AHEAD's `a^20 b^5 z b^6` keeps the FIRST positions; a keep-last join (S3680) states `a^12 b^5 z b^14` at 0, truly 8",
     A20 + b"(?=bbbbbzbbbbbbbbbbbbbb)", [A20 + b"bbbbbzbbbbbbbbbbbbbb", b"x" + A20 + b"bbbbbzbbbbbbbbbbbbbb", A20 + b"bbbbbzbbbbbbbbbbbbb"], []),
    ("EMPTY-4 (span_arms §14.3 D-6): `(?=abc)` lists `abc` at 0 with an empty consumed extent",
     b"(?=abc)", [b"abc", b"xabcab", b"ab", b"abcabc"], []),
    ("EMPTY-4: `[a-c]?(?=qz)` lists `qz` at K 1, empty extent",
     b"[a-c]?(?=qz)", [b"aqz", b"qz", b"xaqzqz", b"aq"], []),
    ("DISPLACES-1 (span_arms §14.3 D-4): `qz\\w*x(?=yz)` keeps `qz` at K 0; the unbounded `xyz` is refused",
     b"qz\\w*x(?=yz)", [b"qzxyz", b"qzabxyz", b"qzxy", b"aqzqzxyzxyz"], []),
    ("POP-11: `item(*pla: done)` reads as `(?=`",
     b"item(*pla: done)", [b"item done", b"items done item done", b"item don"], []),
]

def esc(b):
    out = ""
    for c in b:
        if c in (0x22, 0x5c) or c < 0x20 or c > 0x7e:
            out += "\\x%02x" % c
        else:
            out += chr(c)
    return out

for engine in ("", "vm"):
    for title, pat, subs, extra in BLOCKS:
        print("# span_arms L2: %s%s" % (title, " [engine vm]" if engine else ""))
        print("pattern %s" % pat.decode("latin-1"))
        print("features all")
        print("encoding byte")
        if engine:
            print("engine vm")
        for x in extra:
            print(x)
        for s in subs:
            for st in range(len(s) + 1):
                m = lp.match(pat, s, st)
                if m is None:
                    print('ns %d "%s"' % (st, esc(s)))
                else:
                    print('ms %d "%s" %d %d' % (st, esc(s), m[0][0], m[0][1]))
        print()
