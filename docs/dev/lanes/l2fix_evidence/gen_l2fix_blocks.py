#!/usr/bin/env python3
"""Review r140's answer blocks (lane l2fix) for tests/litscan/spanarms.rxt,
appended after span_arms L2's (l2build_evidence/gen_l2_blocks.py, same shape):
every expectation libpcre2-8's (tests/assertions/d27/lib_pcre2.py), at every
start offset of every subject, once per route (default and `engine vm`).
usage: gen_l2fix_blocks.py TREE >> tests/litscan/spanarms.rxt"""
import importlib.util, os, sys
tree = sys.argv[1]
spec = importlib.util.spec_from_file_location("lp", os.path.join(tree, "tests/assertions/d27/lib_pcre2.py"))
lp = importlib.util.module_from_spec(spec); spec.loader.exec_module(lp)
BLOCKS = [
    ("review r140 CHECK-4: a NON-EMPTY head before a trailing lookahead, `ab\\d?c(?=de)`: AHEAD's run is the tail's `cde` at K 3; the head joined where non-empty (S3714) states `abde`, in no match",
     b"ab\\d?c(?=de)", [b"xab1cde", b"xabcde", b"xab12cde", b"abcde", b"ab1cdeab2cde", b"abcd", b"ab1cdf"]),
    ("review r140 MOVERS-1: `(?<=foo)\\w*(?=bar)` keeps BACK's `foo` at K -3; the unbounded `bar` is judged against that running best and refused",
     b"(?<=foo)\\w*(?=bar)", [b"foobar", b"fooxbar", b"foo-bar", b"xfooabcbar", b"foofoobar", b"fobar", b"foo_ba"]),
    ("review r140 CHECK-2: `\\d*xyz(?=abcd)`, AHEAD admitted by clause (2) (the consumed `xyz` at no static bound): `xyzabcd` unbounded",
     b"\\d*xyz(?=abcd)", [b"12xyzabcd", b"xyzabcd", b"xyzabc", b"1xyzab1xyzabcd", b"9xyzabce"]),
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
    for title, pat, subs in BLOCKS:
        print("# span_arms L2: %s%s" % (title, " [engine vm]" if engine else ""))
        print("pattern %s" % pat.decode("latin-1"))
        print("features all")
        print("encoding byte")
        if engine:
            print("engine vm")
        for s in subs:
            for st in range(len(s) + 1):
                m = lp.match(pat, s, st)
                if m is None:
                    print('ns %d "%s"' % (st, esc(s)))
                else:
                    print('ms %d "%s" %d %d' % (st, esc(s), m[0][0], m[0][1]))
        print()
