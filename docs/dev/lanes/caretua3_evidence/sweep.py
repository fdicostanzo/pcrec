#!/usr/bin/env python3
"""sweep.py BIN ENC OPTS OUT.tsv [corpus|FILE] [--facts] [--every K] -- U-A3's bar, one arm.

BIN holds old/ (the tree before the unit) and new/ (with it): pcrec and pcrec-harness. For every pattern:
  off: new/pcrec against old/pcrec: C text, header, exit code, stdout, stderr; --facts adds the
       `--emit-facts` and `--emit-ir` listings.
  on:  new/pcrec-harness --harness=one-pass-caret against new/pcrec: does the C text move, is a pattern
       refused only by the lever, is a line of stderr said more often than the shipped artifact's compile says it.
Each pattern the lever touches is a line of OUT.tsv: moved/ended by/-, stamps today, stamps under the lever, pattern
(six columns, as orc.py and price.py read them). `corpus` is every pattern of tests/ and of the bench's realistic lists
(reread_evidence/census.py); FILE holds one hex pattern a line (gen.py). OPTS is comma-separated pcrec options, or `-`."""
import collections, os, re, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../reread_evidence")
import census
av = sys.argv[1:]; facts = "--facts" in av; av = [a for a in av if a != "--facts"]; every = 1
if "--every" in av: i = av.index("--every"); every = int(av[i + 1]); del av[i:i + 2]
BIN, ENC, OPTS, OUT, POP = av; OPTS = [] if OPTS == "-" else OPTS.split(",")
TMP = tempfile.mkdtemp(prefix="ua3.", dir=os.environ["TMPDIR"]); loc = threading.local()
K = ("ENGINE", "DFA_SCAN", "DFA_PREFILTER", "REQ_WHY", "REQ_RUN", "COMPOUND", "DFA_MATCH")


def run(exe, extra, p, lists=False):
    if not hasattr(loc, "d"): loc.d = tempfile.mkdtemp(dir=TMP)
    base = ["timeout", "60", BIN + "/" + exe, "-p", "rx", "--features", "all", "-e", ENC] + OPTS + extra
    f = loc.d + "/rx.c"
    for x in (f, loc.d + "/rx.h"):
        with open(x, "w"): pass
    r = subprocess.run(base + ["-o", f, "--pattern", p], capture_output=True)
    out = [r.returncode, open(f, "rb").read(), open(loc.d + "/rx.h", "rb").read(), r.stdout]
    err = r.stderr
    if lists:
        for l in (["--emit-facts=" + ENC], ["--emit-ir"]):
            q = subprocess.run(base + l + ["--pattern", p], capture_output=True)
            out += [q.returncode, q.stdout]; err += q.stderr
    return out, err


def stamps(o):
    s = dict(re.findall(rb'#define RX_(\w+) "([^"\n]*)"', o[1]))
    return "/".join(s.get(k.encode(), b"-").decode() for k in K)


def one(p):
    p = p.encode("latin1")
    o, oe = run("old/pcrec", [], p, facts); n, ne = run("new/pcrec", [], p, facts)
    l, le = run("new/pcrec-harness", ["--harness=one-pass-caret"], p)
    same = n == o and ne == oe
    if facts: ne = run("new/pcrec", [], p)[1]
    le = [x for x in le.split(b"\n") if x]; fr = [x.decode() for x in le if x.startswith(b"FIRSTRUN\t")]
    le = [x for x in le if not x.startswith(b"FIRSTRUN\t")]; nl = [x for x in ne.split(b"\n") if x]
    end = "+".join(" ".join(f.split("\t")[2:]) for f in fr if f.startswith("FIRSTRUN\t-\t"))
    v = "refused" if l[0] and not n[0] else "compiles" if n[0] and not l[0] else "same" if l[1] == n[1] else "moved"
    twice = any(le.count(k) > max(1, nl.count(k)) for k in le)
    return p.decode("latin1"), same, v, end, stamps(n), stamps(l), n[0], twice, v == "same" and le != nl


pop = [p for p, _ in census.population(None)] if POP == "corpus" else [bytes.fromhex(l).decode("latin1") for l in open(POP)]
pop = pop[::every]; t0 = time.time(); off = []; bad = []; t = collections.Counter()
with open(OUT, "w", encoding="latin1") as f, ThreadPoolExecutor(int(os.environ.get("JOBS", "1"))) as ex:
    for p, same, v, end, a, b, rc, twice, err in ex.map(one, pop):
        if not same: off.append(p)
        if twice: bad.append(("said twice", p))
        if err: bad.append(("same artifact, other stderr", p))
        if v == "refused": bad.append(("refused by the lever only", p))
        t[v, end, "" if v != "moved" else a.split("/")[1] + " -> " + b.split("/")[1]] += 1
        if v == "moved" or end: f.write("\t".join((v, end or "-", "x", a, b, p)) + "\n")
print("%s %s %s%s: %d patterns, %.0f s" % (POP, ENC, " ".join(OPTS) or "default", " +facts,ir" if facts else "", len(pop), time.time() - t0))
for k, n in sorted(t.items()): print("  %6d " % n, *k, sep="\t")
for p in off[:40]: print("  OFF MOVED", p[:200])
for k, p in bad[:40]: print("  UNDER THE LEVER:", k, p[:200])
print("SWEEP COMPLETE: %d patterns, lever off differ=%d, lever on bad=%d" % (len(pop), len(off), len(bad)))
sys.exit(1 if off or bad else 0)
