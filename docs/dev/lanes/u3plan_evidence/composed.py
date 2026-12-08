#!/usr/bin/env python3
"""u3rev9: [LOOK-MERGE]'s owner observation (2026-12-05): the size of a COMPOSED
family (layered / merged bounded lookarounds, predicate-shaped), with the bytes
broken down into DFA state tables, product tables and code. D = build/pcrec,
L = build/pcrec-harness --harness=product; D/art.c and L/art.c (two dirs, one
basename). instructions:u by perf, one run per arm. Scratch only (OUTDIR)."""
import os, re, subprocess, sys
W = os.environ["W"]; OUT = os.environ["OUTDIR"]

BEHIND = ["(?<=[a-z]{3})", "(?<!x[0-9])", "(?<=[a-m][a-z]{2})", "(?<![A-Z]{2})"]
AHEAD = ["(?=[a-z0-9]{4})", "(?![aeiou]{3})", "(?=[a-z0-9]{2}[a-z])", "(?!\\d{3})"]
CORE = "[a-z0-9]{2,6}"


def layered(k):
    """k overlays, alternating behind/ahead, around one consumed core (all
    satisfiable together: no overlay contradicts another)."""
    b = [BEHIND[i // 2] for i in range(0, k, 2)]
    a = [AHEAD[i // 2] for i in range(1, k, 2)]
    return "".join(b) + CORE + "".join(a)


def merged(k):
    """k positive fixed lookbehinds overlaid at one end, each one character wider
    ([LOOK-MERGE] case (1), the owner's `c(?<=abc)y(?<=xabcy)` shape grown)."""
    lits = "abcdefgh"
    return "y" + "".join("(?<=%sy)" % lits[8 - i - 1:8] for i in range(1, k + 1))


def predicate(k):
    """k word-shaped clauses, each `(?<!\\w)word(?!\\w)` bounded, ORed (a predicate's
    keyword set with its context)."""
    words = ["alpha", "beta", "gamma", "delta", "eps", "zeta", "eta", "theta"]
    return "|".join("(?<![\\w$])%s(?=\\s{1,3}\\d{2})" % w for w in words[:k])


FAMILIES = [("layered", layered, range(1, 9)), ("merged", merged, range(1, 8)), ("predicate", predicate, range(1, 9))]
STATE = re.compile(r"_(next_state|byte_class|is_accepting|end_view)$")
PROD = re.compile(r"(prime_|primed|twin|dist|resolve|adist)")


def breakdown(path):
    data = open(path, "r", encoding="latin-1").read()
    st = pr = ot = 0
    for m in re.finditer(r"(?m)^[ \t]*(?:static )?(?:const )?[a-z0-9_ ]+? (rx_[A-Za-z0-9_]+)\[[^\]]*\](?:\[[^\]]*\])? *= *\{", data):
        end = data.find("};", m.end())
        n = (end + 2 if end >= 0 else len(data)) - m.start()
        name = re.sub(r"\d+$", "", m.group(1))
        if PROD.search(name): pr += n
        elif STATE.search(name): st += n
        else: ot += n
    return len(data), st, pr, ot, len(data) - st - pr - ot


def arm(lever, pat, d):
    os.makedirs(d, exist_ok=True); o = os.path.join(d, "art.c")
    b = W + ("/build/pcrec-harness" if lever else "/build/pcrec")
    a = [b, "--features", "all", "-p", "rx"] + (["--harness=product"] if lever else []) + ["-o", o, "--pattern", pat]
    r = subprocess.run(["nice", "-n", "19", "perf", "stat", "-x", ",", "-e", "instructions:u", "--"] + a,
                       capture_output=True, text=True, timeout=900)
    ins = ""
    for l in r.stderr.split("\n"):
        f = l.split(",")
        if len(f) > 2 and f[2].startswith("instructions"): ins = f[0]
    if r.returncode or not os.path.exists(o):
        return ins, "REFUSED", (0, 0, 0, 0, 0)
    eng = re.search(r'#define RX_ENGINE "([a-z]+)"', open(o, encoding="latin-1").read())
    return ins, eng.group(1) if eng else "?", breakdown(o)


print("family\tk\tD_ins\tD_eng\tD_bytes\tL_ins\tL_eng\tL_bytes\tL_state_tables\tL_product_tables\tL_other_data\tL_code\tpattern")
for fam, fn, ks in FAMILIES:
    for k in ks:
        p = fn(k); d = os.path.join(OUT, "%s%d" % (fam, k))
        di, de, db = arm(False, p, os.path.join(d, "D"))
        li, le, lb = arm(True, p, os.path.join(d, "L"))
        print("\t".join(map(str, [fam, k, di, de, db[0], li, le, lb[0], lb[1], lb[2], lb[3], lb[4], p])), flush=True)
