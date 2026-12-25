#!/usr/bin/env python3
"""again.py -- PAIR's timing repeated on the tip with the two repairs (D221 addendum 3; lane pairland).

  again.py --count PCREC WORK    counted ratios (instructions:u) -> again_counted.tsv here; COMMIT it before a run
  again.py --dry-run PCREC WORK  cells, hashes, the counts through the rule; times nothing
  again.py --drill               the rule on constructed outcomes
  again.py --run PCREC WORK REF  the timing, in a cleared window on a quiet box; writes again_raw_<UTC time>.tsv HERE

Protocol, files, population, builds, repeats, null rule and re-read band are ../pairprice_evidence/pair_timing.py's (imported). ONE binary on
both sides: before = --memfn=no-pair-price,no-text-first (main's C), after = the default. Cells:
  price  the 270 cells of the run of 2026-12-24 (9 named, 261 population), each with the ratio PAIR had there. A cell whose two C texts are one
         program now is NOT timed: its ratio is 1 (`back`, the price gave the old choice back)
  order  the byte patterns only the test order moves (order_byte.txt), on English, C source and the web log

THE RULE, written 2026-12-24 before any run. First line that holds; it is the verdict:
  1 STOP    answers differ in a cell
  2 none    the null rule fails (at most three runs; then the unit goes to main with their null cells)
  3 OWNER   a cell above x1.65 that is not accepted. Accepted, up to 1.25 times the ratio he was shown: `a[\\18]b` on C source (2.71) and
            `(ab|cd)e` on `e~` text (138.8 timed, 106 counted), addendum 2; `(?i)ab(?-i:c)` on English (2.19) and C source (2.69), addendum 3;
            the population's cells, the worst x5.8 a Vietnamese word, addendum 3: each up to 1.25 times its OWN ratio of that run.
            Addendum 4's cells, each up to 1.25 times the ratio he was shown (SHOWN): `(?:x(?<=ax)|y)cd` on a log 6.4, key-value lines 3.7, C source
            2.7, JSON 1.9; `(?:(?<=xw)a|(?<=yw)b)cd` on key-value lines under the backtracking engine 3.3. Of these the run times ONE, C source (a
            population cell): it has no log, key-value or JSON cell of these patterns and no backtracking-engine cell
  4 STOP    a loss (above x1.05) of a kind not accepted: a price cell whose new byte is NOT commoner in the text than the old one, but for
            `tr-phrase-4` up to x1.38 (addendum 3); or `(?:(?<=b)|(?<=x))cd` above x1.05 (the order was to repair it)
  5 OWNER   an order cell above x1.25 (addendum 5, `text-first`, accepts the order's losses as shown to him, the worst x1.18)
  6 STOP    the price population's mean is above x0.96 (it was x0.938, 97 slower) or more than 97 of its cells are slower; or the order cells' mean
            is above x1.00
  8 GO      else. A run with a verdict is never repeated."""
import glob, math, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, HERE + "/../pairprice_evidence")
import pair_timing as P
K = P.K; BAND = 1.05; OWNER = 1.65; ROOM = 1.25; WIT = r"(?:(?<=b)|(?<=x))cd"
OLD = "no-pair-price,no-text-first"
ORDER = 1.25      # D221 addendum 5: an order cell above this goes to the owner
XAX = r"(?:x(?<=ax)|y)cd"
SHOWN = {(XAX, "synthlog"): 6.4, (XAX, "keyvalue"): 3.7, (XAX, "csource"): 2.7, (XAX, "json"): 1.9,     # D221 addendum 4
         (r"(?:(?<=xw)a|(?<=yw)b)cd", "keyvalue, backtracking engine"): 3.3}
FIRST = HERE + "/../pairprice_evidence/timing_raw_20261224T060205Z.tsv"
ACCEPTED = {("real", r"a[\18]b", "csource"), ("crafted", r"(ab|cd)e", "c-etilde"), ("real", r"(?i)ab(?-i:c)", "english"), ("real", r"(?i)ab(?-i:c)", "csource")}


def first_run():
    return {tuple(q[:3]): float(q[7]) for q in (l.rstrip("\n").split("\t") for l in open(FIRST, encoding="latin-1")) if q[0] in ("real", "random", "crafted", "pop")}


def verdict(out, noise=True):
    """out: [(key, group, class, timed, answers equal, PAIR's ratio in the first run or None)]"""
    w = lambda c: "%s %s %s x%.3f" % (*c[0], c[3])
    if any(not c[4] for c in out): return "1 STOP answers differ: " + "; ".join(w(c) for c in out if not c[4])
    if not noise: return "2 none, too noisy"
    ok = lambda c: c[5] is not None and (c[0] in ACCEPTED or c[0][0] == "pop") and c[3] <= ROOM * c[5] or c[1] == "price" and c[3] <= ROOM * SHOWN.get(c[0][1:], 0)
    b = [c for c in out if c[3] > OWNER and not ok(c)]
    if b: return "3 OWNER above x1.65 and not accepted: " + "; ".join(map(w, b))
    b = [c for c in out if c[1] == "price" and c[3] > BAND and (c[2] not in ("commoner", "new-dense") and not (c[0][1] == "tr-phrase-4" and c[3] <= 1.38) or c[0][1] == WIT)]
    if b: return "4 STOP a loss of a kind not accepted: " + "; ".join(map(w, b))
    b = [c for c in out if c[1] == "order" and c[3] > ORDER]
    if b: return "5 OWNER the test order's loss: " + "; ".join(map(w, b))
    g = lambda v: math.exp(sum(map(math.log, v)) / len(v))
    p = [c[3] for c in out if c[0][0] == "pop"]; o = [c[3] for c in out if c[1] == "order"]
    if g(p) > .96 or sum(r > BAND for r in p) > 97 or g(o) > 1: return "6 STOP it does not pay: population x%.3f, %d slower; order x%.3f" % (g(p), sum(r > BAND for r in p), g(o))
    return "8 GO population x%.3f, %d slower; order x%.3f" % (g(p), sum(r > BAND for r in p), g(o))


def drill():
    pop = [(("pop", "w%d" % i, "cs"), "price", "commoner", .8, 1, .8) for i in range(99)]; od = [(("order", "p", "english"), "order", "same", .95, 1, None)]; B = pop + od
    c = lambda k, r, cl="commoner", was=None, g="price", eq=1: B + [(k, g, cl, r, eq, was)]
    vi = ("pop", "vi-word-14", "vi"); wit = ("pop", WIT, "csource"); tr = ("pop", "tr-phrase-4", "tr"); a18 = ("real", r"a[\18]b", "csource")
    D = [("8", B), ("1", c(vi, 1, eq=0)), ("8", c(vi, 5.9, "new-dense", 5.82)), ("3", c(vi, 7.3, "new-dense", 5.82)), ("3", c(vi, 1.7, was=1.2)), ("8", c(vi, 1.64, was=1.2)), ("8", c(a18, 2.8, was=2.713)), ("3", c(a18, 3.5, was=2.713)),
         ("3", c(("real", r"(?:x(?<=ax)|y)cd", "english"), 1.7, was=1.499)), ("4", c(wit, 1.06, "same", 1.063)), ("8", c(wit, 1.05, "same", 1.063)), ("8", c(tr, 1.10, "rarer", 1.10)), ("4", c(tr, 1.39, "rarer", 1.38)), ("4", c(vi, 1.06, "rarer", 1.0)),
         ("8", c(("real", XAX, "synthlog"), 7.9)), ("3", c(("real", XAX, "synthlog"), 8.1)), ("3", c(("real", XAX, "english"), 7.9)),
         ("8", B + od * 8 + [(("order", "q", "apache"), "order", "same", 1.25, 1, None)]), ("5", B + od * 8 + [(("order", "q", "apache"), "order", "same", 1.26, 1, None)]), ("3", c(("order", "q", "apache"), 1.7, "same", None, "order")), ("6", [(k, g, cl, 1.0, e, w) for k, g, cl, r, e, w in B]), ("6", B + [(("order", "q", "apache"), "order", "same", 1.05, 1, None)] * 9)]
    bad = [(w, verdict(o)) for w, o in D if not verdict(o).startswith(w)] + ([] if verdict(B, False).startswith("2") else ["noise"])
    print("drill: %d outcomes, wrong %s" % (len(D) + 1, bad)); return not bad


def cells(pcrec, work):
    """[(key, group, class, (x before, x after), hashes, same program, PAIR's ratio)], every cell listed"""
    from multiprocessing.pool import ThreadPool
    F = K.files(work); os.makedirs(work + "/an", exist_ok=True); open(work + "/an/u8flat.rxt", "w").write(open(HERE + "/../pairprice_evidence/u8flat.txt").read())
    for k, v in P.CRAFT.items(): F[k] = work + "/files/" + k; open(F[k], "wb").write(v)
    pop, lang = P.population(work); F.update(lang); words = {n: p for n, p, _ in pop}; was = first_run()
    if len(was) != 270: sys.exit("VOID: the first run holds %d cells, not 270" % len(was))
    od = [l.rstrip(b"\n") for l in open(HERE + "/order_byte.txt", "rb") if l.strip()]
    C = [(k, "price") for k in was] + [(("order", p.decode("latin-1"), f), "order") for p in od for f in ("english", "csource", "apache") if ("pop", p.decode("latin-1"), f) not in was]
    data = {f: open(F[f], "rb").read() for f in {k[2] for k, _ in C}}
    share = lambda f, s: 100 * sum(data[f].count(bytes([x])) for x in s) / len(data[f]) if s else 100.0
    P.OFF = OLD         # pair_timing.emit's "before" side

    def one(c):
        k, g = c; p = words.get(k[1]) or k[1].encode("latin-1"); enc = "utf8" if k[1] in words else "byte"
        (a, x), (b, y) = [P.emit(pcrec, work, p, enc, d) for d in (True, False)]; o, n = P.scanset(a), P.scanset(b)
        return k, g, P.klass(share(k[2], o), share(k[2], n), len(o) or 256, len(n) or 256, o == n), (x, y), (P.sha(P.strip(a)), P.sha(P.strip(b))), P.strip(a) == P.strip(b), was.get(k)
    with ThreadPool(3) as t: return t.map(one, C, 4), F


def main():
    if not drill(): sys.exit("VOID: the drill is wrong")
    if sys.argv[1] == "--drill": return
    mode, pcrec, work = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]); C, F = cells(pcrec, work)
    print("cells %d: price %d (%d back to one program), order %d (%d one program)" % (len(C), sum(c[1] == "price" for c in C), sum(c[1] == "price" and c[5] for c in C), sum(c[1] == "order" for c in C), sum(c[1] == "order" and c[5] for c in C)))
    path = HERE + "/again_counted.tsv"
    if mode == "--count":
        with open(path, "w", encoding="latin-1") as o:
            o.write("# kind\tpattern\tfile\tgroup\tclass\tafter/before, instructions:u of one find-all pass\tC before\tC after (sha256, stamps and comments aside)\n")
            for c in C:
                a, b = [1, 1] if c[5] else [(K.instr(x, F[c[0][2]], 3) - K.instr(x, F[c[0][2]], 1)) / 2 for x in c[3]]
                o.write("%s\t%s\t%s\t%s\t%s\t%.6f\t%s\t%s\n" % (*c[0], *c[1:3], b / a, *c[4]))
        return
    rows = {tuple(q[:3]): q for q in (l.rstrip("\n").split("\t") for l in open(path, encoding="latin-1")) if q[0][0] != "#"}
    moved = [c[0] for c in C if c[0] not in rows or tuple(rows[c[0]][6:8]) != c[4]]
    if moved or len(rows) != len(C): sys.exit("VOID: this compiler's C is not the C counted, %d cells, first %r: --count again and commit" % (len(moved), moved[:1]))
    n = {c[0]: float(rows[c[0]][5]) for c in C}
    print("the counts, through the rule:", verdict([(c[0], c[1], c[2], n[c[0]], 1, c[6]) for c in C]))
    if mode == "--dry-run": return
    if mode != "--run": sys.exit("unknown mode " + mode)
    done = sorted(glob.glob(HERE + "/again_raw_*.tsv"))
    if len(done) >= 3: sys.exit("VOID: three runs are recorded here")
    for f in done:
        if re.search(r"(?m)^# VERDICT \d (?!none)", open(f, encoding="latin-1").read()): sys.exit("VOID: %s holds a verdict; a run with a verdict is never repeated" % f)
    raw = open(HERE + time.strftime("/again_raw_%Y%m%dT%H%M%SZ.tsv", time.gmtime()), "x", encoding="latin-1")
    note = lambda s: (print(s, flush=True), raw.write("# " + s.replace("\n", "\n#   ") + "\n"), raw.flush())
    load = lambda when: note("load %s: %s; loadshame --present: %s" % (when, open("/proc/loadavg").read().strip(), subprocess.run([HERE + "/../../../../scripts/loadshame", "--present"], capture_output=True, text=True).stdout.strip() or "nothing"))
    note("commit %s; compiler sha256 %s; again_counted.tsv sha256 %s" % (sys.argv[4] if len(sys.argv) > 4 else "NOT GIVEN", P.sha(open(pcrec, "rb").read()), P.sha(open(path, "rb").read()))); load("at the start")
    raw.write("# kind\tpattern\tfile\tgroup\tclass\tcounted\ttimed\tpairs\tanswers\tfirst reading (9 pairs), where it was read again\tPAIR's ratio in the first run\n")
    live = [c for c in C if not c[5]]; null = []
    for f in sorted({c[0][2] for c in live}):
        xs = ([c[3][1] for c in live if c[0][2] == f] * 3)[:3]
        for i, x in enumerate(xs): r = K.read(x, x, F[f], 9)[0]; null.append(r); raw.write("null\t%d\t%s\t\t\t\t%.4f\t9\t\t\t\n" % (i, f, r)); raw.flush()
    noise = sum(.97 <= r <= 1.03 for r in null) >= .95 * len(null) and all(.90 <= r <= 1.10 for r in null)
    note("null cells %d, min %.3f max %.3f, noise rule %s" % (len(null), min(null), max(null), "met" if noise else "FAILED"))
    out = []
    for c in C:
        r, eq, k, first = 1.0, True, 0, "one program"
        if not c[5]:
            r, eq = K.read(*c[3], F[c[0][2]], 9); k = 9; first = ""
            # read again near the band, and where the rule would act on the cell
            if 1.02 <= r <= 1.08 or not verdict([(c[0], c[1], c[2], r, eq, c[6]), (("pop", "", ""), "price", "same", .01, 1, 1), (("order", "", ""), "order", "same", .1, 1, 1)]).startswith("8"):
                first = "%.4f" % r; r, e2 = K.read(*c[3], F[c[0][2]], 27); eq &= e2; k = 27
        out.append((c[0], c[1], c[2], r, eq, c[6]))
        raw.write("%s\t%s\t%s\t%s\t%s\t%.4f\t%.4f\t%d\t%s\t%s\t%s\n" % (*c[0], *c[1:3], n[c[0]], r, k, "equal" if eq else "DIFFER", first, "%.4f" % c[6] if c[6] else "")); raw.flush()
    load("at the end"); note("VERDICT " + verdict(out, noise)); raw.close()


if __name__ == "__main__": main()
