"""rssum.py OUT -- summarise an rsrun.py output (restart_theory.md section 5).

Prints: the artifact census (status x build x kind); THE FOUR COUNTS of the predicate over every restart instance;
the theorem's per-instance prediction agreement (must be total); the composed runs; the per-clause breakdown (which
restart kinds the predicate rejects and why they are unsound); the machine-level exactness of EN (an EN-false machine
with no unsound moved restart in bounds is EN's conservatism); s0-fresh vs EN; and the known-defect rows (G2)."""
import json, sys
from collections import Counter, defaultdict

rows = []; done = None
for l in open(sys.argv[1]):
    r = json.loads(l)
    if "DONE" in r: done = r; continue
    rows.append(r)
# order-free: a pool writes records in completion order; sort so serial and parallel runs summarise identically
rows.sort(key=lambda r: (r.get("family", ""), r["pattern"], r["build"]))
print("TRAILER", done)
st = Counter((r["build"], r["status"], r.get("kind")) for r in rows)
print("\n== artifacts (build, status, kind): count")
for k, v in sorted(st.items(), key=lambda x: str(x)): print("  ", k, v)
gaps = Counter((r["build"], r.get("why", "")[:60]) for r in rows if r["status"] in ("gap", "crash", "oracle-err"))
print("\n== model gaps / crashes (build, reason): count")
for k, v in gaps.most_common(): print("  ", k, v)
ok = [r for r in rows if r["status"] == "ok"]
# dedupe identical machines? keep all (a pattern's two builds can share a machine; counted per artifact)
four = Counter(); thm = Counter(); bykind = defaultdict(Counter); wit = {}
comp = Counter()
for r in ok:
    for k, v in r["counts"].items():
        tag, lc, th, ad = k.split("|")
        four[ad] += v; thm[th] += v
        bykind[(tag, lc, r["kind"] if r["kind"] != "primed" else "primed")][ad] += v
        if ad == "admit-UNSOUND" or th == "THM-MISS":
            wit.setdefault((tag, lc, th, ad), (r["pattern"], r["build"], r["wit"][k]))
    for k, v in r["composed"].items(): comp[k] += v
print("\n== THE FOUR COUNTS (restart instances, every artifact that passed the faithfulness gate)")
for k in ("admit-sound", "reject-UNSOUND", "admit-UNSOUND", "reject-sound"): print("  %-15s %d" % (k, four[k]))
print("\n== theorem prediction vs actual:", dict(thm))
for k, v in wit.items(): print("   WITNESS", k, v)
print("\n== composed runs (row|gated|answer-right): count")
for k, v in sorted(comp.items()): print("  ", k, v)
print("\n== per restart kind (tag, landing class, machine kind): admit-sound / reject-UNSOUND / admit-UNSOUND / reject-sound")
for k in sorted(bykind):
    c = bykind[k]; print("   %-38s %9d %9d %5d %9d" % ("%s %s %s" % k, c["admit-sound"], c["reject-UNSOUND"], c["admit-UNSOUND"], c["reject-sound"]))
# machine-level exactness of EN, per artifact: does an unsound FRESH moved restart with the accept read exist?
print("\n== machine level (per artifact): EN, s0-fresh, and whether a FRESH read-accept restart is unsound in bounds")
ml = Counter(); exs = defaultdict(list)
for r in ok:
    P = r["pred"]
    def uns(tags, classes=("ct", "d", "g")):
        return any(v for k, v in r["counts"].items()
                   if k.split("|")[0] in tags and k.split("|")[1] in classes and k.endswith("UNSOUND"))
    unsound_any = uns(("fresh-move-read", "fresh-nomove-read", "none"))
    unsound_dom_short = uns(("fresh-move-read",), ("ct", "d"))
    key = (r["kind"], "EN" if P["en"] else "en-false", "s0fresh" if P["s0fresh"] else "s0f-false",
           "unsound-fresh-restart" if unsound_any else "none-unsound", "dom-move-unsound" if unsound_dom_short else "-")
    ml[key] += 1
    if len(exs[key]) < 4: exs[key].append(r["pattern"] + " [" + r["build"] + "]")
for k, v in sorted(ml.items()): print("   %-90s %6d  e.g. %s" % (k, v, "; ".join(exs[k])))
print("\n== known-defect rows (G2) and their unsound kinds")
for r in rows:
    if r.get("family") != "G2": continue
    if r["status"] != "ok": print("   %-34s %-5s %s %s" % (r["pattern"], r["build"], r["status"], r.get("why", "")[:70])); continue
    bad = {k: v for k, v in r["counts"].items() if "UNSOUND" in k}
    agg = Counter()
    for k, v in bad.items(): agg[k.split("|")[0] + "/" + k.split("|")[1] + "/" + k.split("|")[3]] += v
    print("   %-34s %-5s %s W=%s %s pred=%s" % (r["pattern"], r["build"], r["kind"], r["W"], "by-class" if r["byclass"] else "plain",
                                              {k: r["pred"][k] for k in ("s0fresh", "en", "obsfree", "endfree")}))
    for k, v in sorted(agg.items()): print("        %-40s %d" % (k, v))
