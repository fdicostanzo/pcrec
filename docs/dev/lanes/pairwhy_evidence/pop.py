"""pop.py -- the 270 cells on the counters: trained (the timing's way, many passes over one text), once (one pass by a fresh process, start-up taken
off), and what the first search covers and meets. Writes pop.tsv. A cell whose null leaves 0.97..1.03 is read again, twice at most."""
import os, re, statistics, subprocess, sys
import common as c, ctr, variant as v
C, F = c.cells(); LINE = "size_t handoff_position = rx_reqrun(subject, subject_length, search_from);"
D = {k: open(p, "rb").read() for k, p in F.items()}; tiny = c.S + "sl/tiny"; open(tiny, "wb").write(b"\n")
P2 = re.compile(r"rx_(?:mf1_)?ofsskip\w*\(")
def cover(x, f):
    """bytes the first search covers, bytes left to the automaton, hits of the first search's set in its part, entries"""
    s = open(os.path.dirname(x) + "/rx.c").read(); t = D[f]; S = c.P.scanset(s.encode("latin-1", "replace")) or set(range(256))
    if LINE not in s: return len(t), 0, sum(t.count(bytes([b])) for b in S), 0
    y = v.make(x, "ho", lambda s: v.rep(s, LINE, LINE + ' fprintf(stderr, "%zu %zu\\n", search_from, handoff_position);'))
    e = [tuple(map(int, l.split())) for l in subprocess.run([y, F[f], "0"], capture_output=True, text=True).stderr.split("\n") if l]
    a = sum(h - g for g, h in e); hits = sum(t.count(bytes([b]), g, h + 1) for g, h in e for b in S)
    return a, len(t) - a, hits, len(e)
def once(x, f):
    g = lambda p: ctr.run(x, p, 0, ctr.EV); a = [g(F[f]) for _ in range(9)]; z = [g(tiny) for _ in range(9)]
    m = lambda R, k: statistics.median(r[k] for r in R); return [m(a, k) - m(z, k) for k in ctr.EV[:4]]
if __name__ == "__main__":
    o = open(c.HERE + "/pop.tsv", "w", encoding="latin-1")
    H = "kind name file class counted null reads ms0 ms1 cyc0 cyc1 ins0 ins1 br0 br1 miss0 miss1 l1_0 l1_1 first0 first1 rest0 rest1 hits0 hits1 entries0 entries1 share0 share1 n0 n1 bytes oncecyc0 oncecyc1 oncemiss0 oncemiss1 form".split()
    o.write("# " + "\t".join(H) + "\n")
    for i, x in enumerate(C):
        a, b = x[3]
        for k in range(3):
            R = ctr.read([a, b, a], F[x[2]], 5 + 4 * k); nul = R[2]["cycles:u"] / R[0]["cycles:u"]
            if .97 <= nul <= 1.03: break
        c0, c1 = cover(a, x[2]), cover(b, x[2]); w0, w1 = once(a, x[2]), once(b, x[2]); s = open(os.path.dirname(b) + "/rx.c", encoding="latin-1").read()
        q = lambda e: [R[0][e], R[1][e]]
        row = [x[0], x[1], x[2], c.P.klass(*x[4]), "%.4f" % (R[1]["instructions:u"] / R[0]["instructions:u"]), "%.4f" % nul, k + 1] + ["%.6f" % z for z in q("ms")] + ["%.0f" % z for e in ctr.EV for z in q(e)]
        row += [c0[0], c1[0], c0[1], c1[1], c0[2], c1[2], c0[3], c1[3], "%.4f" % x[4][0], "%.4f" % x[4][1], x[4][2], x[4][3], len(D[x[2]])] + ["%.0f" % z for z in (w0[0], w1[0], w0[3], w1[3])]
        row += [re.search(r'RX_DFA_SCAN "(.*?)"', s)[1] + "/" + re.search(r'RX_DFA_PREFILTER "(.*?)"', s)[1]]
        o.write("\t".join(map(str, row)) + "\n"); o.flush()
