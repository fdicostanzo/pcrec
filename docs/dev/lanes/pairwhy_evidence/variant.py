"""variant.py -- rival cause 2 for cell B, one change at a time to the emitted C (copies under the scratch; no source of pcrec is edited).
B (the order of the two tests after a hit).
  aswap   AFTER with the text test first, as BEFORE has it          bswap  BEFORE with the byte in front tested first, as AFTER has it"""
import os, subprocess, sys
import common as c, ctr
def rep(s, a, b, k=1): assert s.count(a) == k, (s.count(a), a); return s.replace(a, b)
def make(x, tag, edit):
    d = os.path.dirname(x); o = c.S + "var/" + os.path.basename(d) + "_" + tag; os.makedirs(o, exist_ok=True)
    open(o + "/rx.c", "w").write(edit(open(d + "/rx.c").read()))
    m = open(d + "/m.c").read(); open(o + "/m.c", "w").write(m); open(o + "/rx.h", "w").write(open(d + "/rx.h").read())
    subprocess.run(["gcc", "-O2", "-w", "-I" + o, o + "/m.c", "-o", o + "/x"], check=True); return o + "/x"
aswap = lambda s: rep(s, '(rx_mf1_s[rx_mf1_c - 1] == 98 || rx_mf1_s[rx_mf1_c - 1] == 120) && !memcmp(rx_mf1_s + rx_mf1_c, "cd", 2)', '!memcmp(rx_mf1_s + rx_mf1_c, "cd", 2) && (rx_mf1_s[rx_mf1_c - 1] == 98 || rx_mf1_s[rx_mf1_c - 1] == 120)')
bswap = lambda s: rep(s, '!memcmp(subject + cand, "cd", 2) && (cand >= 1 && (subject[cand - 1] == 98 || subject[cand - 1] == 120))', '(cand >= 1 && (subject[cand - 1] == 98 || subject[cand - 1] == 120)) && !memcmp(subject + cand, "cd", 2)')
V = {"B": [("aswap", 1, aswap), ("bswap", 0, bswap)]}
if __name__ == "__main__":
    for t in ["B"]:
        cl, f = c.cell(*getattr(c, t)); a, b = cl[3]; X = [a, b, a] + [make(cl[3][s], n, e) for n, s, e in V[t]]
        N = ["before", "after", "before'"] + [v[0] for v in V[t]]
        for _ in range(3):
            R = ctr.read(X, f, 9); ctr.show(t, R, N); print("    cycles over before: " + "  ".join("%s %.3f" % (n, r["cycles:u"] / R[0]["cycles:u"]) for n, r in zip(N, R)), flush=True)
