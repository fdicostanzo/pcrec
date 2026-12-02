#!/usr/bin/env python3
"""MOVERS-1's family (lookbehind + unbounded/bounded middle + lookahead, and CHECK-2/4 shapes) as .rxt blocks,
every expectation libpcre2-8's at every start of every subject, default and engine vm. usage: famgen.py TREE OUT"""
import importlib.util, os, sys, random, itertools
tree, outp = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("lp", os.path.join(tree, "tests/assertions/d27/lib_pcre2.py"))
lp = importlib.util.module_from_spec(spec); spec.loader.exec_module(lp)
LB = ["(?<=foo)", "(?<=f)", "(?<=xy)", "(?<=a|b)", "(?<=fo[ox])", ""]
MID = ["\\w*", "\\d+", ".*", "a*b*", "[a-z]*x", "x*", "\\w*ba", "ab\\d?c", "\\d*xyz", "(?:ab)+", "o?", ""]
LA = ["(?=bar)", "(?=b)", "(?=xyz)", "(?=ab|cd)", "(?=abcd)", "(?=de)", "(?=r)"]
pats = sorted({l + m + a for l, m, a in itertools.product(LB, MID, LA)})
rnd = random.Random(1401)
alpha = b"fobarxyzcd1_-"
pieces = [b"foo", b"bar", b"xyz", b"abcd", b"ab", b"cd", b"de", b"1", b"x", b"fo", b"ba", b"-"]
def esc(b):
    return "".join("\\x%02x" % c if c in (0x22, 0x5c) or c < 0x20 or c > 0x7e else chr(c) for c in b)
n = 0
with open(outp, "w") as o:
    for engine in ("", "vm"):
        for p in pats:
            pb = p.encode()
            subs = [b"foobar", b"fooxbar", b"foo12bar", b"xyabxyzabcd", b"ab1cde", b"fooabcde"]
            subs += [b"".join(rnd.choice(pieces) for _ in range(rnd.randint(2, 6))) for _ in range(6)]
            lines = []
            for s in subs:
                for st in range(len(s) + 1):
                    m = lp.match(pb, s, st)
                    lines.append('ns %d "%s"' % (st, esc(s)) if m is None else 'ms %d "%s" %d %d' % (st, esc(s), m[0][0], m[0][1]))
            o.write("# r140 family%s\npattern %s\nfeatures all\nencoding byte\n%s%s\n\n" % (" [engine vm]" if engine else "", p, "engine vm\n" if engine else "", "\n".join(lines)))
            n += 1
print("blocks", n)
