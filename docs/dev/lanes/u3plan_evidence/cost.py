#!/usr/bin/env python3
"""u3plan: compile instructions:u (perf, -r 1), DEF vs LEV, for the vm->dfa movers
of movers.tsv plus the named design witnesses. Also each pattern's max lookaround
body width (sre getwidth, TEXT, characters; None if unparsable or unbounded)."""
import csv, os, sys, subprocess, re, warnings
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings("ignore")
try:
    import re._parser as sp
except ImportError:
    import sre_parse as sp

W = os.environ["W"]; OUT = os.environ["OUTDIR"]
os.makedirs(OUT, exist_ok=True)


def r161(rep):
    alts = "|".join("%s(?<=%s%s{1,250})" % (chr(ord('n') + i), chr(ord('a') + i), chr(ord('n') + i)) for i in range(13))
    return "(?:%s){%d}" % (alts, rep)


WITNESS = [("w:r161rep1", r161(1), ""), ("w:r161rep2", r161(2), ""), ("w:r161rep5", r161(5), ""),
           ("w:r161rep10", r161(10), ""), ("w:(?<=ab{64})b*", "(?<=ab{64})b*", ""),
           ("w:(?<!e-acute)\\w+ utf8 ucp", "(?<!é)\\w+", "utf8ucp"),
           ("w:(?<=ab{32})b*", "(?<=ab{32})b*", ""), ("w:(?<=ab{36})b*", "(?<=ab{36})b*", ""),
           ("w:x(?=y{300})", "x(?=y{300})", "")]


def maxw(pat):
    """max width (chars) over lookaround bodies; -1 unparsable; 65535+ unbounded."""
    try:
        p = sp.parse(pat)
    except Exception:
        return -1
    best = [0]

    def walk(seq):
        for op, av in seq:
            n = str(op)
            if n in ("ASSERT", "ASSERT_NOT"):
                w = av[1].getwidth()[1]
                best[0] = max(best[0], w)
                walk(av[1])
            elif n == "SUBPATTERN":
                walk(av[-1])
            elif n == "BRANCH":
                for b in av[1]:
                    walk(b)
            elif n in ("MAX_REPEAT", "MIN_REPEAT", "POSSESSIVE_REPEAT"):
                walk(av[2])
            elif n == "ATOMIC_GROUP":
                walk(av)
    walk(p)
    return best[0]


def perf(lever, pat, enc, fl, tag):
    b = os.path.join(W, "build/pcrec-harness" if lever else "build/pcrec")
    a = [b, "--features", "all", "-p", "rx"]
    if lever:
        a.append("--harness=product")
    if "i" in fl:
        a.append("-i")
    if enc in ("utf8", "utf-8") or "u" in fl or "utf8" in fl:
        a += ["-e", "utf8"]
    if "ucp" in fl:
        a.append("--ucp")
    o = os.path.join(OUT, "%s_%d.c" % (tag, lever))
    a = [x.encode() for x in a] + [b"-o", o.encode(), b"--pattern", pat]
    try:
        r = subprocess.run([b"perf", b"stat", b"-x", b",", b"-e", b"instructions:u", b"--"] + a,
                           capture_output=True, timeout=600)
    except subprocess.TimeoutExpired:
        return "TIMEOUT", 0, "TIMEOUT"
    ins = ""
    for l in r.stderr.decode("utf8", "replace").split("\n"):
        f = l.split(",")
        if len(f) > 2 and f[2].startswith("instructions"):
            ins = f[0]
    n = os.path.getsize(o) if os.path.exists(o) else 0
    eng = ""
    if n:
        m = re.search(rb'#define RX_ENGINE "([a-z]+)"', open(o, "rb").read())
        eng = m.group(1).decode() if m else ""
    for x in (o, o[:-2] + ".h"):
        if os.path.exists(x):
            os.remove(x)
    return ins, n, eng if r.returncode == 0 else "REFUSED(%d)" % r.returncode


def job(item):
    tag, pat, enc, fl, src = item
    d = perf(0, pat, enc, fl, tag)
    l = perf(1, pat, enc, fl, tag)
    try:
        ps = pat.decode("utf8") if enc in ("utf8", "utf-8") else pat.decode("latin-1")
    except Exception:
        ps = pat.decode("latin-1")
    w = maxw(ps)
    return "\t".join(map(str, [tag, src, enc, fl, w, d[0], d[1], d[2], l[0], l[1], l[2],
                               pat.decode("latin-1").encode("unicode_escape").decode()[:200]]))


def main():
    items = []
    for r in csv.DictReader(open(sys.argv[1]), delimiter="\t"):
        if not r["idx"].isdigit():
            continue
        if r["D_RX_ENGINE"] == "vm" and r["L_RX_ENGINE"] == "dfa":
            pat = r["pattern_esc"].encode().decode("unicode_escape").encode("latin-1")
            items.append(("m" + r["idx"], pat, r["enc"], r["flags"], r["src"]))
    for tag, pat, fl in WITNESS:
        items.append((tag, pat.encode("utf8"), "utf8" if "utf8" in fl else "", fl, "witness"))
    print("tag\tsrc\tenc\tflags\tmaxw\tD_ins\tD_bytes\tD_eng\tL_ins\tL_bytes\tL_eng\tpattern")
    with ThreadPoolExecutor(int(os.environ.get("PROCS", "8"))) as ex:
        for line in ex.map(job, items):
            print(line, flush=True)


if __name__ == "__main__":
    main()
