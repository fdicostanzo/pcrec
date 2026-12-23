#!/usr/bin/env python3
"""pair_timing.py -- PAIR's timing run (docs/design/memfn/look_locate.md, "Timing verdicts": protocol, cells, population and
verdict table were fixed there before any data; ../looklocdes3_evidence/verdict3.py is that table).

  pair_timing.py --count PCREC WORK    counted ratios (perf, instructions:u) and each cell's class -> counted.tsv here; COMMIT it first
  pair_timing.py --dry-run PCREC WORK  files, hashes, builds, cells; the counts through the table; times nothing
  pair_timing.py --drill               the verdict on constructed outcomes; needs nothing
  pair_timing.py --run PCREC WORK REF  the timing, in a cleared window on a quiet box; writes timing_raw_<UTC time>.tsv HERE and
                                       prints the verdict; REF is the commit PCREC was built from, for the record

The record (review r313 F17): one file per run, never overwritten: commit, compiler hash, load, null cells, both readings of a
re-read cell, noise result, VERDICT. A file here that holds a verdict refuses every later run. counted.tsv carries a hash of
each cell's two C texts (stamps and comments aside); a compiler that writes other code voids the run: count again, commit, then time.
Printed and never judged (F19): load and null cells at the end, timed over counted, a row-4 stop counted within 1% of 1.

ONE pcrec binary on both sides, ONE difference: before = --memfn=no-pair-price, after = the default; KEEP on both sides, and
for the utf8 population table (b) (u8flat.txt) on both. Runs, repeats, files and the null rule are ../keepbyte_evidence/keep_timing.py's.
Re-read with 27 pairs: a reading in 1.02..1.08 and every cell that would give row 4. A run with a verdict is never repeated.
D221 addendum 1: a NAMED cell above x1.65 goes to the owner, whatever the table says short of a STOP.
The population's words come from texts that are not committed (D215 addendum 3): its cells are named by language and number."""
import glob, hashlib, math, os, random, re, shutil, statistics, subprocess, sys, time, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
for d in ("looklocdes3_evidence", "keepbyte_evidence"): sys.path.insert(0, HERE + "/../" + d)
import keep_timing as K
from pair import scanset
from verdict3 import klass, verdict, BAND
CV = "/var/tmp/pcrec-pcrec/scratch/langtext/cv/"; LANGS = "cs pl tr pt de fr es vi ru el uk".split()
OFF = "no-pair-price"; OWNER = 1.65
POP_SHA = "175cc8fb9bc4e197"     # the 660 patterns and the 11 texts, one hash; another one voids the run
NAMED = [("real", r"(ab|cd)e", "english"), ("real", r"(ab|cd)e", "csource"), ("random", r"(ab|cd)e", "randprint"), ("crafted", r"(ab|cd)e", "c-etilde"), ("crafted", r"(ab|cd)e", "c-ctilde"),
         ("real", r"a[\18]b", "csource"), ("real", r"(?i)ab(?-i:c)", "english"), ("real", r"(?i)ab(?-i:c)", "csource"), ("real", r"(?:x(?<=ax)|y)cd", "english")]
CRAFT = {"c-etilde": b"e~" * (1 << 19), "c-ctilde": b"c~" * (1 << 19)}
STAMP = re.compile(rb'(?m)^.*(?:FINDINGS|findings).*$|^#define RX_\w+ ".*"[ \t]*$|/\*(?s:.*?)\*/')
strip = lambda c: STAMP.sub(b"", c)     # the code alone: a cell where only a stamp moves times one program against itself (F18)
sha = lambda b: hashlib.sha256(b).hexdigest()[:16]


def population(work):
    """The 660 fresh caseless searches of pairb.py (seeds 1231, 1232): 40 words and 20 phrases a language, each on its own text."""
    P = []; F = {}; h = hashlib.sha256()
    for l in LANGS:
        fs = sorted(f for f in glob.glob(CV + l + "__*.txt") if "addresses" not in f and "singleword" not in f) if l == "fr" else [CV + l + "__sentence-collector.txt"]
        L = [x for f in fs for x in open(f, encoding="utf8", errors="replace").read().split("\n") if x.strip()]
        t = "\n".join(L[0::2]).encode()[:1 << 18].decode("utf8", "ignore").encode()
        F[l] = work + "/files/lang-" + l; open(F[l], "wb").write(t); h.update(t)
        w = sorted({x for s in L[1::2] for x in re.findall(r"[^\W\d_]{4,9}", s) if not x.isascii()})
        w = [x for x in w if all(unicodedata.category(c)[0] == "L" for c in x)]
        ph = sorted({x for s in L[1::2] for x in re.findall(r"(?<!\w)[^\W\d_]{3,9} [^\W\d_]{3,9}(?!\w)", s) if not x.isascii()})
        for kind, xs in (("word", random.Random(1231).sample(w, 40)), ("phrase", random.Random(1232).sample(ph, 20))):
            for i, x in enumerate(xs): P.append(("%s-%s-%d" % (l, kind, i), ("(?i)" + x).encode(), l)); h.update(x.encode() + b"\n")
    if h.hexdigest()[:16] != POP_SHA: sys.exit("VOID: the population is not the listed one: %s, listed %s" % (h.hexdigest()[:16], POP_SHA))
    return P, F


def emit(pcrec, work, pat, enc, deny):
    a = [pcrec, "--features", "all", "-p", "rx", "-e", enc] + (["-I", work + "/an", "--analysis", "u8flat"] if enc == "utf8" else []) + (["--memfn=" + OFF] if deny else [])
    c = subprocess.run(a + ["-o", "-", "--pattern", pat], capture_output=True, check=True).stdout
    d = work + "/b/" + hashlib.sha256(c + K.DRV.encode()).hexdigest()[:20]
    if not os.path.exists(d + "/x"):
        os.makedirs(d, exist_ok=True); open(d + "/m.c", "w").write(K.DRV)
        subprocess.run(a + ["-o", d + "/rx.c", "--pattern", pat], check=True); subprocess.run(["gcc", "-O2", "-w", "-I" + d, d + "/m.c", "-o", d + "/x"], check=True)
    return c, d + "/x"


def cells(pcrec, work):
    """[(kind, name, file, (x before, x after), (O, N, mO, mN, same), hashes)] of every cell whose C differs in more than stamps and comments"""
    from multiprocessing.pool import ThreadPool
    F = K.files(work); os.makedirs(work + "/an", exist_ok=True); shutil.copy(HERE + "/u8flat.txt", work + "/an/u8flat.rxt")
    for k, v in CRAFT.items(): F[k] = work + "/files/" + k; open(F[k], "wb").write(v)
    pop, lang = population(work); F.update(lang)
    mv = [l.rstrip(b"\n") for l in open(HERE + "/movers_byte.txt", "rb") if l.strip()]
    if len(pop) != 660 or len(mv) != 12: sys.exit("VOID: population %d and %d, listed 660 and 12" % (len(pop), len(mv)))
    C = [(k, p, p.encode(), f, "byte") for k, p, f in NAMED] + [("pop", n, p, f, "utf8") for n, p, f in pop] + [("pop", p.decode("latin-1"), p, f, "byte") for p in mv for f in ("english", "csource", "apache")]
    data = {k: open(f, "rb").read() for k, f in F.items()}
    share = lambda f, s: 100 * sum(data[f].count(bytes([x])) for x in s) / len(data[f]) if s else 100.0

    def one(c):
        kind, name, p, f, enc = c; (a, x), (b, y) = [emit(pcrec, work, p, enc, d) for d in (True, False)]
        if strip(a) == strip(b): return None
        o, n = scanset(a), scanset(b); return kind, name, f, (x, y), (share(f, o), share(f, n), len(o) or 256, len(n) or 256, o == n), (sha(strip(a)), sha(strip(b)))
    with ThreadPool(3) as t: R = t.map(one, C, 4)
    if None in R[:len(NAMED)] or None in R[-36:]: sys.exit("VOID: a named cell or a mover does not move")
    return [r for r in R if r], len(C), F


def judge(out, noise=True):
    """The table's verdict, then D221 addendum 1. out: verdict3's cells."""
    v = verdict(out, noise); over = [c for c in out if c[0] != "pop" and c[6] > OWNER]
    return v if not over or v[0] in "123456" else "%s; OWNER %d named cell(s) above x%.2f (D221 add. 1)" % (v, len(over), OWNER)


def row4(c): return c[6] > BAND and (klass(*c[1:6]) in ("rarer", "old-dense") or klass(*c[1:6]) == "same" and c[0] != "crafted")


def drill():
    r = subprocess.run([sys.executable, HERE + "/../looklocdes3_evidence/verdict3.py"], capture_output=True, text=True, check=True).stdout.strip(); print(r)
    ok = [("real", 6, .1, 1, 1, 0, .1, .1, 1), ("pop", 1, .5, 1, 1, 0, .6, .6, 1), ("random", .4, .4, 1, 1, 0, 1, 1, 1), ("crafted", 0, 50, 1, 1, 0, 200, 197, 1)]
    few = ok[:3] + [("crafted", 0, 50, 1, 1, 0, 1.6, 1.6, 1)]; n = ("real", .05, .96, 2, 1, 0)
    D = [("8 GO", few, True), ("8 GO; OWNER 1", few + [(*n, 2.2, 2.44, 1)], True), ("8 GO", few + [(*n, 1.65, 1.6, 1)], True), ("8 GO; OWNER 1", few + [(*n, 1.651, 1.6, 1)], True), ("8 GO; OWNER 1", ok, True),
         ("7 OWNER a loss larger than counted; OWNER 1", few + [(*n, 4., 2.44, 1)], True), ("8 GO", few + [("pop", .05, .96, 2, 1, 0, 1.7, 1.7, 1)] + [("pop", 1, .5, 1, 1, 0, .3, .3, 1)] * 3, True),
         ("4 STOP", few + [("real", .96, .05, 1, 1, 0, 1.7, .9, 1)], True), ("1 STOP", few + [(*n, 2.2, 2.44, 0)], True), ("2 none", few + [(*n, 2.2, 2.44, 1)], False),
         ("6 STOP", few + [("pop", .05, .96, 2, 1, 0, 9., 9., 1)] * 2, True), ("5 STOP", [("real", 6, .1, 1, 1, 0, .5, .1, 1)] + few[1:], True), ("3 none", few[1:], True)]
    bad = [(w, judge(c, q)) for w, c, q in D if not judge(c, q).startswith(w) or w == "8 GO" and "OWNER" in judge(c, q)]
    print("drill: %d outcomes of this script's rule, wrong %s" % (len(D), bad))
    if bad or not r.endswith("wrong []"): sys.exit("VOID: the drill is wrong")


def main():
    drill()
    if sys.argv[1] == "--drill": return
    mode, pcrec, work = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]); C, asked, F = cells(pcrec, work)
    print("cells asked %d, whose C moves %d (named %d, population %d)" % (asked, len(C), sum(c[0] != "pop" for c in C), sum(c[0] == "pop" for c in C)))
    key = lambda c: (c[0], c[1], c[2])
    if mode == "--count":
        from multiprocessing.pool import ThreadPool
        ins = lambda c: [(K.instr(x, F[c[2]], 3) - K.instr(x, F[c[2]], 1)) / 2 for x in c[3]]
        with ThreadPool(3) as t: R = t.map(ins, C, 4)
        with open(HERE + "/counted.tsv", "w", encoding="latin-1") as o:
            o.write("# kind\tpattern\tfile\tO %\tN %\tclass\tafter/before, instructions:u of one find-all pass\tC before\tC after (sha256, stamps and comments aside)\n")
            for c, (a, b) in zip(C, R): o.write("%s\t%s\t%s\t%.3f\t%.3f\t%s\t%.6f\t%s\t%s\n" % (*key(c), *c[4][:2], klass(*c[4]), b / a, *c[5]))
        return
    rows = [l.rstrip("\n").split("\t") for l in open(HERE + "/counted.tsv", encoding="latin-1") if not l.startswith("#")]
    counted = {tuple(r[:3]): float(r[6]) for r in rows}
    if set(counted) != {key(c) for c in C}: sys.exit("VOID: counted.tsv does not hold this cell set")
    hashes = {tuple(r[:3]): tuple(r[7:9]) for r in rows}; moved = [key(c) for c in C if hashes[key(c)] != c[5]]
    if moved: sys.exit("VOID: this compiler's C is not the C counted, %d cells, first %r: count again and commit" % (len(moved), moved[0]))
    same = lambda c: K.one(c[3][0], F[c[2]], 0)[1] == K.one(c[3][1], F[c[2]], 0)[1]
    pred = [(c[0], *c[4], counted[key(c)], counted[key(c)], same(c)) for c in C]
    print("the counts, through the verdict table:", judge(pred), "; answers differ in", sum(not p[8] for p in pred))
    print("re-reads and row 4 by count:", [key(c) for c, p in zip(C, pred) if row4(p)])
    if mode == "--dry-run": return
    if mode != "--run": sys.exit("unknown mode " + mode)
    done = sorted(glob.glob(HERE + "/timing_raw*.tsv"))
    if len(done) >= 3: sys.exit("VOID: three runs are recorded here; the unit goes to main with their null cells")
    for f in done:
        if re.search(r"(?m)^# VERDICT \d (?!none)", open(f, encoding="latin-1").read()): sys.exit("VOID: %s holds a verdict; a run with a verdict is never repeated" % f)
    raw = open(HERE + time.strftime("/timing_raw_%Y%m%dT%H%M%SZ.tsv", time.gmtime()), "x", encoding="latin-1")
    note = lambda s: (print(s, flush=True), raw.write("# " + s.replace("\n", "\n#   ") + "\n"), raw.flush())
    load = lambda when: note("load %s: %s; loadshame --present: %s" % (when, open("/proc/loadavg").read().strip(), subprocess.run([HERE + "/../../../../scripts/loadshame", "--present"], capture_output=True, text=True).stdout.strip() or "nothing"))
    note("commit %s; compiler sha256 %s; counted.tsv sha256 %s" % (sys.argv[4] if len(sys.argv) > 4 else "NOT GIVEN", sha(open(pcrec, "rb").read()), sha(open(HERE + "/counted.tsv", "rb").read()))); load("at the start")
    raw.write("# kind\tpattern\tfile\tO %\tN %\tclass\tcounted\ttimed\tpairs\tanswers\tfirst reading (9 pairs), where it was read again\n")

    def nulls(kind):
        got = []
        for f in sorted({c[2] for c in C}):
            xs = [c[3][1] for c in C if c[2] == f]; xs = (xs * 3)[:3]
            for i, x in enumerate(xs): r = K.read(x, x, F[f], 9)[0]; got.append(r); raw.write("%s\t%d\t%s\t\t\t\t\t%.4f\t9\t\t\n" % (kind, i, f, r)); raw.flush()
        return got
    null = nulls("null")
    noise = sum(.97 <= r <= 1.03 for r in null) >= .95 * len(null) and all(.90 <= r <= 1.10 for r in null)
    note("null cells %d, min %.3f max %.3f, noise rule %s" % (len(null), min(null), max(null), "met" if noise else "FAILED"))
    out = []
    for c in C:
        k = counted[key(c)]; r, eq = K.read(*c[3], F[c[2]], 9); n = 9; first = ""
        if 1.02 <= r <= 1.08 or row4((c[0], *c[4], r, k, eq)): first = "%.4f" % r; r, e2 = K.read(*c[3], F[c[2]], 27); eq &= e2; n = 27
        out.append((c[0], *c[4], r, k, eq))
        raw.write("%s\t%s\t%s\t%.3f\t%.3f\t%s\t%.4f\t%.4f\t%d\t%s\t%s\n" % (*key(c), *c[4][:2], klass(*c[4]), k, r, n, "equal" if eq else "DIFFER", first)); raw.flush()
    for c, o in zip(C, out):
        if o[0] != "pop" or o[6] > BAND: print("%s\t%s\t%s\t%s\tO %.2f N %.2f\tratio %.3f\tcounted %.3f" % (*key(c), klass(*c[4]), *c[4][:2], o[6], o[7]))
    p = [o[6] for o in out if o[0] == "pop"]; note("population %d cells, mean x%.3f, slower %d, faster %d" % (len(p), math.exp(sum(map(math.log, p)) / len(p)), sum(r > BAND for r in p), sum(r < 1 / BAND for r in p)))
    end = nulls("null-end"); note("not judged: null cells again at the end %d, min %.3f max %.3f, outside 0.97..1.03: %d" % (len(end), min(end), max(end), sum(not .97 <= r <= 1.03 for r in end)))
    note("not judged: timed over counted, median %.3f" % statistics.median(o[6] / o[7] for o in out))
    for c, o in zip(C, out):
        if row4(o): note("not judged: row 4 cell %s %s %s, timed %.3f, counted %.3f%s" % (*key(c), o[6], o[7], ": counted within 1% of 1" if abs(o[7] - 1) <= .01 else ""))
    load("at the end"); note("VERDICT " + judge(out, noise)); raw.close()


if __name__ == "__main__": main()
