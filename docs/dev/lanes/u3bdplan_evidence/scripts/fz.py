"""fz.py ART.c PAT TOKENS N SEED MAXTOK first|all [utf] : build ART.c with drvM.c, token-fuzz vs libpcre2 (kit oracle)."""
import random, subprocess, sys, os
art, pat, toks, N, seed, mx, mode = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
utf = len(sys.argv) > 8 and sys.argv[8] == "utf"
S = os.path.dirname(os.path.abspath(__file__)); K = os.environ.get("U3_ORACLE_DIR", S)
binp = art[:-2] + (".all" if mode == "all" else ".one")
cmd = ["gcc", "-O1", "-w", "-DART=\"%s\"" % art, "-o", binp, os.path.join(S, "drvM.c")] + (["-DALL"] if mode == "all" else [])
subprocess.run(cmd, check=True)
rnd = random.Random(seed)
tl = toks.split(",") if "," in toks else list(toks)
subs = ["".join(rnd.choice(tl) for _ in range(rnd.randint(0, mx))) for _ in range(N)]
subs = [s for s in subs if "\n" not in s]
inp = "\n".join(subs) + "\n"
p = subprocess.run([binp], input=inp.encode(), capture_output=True)
got = p.stdout.decode().split("\n"); st = p.stderr.decode().strip()
orc = os.path.join(K, "oracle_all" if mode == "all" else "oracle")
want = subprocess.run([orc, pat] + (["utf"] if utf else []), input=inp.encode(), capture_output=True).stdout.decode().split("\n")
bad = []; matched = 0
for s, g, w in zip(subs, got, want):
    matched += w != "-"
    if g != w: bad.append((len(s.encode()), s, g, w))
bad.sort()
print("N %d matched %d wrong %d | %s | maxlen %d%s" % (len(subs), matched, len(bad), st, max(len(s.encode()) for s in subs),
      (" | witness len min %d max %d" % (bad[0][0], bad[-1][0])) if bad else ""))
for b in bad[:3]: print("  DIFF %r got %s want %s" % (b[1], b[2], b[3]))
