#!/usr/bin/env python3
"""realcensus.py -- lane predblow1: DFA sizes of the repository's REAL patterns.

Every distinct (pattern, encoding, -i) block of tests/**/*.rxt is compiled ONCE by the
main tree's build/pcrec (read-only run; --features all --no-captures, the pure-DFA view; default
engine auto), under scripts/watchdog. Per artifact it records the engine, the
engine_why stamp, and each TABLE-form machine's state count (next_state cells /
byte classes). Machines emitted without a table (computed-goto) are not counted:
the max over table machines is a LOWER bound on the artifact's largest machine.

Run: python3 -I -B realcensus.py OUT.tsv [JOBS]   (prints the summary; exit 0)
"""
import glob
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PCREC = "/home/pcrec/projects/pcrec/build/pcrec"
WATCHDOG = os.path.join(ROOT, "scripts", "watchdog")
SCR = os.path.join(os.environ.get("PCREC_TMPDIR", "/var/tmp/pcrec-" + os.environ.get("USER", "pcrec")),
                   "scratch", "predblow1", "real")
os.makedirs(SCR, exist_ok=True)


def blocks():
    seen, skipped = {}, {"pattern-esc": 0, "flags-other": 0}
    for f in sorted(glob.glob(os.path.join(ROOT, "tests", "**", "*.rxt"), recursive=True)):
        rel = os.path.relpath(f, ROOT)
        cur = None
        for line in open(f, encoding="latin-1"):
            line = line.rstrip("\n")
            if line.startswith("pattern-esc "):
                skipped["pattern-esc"] += 1
                cur = None
                continue
            if line.startswith("pattern "):
                if cur: seen.setdefault(key(cur), rel)
                cur = dict(p=line[len("pattern "):], enc="byte", fl="")
                continue
            if cur is None:
                continue
            if line.startswith("encoding "):
                cur["enc"] = line.split()[1]
            elif line.startswith("flags "):
                cur["fl"] = line.split(None, 1)[1].strip()
        if cur: seen.setdefault(key(cur), rel)
    out = []
    for (p, enc, fl), rel in seen.items():
        if set(fl) - {"i"}:
            skipped["flags-other"] += 1
            continue
        out.append((p, enc, fl, rel))
    return out, skipped


def key(c):
    return (c["p"], c["enc"], c["fl"])


def one(arg):
    i, (p, enc, fl, rel) = arg
    o = os.path.join(SCR, "r%d.c" % i)
    cmd = [WATCHDOG, "-s", "60", "-m", "3g", "-S", "predblow1-real", "--", PCREC, "--features", "all", "--no-captures", "-e", enc,
           "-o", o, "--pattern", p] + (["-i"] if "i" in fl else [])
    pr = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    row = dict(i=i, p=p, enc=enc, fl=fl, src=rel, rc=pr.returncode, engine="-", why="-", mach={}, err="")
    if pr.returncode == 0 and os.path.exists(o):
        t = open(o, errors="replace").read()
        m = re.search(r'#define RX_ENGINE "(\w+)"', t)
        row["engine"] = m.group(1) if m else "?"
        m = re.search(r'\.engine_why = (NULL|"(?:[^"\\]|\\.)*")', t)
        row["why"] = m.group(1) if m else "?"
        for m in re.finditer(r'static const unsigned (?:char|short|int) rx_(\w+?)_byte_class\[256\] = \{([^}]*)\}', t):
            ncls = max(int(x) for x in re.findall(r"\d+", m.group(2))) + 1
            n = re.search(r"rx_%s_next_state\[(\d+)\]" % m.group(1), t)
            if n:
                row["mach"][m.group(1)] = int(n.group(1)) // ncls
    else:
        row["err"] = (pr.stderr.strip().splitlines() or [""])[-1][:160]
    for f in (o, o[:-2] + ".h"):
        if os.path.exists(f):
            os.remove(f)
    return row


def main():
    outp = sys.argv[1]
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    bl, skipped = blocks()
    with ThreadPoolExecutor(jobs) as ex:
        rows = list(ex.map(one, enumerate(bl)))
    with open(outp, "w") as fo:
        fo.write("i\tenc\tflags\trc\tengine\tmaxstates\tmachines\twhy\tsrc\tpattern\terr\n")
        for r in rows:
            mx = max(r["mach"].values()) if r["mach"] else 0
            fo.write("\t".join(str(x) for x in (r["i"], r["enc"], r["fl"] or "-", r["rc"], r["engine"], mx,
                                                ",".join("%s=%d" % kv for kv in sorted(r["mach"].items())) or "-",
                                                r["why"], r["src"], r["p"].replace("\t", "\\t"), r["err"])) + "\n")
    # summary
    print("realcensus: %d distinct (pattern, encoding, -i) blocks compiled; skipped %s" % (len(rows), skipped))
    ok = [r for r in rows if r["rc"] == 0]
    print("  compiled rc=0: %d; refused or failed: %d" % (len(ok), len(rows) - len(ok)))
    bins = [(0, 0), (1, 9), (10, 99), (100, 999), (1000, 9999), (10000, 31999), (32000, 10 ** 9)]
    for lo, hi in bins:
        n = sum(1 for r in ok if lo <= (max(r["mach"].values()) if r["mach"] else 0) <= hi)
        print("  largest table machine %6d..%-10d: %5d" % (lo, hi, n))
    over = [r for r in ok if "overflow" in r["why"]]
    print("  engine=vm by DFA overflow (the state cap): %d" % len(over))
    whys = {}
    for r in ok:
        if r["engine"] != "dfa":
            w = re.sub(r" at pattern offset \d+", "", r["why"])
            w = re.sub(r">\d+ states", ">N states", w)
            whys[w] = whys.get(w, 0) + 1
    print("  engine != dfa, by reason:")
    for w, n in sorted(whys.items(), key=lambda kv: -kv[1])[:15]:
        print("    %5d  %s" % (n, w[:110]))
    print("  the 25 largest table machines among compiled patterns:")
    big = sorted(ok, key=lambda r: -(max(r["mach"].values()) if r["mach"] else 0))[:25]
    for r in big:
        print("    %6d  %-5s %-2s %-40s %s" % (max(r["mach"].values()) if r["mach"] else 0, r["enc"], r["fl"],
                                         r["src"][:40], r["p"][:90]))
    print("  the overflowed patterns:")
    for r in over[:40]:
        print("    %-5s %-2s %-40s %s" % (r["enc"], r["fl"], r["src"][:40], r["p"][:100]))
    fails = [r for r in rows if r["rc"] != 0]
    errs = {}
    for r in fails:
        e = re.sub(r"\d+", "N", r["err"])[:90]
        errs[e] = errs.get(e, 0) + 1
    print("  failed/refused compiles by message:")
    for e, n in sorted(errs.items(), key=lambda kv: -kv[1])[:12]:
        print("    %5d  %s" % (n, e))


if __name__ == "__main__":
    main()
