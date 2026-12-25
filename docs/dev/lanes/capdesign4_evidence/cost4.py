#!/usr/bin/env python3
"""lane capdesign4: size and instructions of the two repairs on the patterns whose split has the edge (edge4.py): today,
A = the tie runs the anchored machine inside the body, B = the tie goes back to the full scan. Cells: search over short
matching texts (up to 40 per pattern) and over their 4 KB pumped forms. drv3.c is lane capdesign2's.
  TRIAL= python3 cost4.py pop.json edge.tsv OUTDIR > cost.tsv"""
import collections, itertools, json, math, os, re, subprocess, sys
import edge4 as G, ans4 as A
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../capdesign2_evidence/drv3.c")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../capdesign_evidence"))
os.environ.setdefault("BASE", os.environ["TRIAL"]); os.environ.setdefault("SCR", sys.argv[3])
import losses as L
P = json.load(open(sys.argv[1])); ids = [int(l.split("\t")[0]) for l in open(sys.argv[2]) if l.split("\t")[1] == "call" and l.split("\t")[4] == "split" and l.split("\t")[7] != "-"]
gm = lambda x: math.exp(sum(map(math.log, x)) / len(x)) if x else float("nan")
print("id\tpattern\tsize today A B\tshort: A/today B/today max(B/A)\t4KB: A/today B/today max(B/A)\tsame"); allr = collections.defaultdict(list)
for i in ids:
    tag, enc, fl, pat = P[i]; d = sys.argv[3]; u = enc == "utf8"
    ok = all(G.emit(pat, enc, fl, m, "%s/%s" % (d, p), p)[0] is not None for p, m in (("va", "today"), ("ta", "inline"), ("sa", "reloc")))
    if not ok: print(i, pat.encode("unicode_escape").decode(), "one mode refuses", sep="\t"); continue
    sz = []
    for p in ("va", "ta", "sa"):
        subprocess.run(["gcc", "-O2", "-w", "-c", p + ".c", "-o", p + ".o"], cwd=d, check=True)
        sz.append(sum(int(l.split()[1]) for l in subprocess.run(["size", "-A", d + "/" + p + ".o"], capture_output=True, text=True).stdout.split("\n") if l.startswith((".text", ".rodata", ".data"))))
    subprocess.run(["gcc", "-O2", "-w", "-I", d, D] + [d + "/%s.o" % p for p in ("va", "ta", "sa")] + ["-o", d + "/x"], check=True)
    H = L.oracle.Pcre2(pat.encode("latin1"), fl.replace("u", ""), u, 3); al = A.alpha(pat, u); W = []
    for n in range(1, 6):
        for t in itertools.product(al, repeat=n):
            if len(W) >= 40: break
            if t[-1] != b"\n" and b"\n" in al and len(W) % 4: continue
            t = b"".join(t); m = L.F.pmatch(H, t, 0, 0)
            if m and m[0][1] > m[0][0]: W.append(t)
    cs = [("short", w) for w in W]
    for w in W[-12:]:
        for a in range(len(w)):
            t = w[:a] + w[a:a + 1] * 4096 + w[a + 1:]
            if u and not L.F._valid(t): continue
            m = L.F.pmatch(H, t, 0, 0)
            if m and m[0][1] - m[0][0] > 4000: cs.append(("4k", t)); break
    q = subprocess.run([d + "/x"], input="".join("%s s 0 %s\n" % (n, t.hex()) for n, t in cs).encode(), capture_output=True)
    R = [l.split("\t") for l in q.stdout.decode().splitlines()]; out = [str(i), pat.encode("unicode_escape").decode(), "%d %d %d" % tuple(sz)]
    allr["size A/today"].append(sz[1] / sz[0]); allr["size B/today"].append(sz[2] / sz[0]); allr["size B/A"].append(sz[2] / sz[1])
    for n in ("short", "4k"):
        r = [(int(x[4]), int(x[5]), int(x[6])) for x in R if x[0] == n]
        if not r: out.append("-"); continue
        out.append("%.2f %.2f %.2f" % (gm([b / a for a, b, _ in r]), gm([c / a for a, _, c in r]), max(c / b for _, b, c in r)))
        allr[n + " A/today"].append(gm([b / a for a, b, _ in r])); allr[n + " B/today"].append(gm([c / a for a, _, c in r])); allr[n + " worst B/A"].append(max(c / b for _, b, c in r)); allr[n + " worst A/today"].append(max(b / a for a, b, _ in r)); allr[n + " worst B/today"].append(max(c / a for a, _, c in r))
    out.append("same" if len(R) == len(cs) and all(x[7] == "same" for x in R) else "DIFF rc=%d %d of %d" % (q.returncode, len(R), len(cs))); print("\t".join(out), flush=True)
for k, v in allr.items(): print("#", k, "n=%d mean %.2f median %.2f max %.2f" % (len(v), gm(v), sorted(v)[len(v) // 2], max(v)))
