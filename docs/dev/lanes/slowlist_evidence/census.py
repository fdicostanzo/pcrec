#!/usr/bin/env python3
"""K223 census: M instructions of one whole invocation at n, 2n, 4n (perf).
usage: python3 -I census.py PCREC WORKDIR [shape ...]"""
import hashlib, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../tests/knowledge"))
import ks_ref

def w(d, name, text):
    p = os.path.join(d, name)
    open(p, "w").write(text)
    return p

CODE = "pattern c(?C`c: return RX_PASS;`)d\nname %s\n"
HEAD = "--features all --allow-code=c"

def lib(name, text):
    return 'lib "%s" sha256 %s\n' % (name, hashlib.sha256(text.encode()).hexdigest())

def lc_sites(n, d):          # n files with one definition each, all called
    top = ""
    for i in range(n):
        w(d, "l%d.rxt" % i, CODE % ("d%d" % i))
        top += lib("l%d.rxt" % i, CODE % ("d%d" % i))
    w(d, "e.rxt", top + "target t = u\n\npattern %s\nname u\nfeatures recursion,named-groups\n" % "".join("(?&d%d)" % i for i in range(n)))
    return ["--list-callouts", d + "/e.rxt", *BIG]

def lc_onefile(n, d):        # one file, n calls of its one definition
    w(d, "l.rxt", CODE % "dc")
    w(d, "e.rxt", lib("l.rxt", CODE % "dc") + "target t = u\n\npattern %s\nname u\nfeatures recursion,named-groups\n" % ("(?&dc)" * n))
    return ["--list-callouts", d + "/e.rxt", *BIG]

def lc_clique(n, d):         # a lib file whose n include files all include each other
    for i in range(n):
        w(d, "f%d.rxt" % i, "".join('lib "f%d.rxt"\n' % j for j in range(n) if j != i)
          + "\n" + CODE % ("d%d" % i))
    w(d, "l.rxt", 'lib "f0.rxt"\n\n' + CODE % "dc")
    w(d, "e.rxt", 'lib "l.rxt"\ntarget t = u\n\npattern %s\nname u\nfeatures recursion,named-groups\n'
      % "".join("(?&d%d)" % i for i in range(n)))
    return ["--list-callouts", d + "/e.rxt", *BIG]

def pat(d, p, *extra):
    w(d, "e.rxt", "pattern " + p + "\n")
    return list(extra) + [d + "/e.rxt", "-o", d + "/o.c"]

BIG = ["--max-emit-code-bytes=400000000", "--max-emit-bytes=400000000"]

def width(n, d):             # n groups refer to one shared name, from a lookbehind
    p = "(?J)" + "(?<a>x)" * n + "(\\k<a>)" * n + "(?<=" + "".join("(?%d)" % (n + i + 1) for i in range(n)) + "y)b"
    return pat(d, p, "--features", "all")

def wmbref(n, d):
    return pat(d, "(?J)" + "(?<a>x)" * n + "(?<w>" + "(?:\\k<a>c)" * n + ")(?<=(?&w)y)b", "--features", "all")

def brefmark(n, d):
    return pat(d, "(?J)(z)(?:q" + "(?<a>x)" * n + "(?<b>x)" * n + "(?:\\k<a>\\k<b>)" * n + "){0}b", "--features", "all", *BIG)

def subst(n, d, fmt):
    w(d, "t", "".join(fmt % i for i in range(n)))
    return ["--features", "subst-extended", "--subst-file", d + "/t", "-o", d + "/o.c"]

def st_ref(n, d): return subst(n, d, "${n%d}")
def st_intern(n, d): return subst(n, d, "${!n%d}")

def meas(n, d, kind):
    cards = ["kit\tbeta\t1\tform\tratio\tx\t-\t5\t5\tr\t30000\t-\t-"]
    rows = ["kit.beta.WALK\tratio\t1000000\t1\t1\t25\tmeasured\t-\t-\t-\t-\tunit"]
    cells = []
    if kind in ("cells", "ids"):
        cells = ["c%07d\tg%d\ta\t64\t1\t25\t1\t1" % (i, i) for i in range(n)]
    if kind == "cards":
        cards += ["kit\tq%d\t1\tform\tratio\tx\t-\t5\t5\tr\t30000\t-\t-" % i for i in range(n)]
        rows += ["kit.q%d.WALK\tratio\t1\t1\t1\t25\tmeasured\t-\t-\t-\t-\tr" % i for i in range(n)]
    if kind == "ids":
        cards.append("kit\tg\t1\tform\tratio\tx\t-\t5\t5\tr\t30000\t-\t-")
        rows += ["kit.g.f%d\tratio\t1\t1\t1\t25\tderived\tinterp-log2\tc%07d\t-\t-\tr" % (i, n - 1) for i in range(n)]
    head = dict(format="1", id="fx", rev="1", isa="x86-64", tier="scratch", composite="0", members="",
                unit_key="kit.beta.WALK", method="m", run="r", box="b", compiler="c", libc="",
                code_commit="1", counters="x", partial="0", rows=str(len(rows)), values_digest="0" * 16)
    head["class"] = "x86_64/x"
    text = "#section header\n#key\tvalue\n" + "".join("%s\t%s\n" % kv for kv in head.items())
    text += "#section cards\n#owner\tquantity\tver\tdims\tunit\tsubject\tlengths\tlaunches\trounds\taa_rule\tgate_e6\tenv\tdeps\n" + "\n".join(cards) + "\n"
    text += "#section rows\n#key\tunit\tvalue_e6\tabs_ns_e6\tnoise_e6\tn\tstatus\tderivation\tinputs\tdeps\ttags\tsource\n" + "\n".join(rows) + "\n"
    if cells:
        text += "#section cells\n#cell\tgroup\tarm\tlength\tlaunch\tround\tns_e6\n" + "".join("c%07d\tg%d\ta\t64\t1\t25\t1\n" % (i, i) for i in range(n))
    p = w(d, "fx.tsv", text)
    text = text.replace("0" * 16, ks_ref.digest(ks_ref.load(p)))
    w(d, "fx.tsv", text)
    return ["--list-measurements=" + p]

def cells(n, d): return meas(n, d, "cells")
def cards(n, d): return meas(n, d, "cards")
def ids(n, d): return meas(n, d, "ids")

def vmcls(n, d):             # n distinct byte classes
    ps = []
    for i in range(n):
        a, b = divmod(i, 90)
        ps.append("[\\x%02x\\x%02x\\x%02x]" % (1 + a % 80, 90 + b, 181 + (i // 8100)))
    return pat(d, "(x)\\1" + "".join(ps), "--features", "all", *BIG)

def vmwcls(n, d):
    return pat(d, "(x)\\1" + "".join("[\\x{%x}\\x{%x}]" % (0x100 + 2 * i, 0x20000 + 3 * i) for i in range(n)), "--features", "all", "-e", "utf8", *BIG)

def vars_(n, d):
    return pat(d, "".join("${v%d}" % i for i in range(n)), "--features", "all", *BIG)

def macros(n, d):
    w(d, "e.rxt", "pattern " + "".join("(?<g%d>a)" % i for i in range(n)) + "(?C`c: return RX_PASS;`)\n")
    return ["--features", "all", "--allow-code=c", *BIG, d + "/e.rxt", "-o", d + "/o.c"]

SHAPES = {"lc_sites": (lc_sites, 250), "lc_onefile": (lc_onefile, 500), "lc_clique": (lc_clique, 40),
          "width": (width, 500), "wmbref": (wmbref, 2000), "brefmark": (brefmark, 2000),
          "st_ref": (st_ref, 2000), "st_intern": (st_intern, 1000), "cells": (cells, 2000),
          "cards": (cards, 2000), "ids": (ids, 2000), "vmcls": (vmcls, 2000),
          "vmwcls": (vmwcls, 1000), "vars": (vars_, 1000), "macros": (macros, 1000)}

def run(pcrec, work, name, n):
    fn, _ = SHAPES[name]
    d = tempfile.mkdtemp(dir=work)
    ops = fn(n, d)
    r = subprocess.run(["perf", "stat", "-x", ",", "-e", "instructions:u", "-o", d + "/perf", "--",
                        "timeout", "120", pcrec] + ops, capture_output=True, text=True, cwd=d)
    ins = [l.split(",")[0] for l in open(d + "/perf") if "instructions" in l]
    return r.returncode, int(ins[0]) / 1e6 if ins and ins[0].isdigit() else -1, r.stderr.strip()[:110]

pcrec, work = os.path.abspath(sys.argv[1]), sys.argv[2]
for name in sys.argv[3:] or SHAPES:
    base = SHAPES[name][1]
    res = [run(pcrec, work, name, base * k) for k in (1, 2, 4)]
    print("%-11s n=%-5d %s  rc=%s  %s" % (name, base, " / ".join("%.0f" % r[1] for r in res),
          ",".join(str(r[0]) for r in res), res[0][2]), flush=True)
