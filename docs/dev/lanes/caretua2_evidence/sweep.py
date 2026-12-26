#!/usr/bin/env python3
"""sweep.py BIN ENC OPTS [corpus|gen] [--shard I/N] [--every K] [--facts] -- U-A2's bar, one arm.

BIN holds old/ (the tree before the unit) and new/ (with it): pcrec and pcrec-harness. For every pattern:
  plain: new/pcrec against old/pcrec: C text, header, exit code, stderr.
  lever: new/pcrec-harness --harness=first-run-over against old/pcrec, the same four, the lever's own
         FIRSTRUN lines taken out of stderr and counted by (part, end, row).
--facts compares `--emit-facts=ENC` and `--emit-ir` listings too, in both comparisons.
`corpus` is every pattern of tests/ and of the bench's realistic lists (reread_evidence/census.py), `gen` is
6,000 patterns drawn from a fixed seed. OPTS is one word of pcrec options, comma-separated, or `-`.
A stderr that differs only by a warning said twice (a compound's part, compiled in both runs) is counted apart."""
import collections, os, random, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../reread_evidence")
import census

av = sys.argv[1:]; facts = "--facts" in av; av = [a for a in av if a != "--facts"]
shard, every = (0, 1), 1
if "--shard" in av: i = av.index("--shard"); shard = tuple(int(x) for x in av[i + 1].split("/")); del av[i:i + 2]
if "--every" in av: i = av.index("--every"); every = int(av[i + 1]); del av[i:i + 2]
BIN, ENC, OPTS, POP = av; OPTS = [] if OPTS == "-" else OPTS.split(",")
TMP = tempfile.mkdtemp(prefix="ua2.", dir=os.environ["TMPDIR"]); loc = threading.local()


def generated(n=6000):
    r = random.Random(20261225)
    atom = ["a", "b", "x", "[ab]", "[^a]", "\\d", "\\w", "\\s", ".", "\\p{L}", "\\p{Lu}", "[a-z]", "(?:ab|cd)", "(a|b)", "(?i)k", "\\b", "(?=a)", "(?<=b)", "(?!c)", "é"]
    head = ["", "", "^", "(?m)^", "(?:^|x)", "(?:^|\\s)", "(?:^|[ab]*a)", "(?m)(?:^|b)", "\\A"]
    tail = ["", "", "", "$", "\\z", "(?m)$", "\\b"]
    rep = lambda: r.choice(["", "", "", "*", "+", "?", "*?", "++", "{2,%d}" % r.randint(3, 9), "{%d}" % r.choice([3, 8, 12, 14, 20, 50, 200])])
    def seq(d):
        out = ""
        for _ in range(r.randint(1, 4)):
            if d and r.random() < .3:
                out += r.choice(["(", "(?:", "(?>"]) + "|".join(seq(d - 1) for _ in range(r.randint(1, 3))) + ")" + rep()
            else: out += r.choice(atom) + rep()
        return out
    seen = collections.OrderedDict()
    while len(seen) < n: seen[r.choice(head) + seq(2) + r.choice(tail)] = 1
    return list(seen)


def run(exe, extra, p):
    if not hasattr(loc, "d"): loc.d = tempfile.mkdtemp(dir=TMP)
    base = ["timeout", "60", BIN + "/" + exe, "-p", "rx", "--features", "all", "-e", ENC] + OPTS + extra
    pat = ["--pattern", p]
    f = loc.d + "/rx.c"
    for x in (f, loc.d + "/rx.h"):
        with open(x, "w"): pass
    r = subprocess.run(base + ["-o", f] + pat, capture_output=True)
    out = [r.returncode, open(f, "rb").read(), open(loc.d + "/rx.h", "rb").read(), r.stdout]
    err = r.stderr.split(b"\n")
    n = len(err)      # the lever's lines past here are a listing's, not the artifact's
    if facts:
        for l in (["--emit-facts=" + ENC], ["--emit-ir"]):
            q = subprocess.run(base + l + pat, capture_output=True)
            out += [q.returncode, q.stdout]
            err += q.stderr.split(b"\n")
    fr = [l.decode() for l in err[:n] if l.startswith(b"FIRSTRUN\t")]
    return out, [l for l in err if not l.startswith(b"FIRSTRUN\t")], fr


def one(p):
    p = p.encode("latin1") if POP == "corpus" else p.encode()
    o, oe, _ = run("old/pcrec", [], p)
    n, ne, _ = run("new/pcrec", [], p)
    l, le, fr = run("new/pcrec-harness", ["--harness=first-run-over"], p)
    v = "same"
    if le != oe:
        keep = list(dict.fromkeys(le)); v = "warning twice" if keep == list(dict.fromkeys(oe)) and all(b"warning" in x for x in le if le.count(x) > oe.count(x)) else "STDERR"
    return p, (n == o and ne == oe), ("OUTPUT" if l != o else v), o[0], fr


pop = [p for p, _ in census.population(None)] if POP == "corpus" else generated()
pop = pop[::every][shard[0]::shard[1]]
t0 = time.time(); plain = lever = 0; tally = collections.Counter(); rcs = collections.Counter(); touched = 0; bad = []
with ThreadPoolExecutor(int(os.environ.get("JOBS", "1"))) as ex:
    for p, same, lv, rc, fr in ex.map(one, pop):
        rcs[rc] += 1
        if not same: plain += 1; bad.append(("plain", p))
        if lv in ("OUTPUT", "STDERR"): lever += 1; bad.append(("lever " + lv, p))
        tally["stderr: " + lv] += 1
        own = [f for f in fr if f.startswith("FIRSTRUN\t-\t")]
        if own and rc == 0: touched += 1
        for f in fr: tally[("part " if f not in own else "") + " ".join(f.split("\t")[2:]) + (" (refused today)" if rc else "")] += 1
print("%s %s %s%s: %d patterns, exit codes %s, %.0f s" % (POP, ENC, " ".join(OPTS) or "default", " +facts,ir" if facts else "", len(pop), dict(rcs), time.time() - t0))
print("  first run ended or held on %d patterns that compile" % touched)
for k, n in sorted(tally.items()): print("  %-46s %d" % (k, n))
for k, p in bad[:40]: print("  DIFFERENT", k, p[:160])
print("SWEEP COMPLETE: %d patterns, differ plain=%d lever=%d" % (len(pop), plain, lever))
sys.exit(1 if plain or lever else 0)
