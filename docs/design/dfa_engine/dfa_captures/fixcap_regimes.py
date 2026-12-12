# lane fixcap2: per-regime populations of the admitted manifest (r228 M3)
import csv, sys, os, re
sys.path.insert(0, os.environ["SPIKE_DIR"])
import oracle
fact, census = sys.argv[1], sys.argv[2]
cen = {}
for r in csv.DictReader(open(census), delimiter="\t", quoting=csv.QUOTE_NONE):
    cen[(r["pattern_esc"], r["enc"], r["flags"])] = r
dec = lambda s: s.encode("latin-1").decode("unicode_escape").encode("latin-1")
n = empty = unb = anch = endd = 0; pref = {}
for r in csv.DictReader(open(fact), delimiter="\t", quoting=csv.QUOTE_NONE):
    if r["verdict"] != "admit": continue
    n += 1
    pat = dec(r["pattern_esc"]); utf8 = r["enc"] == "utf8"
    c = cen.get((r["pattern_esc"], r["enc"], r["flags"]))
    pf = (c["prefilter"] if c else "?") or "-"
    pref[pf] = pref.get(pf, 0) + 1
    try:
        P = oracle.Pcre2(pat, r["flags"], utf8, int(r["ncaps"]) - 1)
        if P.rx.search(b"", 0) is not None: empty += 1
    except Exception as e:
        print("refused", r["pattern_esc"], e)
    if re.search(rb"(?<!\\)[*+]|\{\d+,\}", pat): unb += 1
    if pat.startswith(b"^") or pat.startswith(b"\\A"): anch += 1
    if pat.endswith(b"$") or pat.endswith(b"\\z") or pat.endswith(b"\\Z"): endd += 1
print("admitted %d; matches the empty subject (no filler: R6 only, no R1/R5 cell) %d; contains an unbounded quantifier (R3 reachable, upper bound) %d; starts ^ or \\A %d; ends $ \\z \\Z %d" % (n, empty, unb, anch, endd))
print("today's prefilter column (census.tsv, captures-on):", sorted(pref.items()))
