"""the timing set of fixcap_design.md section 6: per class (the split's search form) the 12 byte corpus patterns lowest by
sha256 of the pattern text, guards left out, and how far the set's instruction mean is from its class's.
  python3 timeset.py classes.tsv split_0.tsv"""
import csv, sys, hashlib, math, collections
csv.field_size_limit(1 << 24)
rd = lambda f: list(csv.DictReader(open(f), delimiter="\t", quoting=csv.QUOTE_NONE))
C = {(r["enc"], r["pattern_esc"]): r for r in rd(sys.argv[1]) if r["t_VM_PREFILTER"] == "hybrid"}
D = collections.defaultdict(dict); src = {}
for r in rd(sys.argv[2]):
    k = (r["enc"], r["pattern_esc"]); src[k] = r["src"]
    if k in C and r["same"] == "same": D[k][(r["cell"], r["kind"])] = float(r["split"]) / max(1, float(r["today"]))
REG = {"S": [("sparse4096", "s"), ("one", "s")], "N": [("none4096", "s")], "F": [("dense4096", "f"), ("one", "f")], "H": [("here", "m")]}
def val(k, g):   # first cell the pattern has
    return next((D[k][c] for c in REG[g] if c in D[k]), None)
gm = lambda x: math.exp(sum(math.log(max(a, 1e-3)) for a in x) / len(x)) if x else float("nan")
sha = lambda k: hashlib.sha256(k[1].encode().decode("unicode_escape").encode("latin1")).hexdigest()
guard = [k for k in C if any(val(k, g) is not None and val(k, g) > 1.044 for g in "SNF")]
bench = [k for k in C if src[k] != "corpus"]
byte = lambda k: not k[0].startswith("utf") and k not in guard and k not in bench
print("guards by the counts (> 1.044 in S, N or F):", len(guard))
for k in guard: print("   ", k[0] or "byte", C[k]["s_DFA_SCAN"], " ".join("%s %.2f" % (g, val(k, g)) for g in "SNF" if val(k, g)), k[1][:80])
print("%-14s %4s %4s " % ("class", "all", "byte"), "regime: class mean / set mean, for sets of 12, 16, 20")
for c in ("attempt", "cover", "rev-end", "unanchored", "landmark-walk"):
    A = [k for k in C if C[k]["s_DFA_SCAN"] == c]; B = sorted((k for k in A if byte(k)), key=sha)
    print("%-14s %4d %4d " % (c, len(A), len(B)), "  ".join("%s %.2f/%s" % (g, gm([val(k, g) for k in B if val(k, g)]), ",".join("%.2f" % gm([val(k, g) for k in B[:n] if val(k, g)]) for n in (12, 16, 20))) for g in "SNFH"))
print("%-14s %4d      " % ("bench", len(bench)), "  ".join("%s %.2f" % (g, gm([val(k, g) for k in bench if val(k, g)])) for g in "SNFH"))
