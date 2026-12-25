"""classes.tsv [+ split3 output]: what the split changes in the stamps, and the instruction means per class (search form)."""
import csv, collections, math, sys
csv.field_size_limit(1 << 24)
rd = lambda f: list(csv.DictReader(open(f), delimiter="\t", quoting=csv.QUOTE_NONE)); C = collections.Counter
R = rd(sys.argv[1]); print("patterns", len(R), "today's prefilter", C(r["t_VM_PREFILTER"] for r in R))
A = [r for r in R if r["t_VM_PREFILTER"] == "hybrid"]
print("match-here text, today against split:", C(r["match_text"] for r in A))
for k in "ENGINE ENGINE_WHY RESUME_FRAMES TRAIL_FRAMES STEP_BUDGET WORK_BUDGET VM_FRAMELESS VM_PROGRAM_BYTES VM_ENTRY_SHAPE DFA_SCAN DFA_START DFA_PREFILTER".split():
    print("  RX_%s changes on %d of %d" % (k, sum(r["t_" + k] != r["s_" + k] for r in A), len(A)))
print(C((r["t_DFA_SCAN"], r["s_DFA_SCAN"]) for r in A).most_common())
print("differs:", [r["pattern_esc"][:50] for r in A if r["match_text"] != "same"][:6])
if len(sys.argv) > 2:
    cls = {(r["enc"], r["pattern_esc"]): r["s_DFA_SCAN"] for r in A}
    G = collections.defaultdict(list)
    for r in rd(sys.argv[2]):
        k = (r["enc"], r["pattern_esc"])
        if k in cls and r["same"] == "same": G[(cls[k], r["cell"], r["kind"])].append((float(r["split"]) / max(1, float(r["today"])), r["pattern_esc"][:40]))
    for c in sorted(set(cls.values())):
        print("class %-16s %3d" % (c, sum(v == c for v in cls.values())), end="")
        for cell in (("size", "-"), ("one", "s"), ("sparse4096", "s"), ("none4096", "s"), ("dense4096", "f"), ("here", "m")):
            x = sorted(G.get((c,) + cell, []))
            print(" | %s n%d %.2f max %.2f worse %d" % (cell[0], len(x), math.exp(sum(math.log(max(a, 1e-9)) for a, _ in x) / len(x)), x[-1][0], sum(a > 1.044 for a, _ in x)) if x else " | %s -" % cell[0], end="")
        print()
