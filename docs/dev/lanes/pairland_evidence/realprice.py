"""realprice.py NEW_PCREC PAIR_PCREC OUT.tsv -- pairwhy's table (price.py) again, by the REAL compiler and not the model.
The 261 population cells of the timing of 2026-12-24 01:00. Per cell three programs: O, the choice before PAIR (NEW with --memfn=no-pair-price);
N, PAIR's (the compiler that was timed, rebuilt on today's main); X, the choice of NEW with the price in cycles, asked twice: with the rates the timing
had (the shipped table; table (b) for the utf8 cells) and with rates counted from the cell's own text (pcrec-analyze). X = O scores 1, X = N scores the
timing's recorded ratio; X = neither (a third position: the text's own rates know better ones than the timing's two) is run on the counters.
Every program is also run: cycles:u over O's, one core, interleaved, medians of 5 (pairwhy's reading; a count beside its O, not a timing verdict).
--memfn=no-text-first on every side: the order of the tests is the other repair.
'turned' = slower cells (> 1.05) where X = O; 'lost' = faster cells (< 1/1.05) where X = O. Names patterns by language and number."""
import math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
for d in ("pairprice_evidence", "pairwhy_evidence", "looklocdes3_evidence"): sys.path.insert(0, HERE + "/../" + d)
import pair_timing as P, klass
W = "/var/tmp/pcrec-pcrec/scratch/pairland/real"; AN = W + "/an"
NEW, PAIR = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])


def main():
    os.makedirs(W + "/files", exist_ok=True); os.makedirs(AN, exist_ok=True)
    F = P.K.files(W); pop, lang = P.population(W); F.update(lang); pat = {n: p for n, p, _ in pop}
    open(AN + "/u8flat.rxt", "w").write(open(HERE + "/../pairprice_evidence/u8flat.txt").read())
    R = [r for r in klass.load() if r["kind"] == "pop"]
    for f in {r["file"] for r in R}:
        t = subprocess.run([os.path.dirname(NEW) + "/pcrec-analyze", "--name", "own-" + f, "--retrieved", "2026-12-24", F[f]], capture_output=True, check=True).stdout
        open(AN + "/own-%s.rxt" % f, "wb").write(t)

    def cc(b, r, an, opts):
        """(the code alone, an executable)"""
        utf = r["file"] in lang; p = pat[r["name"]] if utf else r["name"].encode("latin-1")
        a = [b, "--features", "all", "-p", "rx", "-e", "utf8" if utf else "byte"] + (["-I", AN, "--analysis", an] if an else []) + ["--memfn=" + opts] * bool(opts)
        c = P.strip(subprocess.run(a + ["-o", "-", "--pattern", p], capture_output=True, check=True).stdout)
        d = W + "/b/" + P.sha(c + P.K.DRV.encode())
        if not os.path.exists(d + "/x"):
            os.makedirs(d, exist_ok=True); open(d + "/m.c", "w").write(P.K.DRV)
            subprocess.run(a + ["-o", d + "/rx.c", "--pattern", p], check=True); subprocess.run(["gcc", "-O2", "-w", "-I" + d, d + "/m.c", "-o", d + "/x"], check=True)
        return c, d + "/x"

    def one(r):
        base = "u8flat" if r["file"] in lang else None; own = "own-" + r["file"]
        return [cc(NEW, r, base, "no-pair-price,no-text-first"), cc(PAIR, r, base, "")] + [cc(b, r, a, o) for _, b, a, o in ask(base, own)]
    ask = lambda base, own: [("cycles, the timing's table", NEW, base, "no-text-first"), ("cycles, the text's own rates", NEW, own, "no-text-first"),
                             ("cycles, own rates, text first", NEW, own, ""), ("a pair counts double, own rates", PAIR, own, ""), ("the summed rate, own rates", NEW, own, "no-pair-price,no-text-first")]
    X = [one(r) for r in R]
    if any(x[0][0] == x[1][0] for x in X): sys.exit("a cell's two programs are one")
    kind = lambda x, i: "old" if x[i][0] == x[0][0] else "new" if x[i][0] == x[1][0] else "third"

    def cyc(x, f, n):
        r = subprocess.run(["taskset", "-c", "7", "perf", "stat", "-x,", "-e", "cycles:u", x, f, str(n)], capture_output=True, text=True, check=True)
        return float(r.stderr.split(",")[0]) / (n + 1), r.stdout.split()[1]
    M = []
    for r, x in zip(R, X):
        f = F[r["file"]]; e = {q[1] for q in x}; n = {q: max(3, min(400, int(8 / max(P.K.one(q, f, 3)[0], 1e-4)))) for q in e}; G = {q: [] for q in e}; ans = set()
        for i in range(5):
            for q in sorted(e, reverse=i % 2): c, a = cyc(q, f, n[q]); G[q].append(c); ans.add(a)
        if len(ans) != 1: sys.exit("ANSWERS DIFFER: %s %s" % (r["name"], r["file"]))
        m = {q: sorted(G[q])[2] for q in e}; M.append([m[q[1]] / m[x[0][1]] for q in x])
    T = [r["timed"] for r in R]; S, D = [t > 1.05 for t in T], [t < 1 / 1.05 for t in T]; gm = lambda v: math.exp(sum(map(math.log, v)) / len(v))
    print("cells %d, slower %d, faster %d; every new choice: timed x%.3f, on the counters x%.3f; no mistake x%.3f" % (len(R), sum(S), sum(D), gm(T), gm([m[1] for m in M]), gm([min(1, t) for t in T])))
    names = [a[0] for a in ask("", "")]
    for i, n in enumerate(names, 2):
        k = [kind(x, i) for x in X]; v = [m[i] for m in M]; w = max(range(len(v)), key=v.__getitem__)
        print("%-32s | of the slower %3d old %3d new %3d third | of the faster %3d old %3d new %3d third | counters: mean x%.3f, over 1.05 %3d, under 1/1.05 %3d, worst x%.2f %s %s" % (n, *[sum(c and y == z for c, y in zip(C, k)) for C in (S, D) for z in ("old", "new", "third")], gm(v), sum(q > 1.05 for q in v), sum(q < 1 / 1.05 for q in v), v[w], R[w]["name"], R[w]["file"]))
        print("%-32s   the table's own score (old 1, new its timed ratio, third its counted one): x%.3f" % ("", gm([1 if y == "old" else t if y == "new" else q for y, t, q in zip(k, T, v)])))
    with open(sys.argv[3], "w", encoding="latin-1") as o:
        o.write("# cell\tfile\ttimed (PAIR)\tcounters: PAIR\t" + "\t".join(n + "\tratio" for n in names) + "\n")
        for r, x, m in zip(R, X, M): o.write("%s\t%s\t%.4f\t%.4f\t%s\n" % (r["name"], r["file"], r["timed"], m[1], "\t".join("%s\t%.4f" % (kind(x, i), m[i]) for i in range(2, len(x)))))


main()
