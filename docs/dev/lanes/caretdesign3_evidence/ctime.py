"""ctime.py BINDIR SWEEP.tsv ENC OLD NEW -- instructions of one compile (perf stat), of every pattern that changes its search and of the patterns that do not fit."""
import sys, subprocess, re, os, statistics
B, F, ENC, old, new = sys.argv[1:]; o = os.environ["TMPDIR"] + "/ct.%d.c" % os.getpid()
P = [l.rstrip("\n").split("\t")[5] for l in open(F, encoding="latin1") if l.split("\t")[0] == "ordinary" and "new" in l.split("\t")[1].split(",")]
def cost(c, p, *x):
    r = subprocess.run(["perf", "stat", "-x,", "-e", "instructions:u", "timeout", "60", B + "/" + c, "-p", "rx", "--features", "all", "-e", ENC, "-o", o, *x, "--pattern", p.encode("latin1")], capture_output=True, text=True, errors="replace")
    m = re.search(r"^(\d+),,instructions", r.stderr, re.M); return int(m[1]) if m else 0
R = []
for p in P:
    a, b = cost(old, p), cost(new, p)
    if a and b: R.append((b / a, a, b, p))
R.sort(); v = [x[0] for x in R]
print(ENC, len(R), "patterns: median %.2f, largest %.2f" % (statistics.median(v), v[-1]), "over 1.5:", sum(x > 1.5 for x in v))
for r in R[-4:]: print("  %.2f  %.1f M -> %.1f M  %s" % (r[0], r[1] / 1e6, r[2] / 1e6, r[3][:90]))
for p, *x in ((r"^[ab]{14}a[ab]*c|d",), (r"^[ab]{14}a[ab]*c|d", "--engine=dfa"), (r"(?:^|a)(?=[ab]{10}\d)\w+z",), (r"(?:^|x)[ab]*a[ab]{12}c",), (r"^a\z|(?m)(?:^|x)[ab]*a[ab]{11}\z",), (r"(?:^|\s)\p{L}+\d",)):
    a, b = cost(old, p, *x), cost(new, p, *x); print("  does not fit: %.2f  %.1f M -> %.1f M  %s %s" % (b / max(1, a), a / 1e6, b / 1e6, p, " ".join(x)))
