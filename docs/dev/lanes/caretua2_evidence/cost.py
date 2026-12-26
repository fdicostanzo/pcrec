#!/usr/bin/env python3
"""cost.py BIN [every] -- what a compile costs: user instructions and peak memory of old/pcrec, new/pcrec and
new/pcrec-harness --harness=first-run-over, over every K-th pattern of the corpus and the realistic lists."""
import os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../reread_evidence")
import census
B = sys.argv[1]; K = int(sys.argv[2]) if len(sys.argv) > 2 else 16
D = tempfile.mkdtemp(prefix="cost.", dir=os.environ["TMPDIR"])
ARMS = (("old", ["old/pcrec"]), ("new", ["new/pcrec"]), ("lever", ["new/pcrec-harness", "--harness=first-run-over"]))
WIT = {"byte": [r"[ab]*a[ab]{12}c", r"^(?:(?:a|b)*a(?:a|b){20})?$"], "utf8": [r"\p{N}\p{L}\p{Lu}", r"(?:\p{L}{1,50} ){3}"]}


def cost(cmd, enc, p):
    r = subprocess.run(["perf", "stat", "-x,", "-e", "instructions:u", "/usr/bin/time", "-f", "RSS %M", B + "/" + cmd[0]] + cmd[1:] +
                       ["-p", "rx", "--features", "all", "-e", enc, "-o", D + "/o.c", "--pattern", p.encode("latin1")], capture_output=True)
    e = r.stderr.decode("latin1")
    return int(re.search(r"^(\d+),[^,]*,instructions", e, re.M)[1]), int(re.search(r"^RSS (\d+)", e, re.M)[1])


for enc in ("byte", "utf8"):
    pop = [p for p, _ in census.population(None)][::K]
    rows = [[cost(c, enc, p) for _, c in ARMS] for p in pop]
    for i, (name, _) in enumerate(ARMS):
        ratio = sorted(r[i][0] / r[0][0] for r in rows); n = len(ratio)
        print("%s %-5s %d patterns: %.4f G instructions; against old median %.4f, 99th %.4f, most %.4f; peak memory sum %.1f MB, most %.1f MB" %
              (enc, name, n, sum(r[i][0] for r in rows) / 1e9, ratio[n // 2], ratio[n * 99 // 100], ratio[-1], sum(r[i][1] for r in rows) / 1024, max(r[i][1] for r in rows) / 1024))
    for p in WIT[enc]:
        print("  witness", p, " ".join("%s %.1f M / %.1f MB" % (a, *(lambda c: (c[0] / 1e6, c[1] / 1024))(cost(c, enc, p))) for a, c in ARMS))
print("COST COMPLETE")
