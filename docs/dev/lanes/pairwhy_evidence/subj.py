"""subj.py [A B D] -- where the SUBJECT lies: the same executable code, the text at a 4096-byte boundary + k (the timing's malloc gives 16)."""
import os, re, statistics, subprocess, sys
import common as c, ctr
def build(x, k):
    d = os.path.dirname(x); o = c.S + "subj/" + os.path.basename(d) + "_%d" % k; os.makedirs(o, exist_ok=True)
    m = open(d + "/m.c").read(); a = "s=malloc(n+1)"; assert m.count(a) == 1
    open(o + "/m.c", "w").write(m.replace(a, "s=(unsigned char*)aligned_alloc(4096,(n+8192)&~4095ul)+%d" % k))
    subprocess.run(["gcc", "-O2", "-w", "-I" + d, o + "/m.c", "-o", o + "/x"], check=True); return o + "/x"
if __name__ == "__main__":
    for t in sys.argv[1:] or ["A", "B", "D"]:
        cl, f = c.cell(*getattr(c, t)); a, b = cl[3]; Q = []
        for k in (0, 8, 16, 24, 32, 40, 48, 56, 1, 13):
            xa, xb = build(a, k), build(b, k); R = ctr.read([xa, xb, xa], f, 9); q = R[1]["cycles:u"] / R[0]["cycles:u"]; Q.append(q)
            print("%s subject at %2d: before %7.0f after %7.0f ratio %.3f null %.3f | misses %.0f %.0f" % (t, k, R[0]["cycles:u"], R[1]["cycles:u"], q, R[2]["cycles:u"] / R[0]["cycles:u"], R[0]["branch-misses:u"], R[1]["branch-misses:u"]), flush=True)
        print("%s SUMMARY ratio min %.3f median %.3f max %.3f" % (t, min(Q), statistics.median(Q), max(Q)), flush=True)
