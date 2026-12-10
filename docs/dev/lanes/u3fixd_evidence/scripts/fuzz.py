import random, re, subprocess, sys
pat, alpha, binv, N, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
rnd = random.Random(seed); rx = re.compile(pat)
toks = alpha.split(",") if "," in alpha else list(alpha)
subs = ["".join(rnd.choice(toks) for _ in range(rnd.randint(0, 12))) for _ in range(N)]
# bias: splice the pattern's literal pieces in
out = subprocess.run([binv], input="\n".join(subs) + "\n", capture_output=True, text=True).stdout.split("\n")
bad = 0; matched = 0
for s, o in zip(subs, out):
    m = rx.search(s); exp = "%d %d" % m.span() if m else "-"
    matched += m is not None
    if o != exp:
        bad += 1
        if bad <= 3: print("DIFF", repr(s), "got", o, "want", exp)
mv = [l for l in out if l.startswith("moves ")]
print("records %d matching %d differing %d%s" % (N, matched, bad, ("; re-entry moves " + mv[0][6:]) if mv else ""))
