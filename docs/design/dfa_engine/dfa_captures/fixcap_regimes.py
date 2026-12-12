# lane fixcap2: per-regime populations of the admitted manifest (r228 M3)
# lane fixcap3 (r230 F13): the unbounded-quantifier test no longer reads `(?+N)` / `(?-N)` (a relative
# subroutine call) as a `+`; lazy unbounded rows are counted beside it; every regime's population is
# printed per (source, encoding) cell so an EMPTY cell is named, not inferred.
import csv, sys, os, re
sys.path.insert(0, os.environ["SPIKE_DIR"])
import oracle
fact, census = sys.argv[1], sys.argv[2]
cen = {}
for r in csv.DictReader(open(census), delimiter="\t", quoting=csv.QUOTE_NONE):
    cen[(r["pattern_esc"], r["enc"], r["flags"])] = r
dec = lambda s: s.encode("latin-1").decode("unicode_escape").encode("latin-1")
n = empty = unb = lazy = anch = endd = 0; pref = {}; cells = {}
UNB = re.compile(rb"(?<!\\)(?<!\(\?)[*+]|\{\d+,\}")
LAZY = re.compile(rb"(?<!\\)(?:[*+]|\{\d+,\})\?")
def cell(reg, r):
    src = "corpus" if r["origin"].startswith("corpus") else "bench"
    k = (reg, src if r["enc"] != "utf8" else "utf8")
    cells[k] = cells.get(k, 0) + 1
for r in csv.DictReader(open(fact), delimiter="\t", quoting=csv.QUOTE_NONE):
    if r["verdict"] != "admit": continue
    n += 1
    pat = dec(r["pattern_esc"]); utf8 = r["enc"] == "utf8"
    c = cen.get((r["pattern_esc"], r["enc"], r["flags"]))
    pf = (c["prefilter"] if c else "?") or "-"
    pref[pf] = pref.get(pf, 0) + 1
    try:
        P = oracle.Pcre2(pat, r["flags"], utf8, int(r["ncaps"]) - 1)
        mt_empty = P.rx.search(b"", 0) is not None
    except Exception as e:
        print("refused", r["pattern_esc"], e); mt_empty = False
    if mt_empty: empty += 1; cell("R6", r)
    else:
        for g in ("R1", "R5"): cell(g, r)
    for g in ("R2", "R4"): cell(g, r)
    if UNB.search(pat):
        unb += 1; cell("R3", r)
        if LAZY.search(pat): lazy += 1
    if pat.startswith(b"^") or pat.startswith(b"\\A"): anch += 1
    if pat.endswith(b"$") or pat.endswith(b"\\z") or pat.endswith(b"\\Z"): endd += 1
print("admitted %d; matches the empty subject (no filler: R6 only, no R1/R5 cell) %d; contains an unbounded quantifier (R3 reachable, upper bound) %d; starts ^ or \\A %d; ends $ \\z \\Z %d" % (n, empty, unb, anch, endd))
print("of the unbounded, with a lazy unbounded quantifier (R3's long span may not be reached by the leftmost match) %d" % lazy)
for g in ("R1", "R2", "R3", "R4", "R5", "R6"):
    print(g, " ".join("%s=%d" % (s, cells.get((g, s), 0)) for s in ("corpus", "bench", "utf8")))
print("today's prefilter column (census.tsv, captures-on):", sorted(pref.items()))
