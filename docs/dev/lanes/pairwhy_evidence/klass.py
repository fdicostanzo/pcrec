"""klass.py -- the class: over pop.tsv (and the timing's own ratios) which slower cells have which cause."""
import csv, math, os, statistics as st
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
def load():
    L = [l.rstrip("\n").split("\t") for l in open(H + "/pop.tsv", encoding="latin-1")]; h = L[0]; h[0] = h[0][2:]; R = [dict(zip(h, r)) for r in L[1:]]
    for r in R:
        for k in r:
            if k not in ("kind", "name", "file", "class", "form"): r[k] = float(r[k])
    T = {}
    for l in open(H + "/../pairprice_evidence/timing_raw_20261224T060205Z.tsv", encoding="latin-1"):
        q = l.rstrip("\n").split("\t")
        if l[0] != "#" and not q[0].startswith("null"): T[tuple(q[:3])] = float(q[7])
    for r in R: r["timed"] = T[(r["kind"], r["name"], r["file"])]; r["cyc"] = r["cyc1"] / r["cyc0"]
    return R
if __name__ == "__main__":
    R = load(); P = [r for r in R if r["kind"] == "pop"]
    bad = [r for r in R if not .97 <= r["null"] <= 1.03]
    print("cells %d; nulls outside 0.97..1.03 after up to 3 reads: %d, worst %s; timed/cycles ratio: median %.3f, 5%%..95%% %.3f..%.3f" % (len(R), len(bad), sorted("%.3f" % r["null"] for r in bad)[-3:], *(lambda q: (st.median(q), q[len(q)//20], q[-len(q)//20]))(sorted(r["timed"]/r["cyc"] for r in R))))
    print("forms (population): ", {f: sum(r["form"] == f for r in P) for f in sorted({r["form"] for r in P})})
    X = np.array([[r["ins%d" % i], r["miss%d" % i], r["bytes"]] for r in P for i in (0, 1)]); y = np.array([r["cyc%d" % i] for r in P for i in (0, 1)])
    w = 1 / y; co = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]; e = X @ co / y
    print("cycles = %.3f instr + %.1f misses + %.4f bytes; fitted/true 5%%..95%% %.2f..%.2f" % (*co, np.quantile(e, .05), np.quantile(e, .95)))
    S = [r for r in P if r["timed"] > 1.05]; G = [r for r in P if r["timed"] < 1/1.05]
    for tag, Q in (("slower", S), ("faster", G), ("all", P)):
        n = lambda f: sum(map(bool, map(f, Q)))
        early = lambda r: r["first1"] < r["first0"] - .05 * r["bytes"]; later = lambda r: r["first1"] > r["first0"] + .05 * r["bytes"]
        ms = lambda r: co[1] * (r["miss1"] - r["miss0"]) / max(1, abs(r["cyc1"] - r["cyc0"]))
        print("%-6s %d: hands over earlier (>5%% of the text) %d, later %d; has an automaton after the search %d; more hits %d; misses carry over half of the cycles moved %d, over a tenth %d; counted <= 1.05: %d; median misses a hit %.3f -> %.3f" % (tag, len(Q), n(early), n(later), n(lambda r: r["form"][:5] != "cover"), n(lambda r: r["hits1"] > r["hits0"]), n(lambda r: ms(r) > .5), n(lambda r: ms(r) > .1), n(lambda r: r["counted"] <= 1.05),
              st.median(r["miss0"]/max(1, r["hits0"]) for r in Q), st.median(r["miss1"]/max(1, r["hits1"]) for r in Q)))
    early = [r for r in P if r["first1"] < r["first0"] - .05 * r["bytes"]]
    print("hands over earlier: %d cells, slower %d, faster %d, mean timed x%.3f" % (len(early), sum(r["timed"] > 1.05 for r in early), sum(r["timed"] < 1/1.05 for r in early), math.exp(st.mean(math.log(r["timed"]) for r in early))))
    for r in sorted(early, key=lambda r: -r["timed"])[:12]: print("   %-13s timed %.3f counted %.3f share %.2f->%.2f first part %3.0f%% -> %3.0f%%, %s" % (r["name"], r["timed"], r["counted"], r["share0"], r["share1"], 100*r["first0"]/r["bytes"], 100*r["first1"]/r["bytes"], r["form"]))
    print("one pass by a fresh process against trained: ratio of ratios median %.3f; slower/faster by one pass %d/%d; misses a hit after: trained %.3f once %.3f" % (st.median((r["oncecyc1"]/r["oncecyc0"])/r["cyc"] for r in P), sum(r["oncecyc1"]/r["oncecyc0"] > 1.05 for r in P), sum(r["oncecyc1"]/r["oncecyc0"] < 1/1.05 for r in P),
          st.median(r["miss1"]/max(1, r["hits1"]) for r in P), st.median(r["oncemiss1"]/max(1, r["hits1"]) for r in P)))
    print("slower and the new byte NOT commoner:", [(r["name"], r["file"], r["timed"]) for r in S if r["share1"] <= r["share0"]])
    print("slower, extra misses x 30 cycles over a tenth of the extra cycles:", [(r["name"], r["file"], round(30 * (r["miss1"] - r["miss0"]) / (r["cyc1"] - r["cyc0"]), 2)) for r in S if 30 * (r["miss1"] - r["miss0"]) > .1 * (r["cyc1"] - r["cyc0"])])
    print("over 5% of the text left to the automaton: before", sum(r["rest0"] > .05 * r["bytes"] for r in P), "after", sum(r["rest1"] > .05 * r["bytes"] for r in P))
    print("faster and the new byte commoner in the text:", sum(r["share1"] > r["share0"] for r in G))
