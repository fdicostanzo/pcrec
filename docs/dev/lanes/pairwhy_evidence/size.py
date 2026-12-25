"""size.py -- cells B and D on the first 64 KiB .. 1 MiB of the C source: does the loss need more hits than the branch predictor remembers?
Then the three cells read ONCE by a fresh process (41 runs an arm, interleaved, start-up taken off with a one-byte file), with its null."""
import os, statistics
import common as c, ctr
for t in ("B", "D"):
    cl, f = c.cell(*getattr(c, t)); a, b = cl[3]; d = open(f, "rb").read()
    for n in (1 << 16, 1 << 17, 1 << 18, 1 << 19, len(d)):
        p = c.S + "sl/cs_%d" % n; open(p, "wb").write(d[:n])
        for k in range(3):
            R = ctr.read([a, b, a], p, 9 + 6 * k); nul = R[2]["cycles:u"] / R[0]["cycles:u"]
            if .97 <= nul <= 1.03: break
        h = [sum(d[:n].count(bytes([x])) for x in s) for s in ((b"c", b"c") if t == "B" else (b"Bb", b"c"))]
        print("%s first %4d KiB: hits %5d %5d | cycles ratio %.3f null %.3f | instructions ratio %.3f | misses a hit %.3f %.3f" % (t, n >> 10, *h, R[1]["cycles:u"]/R[0]["cycles:u"], nul, R[1]["instructions:u"]/R[0]["instructions:u"], R[0]["branch-misses:u"]/h[0], R[1]["branch-misses:u"]/h[1]), flush=True)
tiny = c.S + "sl/tiny"; med = statistics.median
for t in "ABD":
    cl, f = c.cell(*getattr(c, t)); a, b = cl[3]; G = [[] for _ in range(6)]
    for i in range(41):
        o = [(a, f), (b, f), (a, f), (a, tiny), (b, tiny), (a, tiny)]
        for j in (range(6) if i % 2 else range(5, -1, -1)): G[j].append(ctr.run(*o[j], 0, ctr.EV))
    v = lambda j, e: med(r[e] for r in G[j]) - med(r[e] for r in G[j + 3]); y = [v(j, "cycles:u") for j in range(3)]
    print("%s read once: cycles %.0f %.0f ratio %.3f null %.3f | misses %.0f %.0f" % (t, y[0], y[1], y[1]/y[0], y[2]/y[0], v(0, "branch-misses:u"), v(1, "branch-misses:u")), flush=True)
