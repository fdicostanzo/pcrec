"""rssum.py OUT [--plants GATE_OUT THM_OUT] -- summarise an rsrun.py output and turn it into a VERDICT
(restart_theory.md section 5; rev 2, r202 RS-12: an evidence driver with no exit status is not a check).

EXIT STATUS: 0 = `VERDICT GREEN`; 1 = `VERDICT RED` with every failed condition named on its own `RED:` line:
  admit-UNSOUND > 0; THM-MISS > 0; a gated composed run wrong; NO ungated composed run wrong (the control: the
  ungated rows CAN fail, so a driver that scores every run right is caught); a faithfulness reject, crash or oracle
  error not in LISTED_GAPS; no trailer.  With --plants (the controls of section 5.8, rev 2): GATE_OUT is a run under
  RSPLANT (gate on): it must REJECT at least one planted artifact and admit-UNSOUND nothing (a gate switched off is
  caught); THM_OUT is a run under RSPLANT + RSGATE=off: its THM-MISS must be > 0 (a THEOREM verdict that shares the
  model's source agrees with a wrong machine, and is caught).

Prints: the artifact census (status x build x kind); THE FOUR COUNTS of the predicate over every restart instance;
the theorem's per-instance prediction agreement (must be total); the composed runs; the per-clause breakdown (which
restart kinds the predicate rejects and why they are unsound); the machine-level exactness of EN (an EN-false machine
with no unsound moved restart in bounds is EN's conservatism); s0-fresh vs EN; and the known-defect rows (G2)."""
import json, sys
from collections import Counter, defaultdict

RED = []
LISTED_GAPS = ("tables unread", "view-state variable", "accept value kind (D164)", "value kind", "edge/goto form")


def load(path):
    rows, done = [], None
    for l in open(path):
        r = json.loads(l)
        if "DONE" in r: done = r; continue
        rows.append(r)
    return rows, done


args = sys.argv[1:]
plants = None
if "--plants" in args:
    i = args.index("--plants"); plants = args[i + 1:i + 3]; args = args[:i]
rows, done = load(args[0])
if done is None: RED.append("no trailer (the run did not finish)")
# order-free: a pool writes records in completion order; sort so serial and parallel runs summarise identically
rows.sort(key=lambda r: (r.get("family", ""), r["pattern"], r["build"]))
print("TRAILER", done)
st = Counter((r["build"], r["status"], r.get("kind")) for r in rows)
print("\n== artifacts (build, status, kind): count")
for k, v in sorted(st.items(), key=lambda x: str(x)): print("  ", k, v)
gaps = Counter((r["build"], r.get("why", "")[:60]) for r in rows if r["status"] in ("gap", "crash", "oracle-err"))
print("\n== model gaps / crashes (build, reason): count")
for k, v in gaps.most_common(): print("  ", k, v)
for k, v in gaps.items():
    if not k[1].startswith(LISTED_GAPS): RED.append("unlisted gap/crash %r x %d" % (k, v))
ok = [r for r in rows if r["status"] == "ok"]
# rev 2 (RS-10): artifacts are not machines; a dflt and a lever artifact often carry the same machine
print("\n== distinct machines (hash of tables, init cells, W, loop form) vs artifacts, per kind / loop form")
dk = defaultdict(set); ak = Counter()
for r in ok:
    for key in ((r["kind"], "*"), ("*", r["form"]), ("*", "*")): dk[key].add(r["mhash"]); ak[key] += 1
for k in sorted(ak): print("   %-30s artifacts %6d  machines %6d" % ("%s / %s" % k, ak[k], len(dk[k])))
# dedupe identical machines? keep all (a pattern's two builds can share a machine; counted per artifact)
four = Counter(); thm = Counter(); bykind = defaultdict(Counter); wit = {}
comp = Counter()
for r in ok:
    for k, v in r["counts"].items():
        tag, lc, th, ad = k.split("|")
        four[ad] += v; thm[th] += v
        bykind[(tag, lc, r["kind"], r["form"])][ad] += v
        if ad == "admit-UNSOUND" or th == "THM-MISS":
            wit.setdefault((tag, lc, th, ad), (r["pattern"], r["build"], r["wit"][k]))
    for k, v in r["composed"].items(): comp[k] += v
print("\n== THE FOUR COUNTS (restart instances, every artifact that passed the faithfulness gate)")
for k in ("admit-sound", "reject-UNSOUND", "admit-UNSOUND", "reject-sound"): print("  %-15s %d" % (k, four[k]))
print("\n== theorem prediction vs actual:", dict(thm))
if four["admit-UNSOUND"]: RED.append("admit-UNSOUND %d" % four["admit-UNSOUND"])
if thm["THM-MISS"]: RED.append("THM-MISS %d" % thm["THM-MISS"])
for k, v in wit.items(): print("   WITNESS", k, v)
print("\n== composed runs (row|gated|answer-right): count")
for k, v in sorted(comp.items()): print("   ", k, v)
gw = sum(v for k, v in comp.items() if k.endswith("|True|False"))
uw = sum(v for k, v in comp.items() if k.endswith("|False|False"))
print("   gated wrong %d; ungated wrong %d (moved landings under each row's rule; `ct0` also writes FRESH on a no-move landing)" % (gw, uw))
if gw: RED.append("gated composed wrong %d" % gw)
if not uw: RED.append("ungated composed wrong 0 (the control: the ungated rows must be seen to fail)")
print("\n== per restart kind (tag, landing class, machine kind, loop form): admit-sound / reject-UNSOUND / admit-UNSOUND / reject-sound")
for k in sorted(bykind):
    c = bykind[k]; print("   %-52s %9d %9d %5d %9d" % ("%s %s %s %s" % k, c["admit-sound"], c["reject-UNSOUND"], c["admit-UNSOUND"], c["reject-sound"]))
# machine-level exactness of EN, per artifact: does an unsound FRESH moved restart with the accept read exist?
print("\n== machine level (per DISTINCT machine): EN, s0-fresh, and whether a FRESH read-accept restart is unsound in bounds")
ml = Counter(); exs = defaultdict(list); seen_m = set()
for r in ok:
    P = r["pred"]
    def uns(tags, classes=("ct", "d", "g")):
        return any(v for k, v in r["counts"].items()
                   if k.split("|")[0] in tags and k.split("|")[1] in classes and k.endswith("UNSOUND"))
    unsound_any = uns(("fresh-move-read", "fresh-nomove-read", "none"))
    unsound_dom_short = uns(("fresh-move-read",), ("ct", "d"))
    if r["mhash"] in seen_m: continue                   # one line per MACHINE (RS-10), not per artifact
    seen_m.add(r["mhash"])
    key = (r["kind"], "EN" if P["en"] else "en-false", "s0fresh" if P["s0fresh"] else "s0f-false",
           "unsound-fresh-restart" if unsound_any else "none-unsound", "dom-move-unsound" if unsound_dom_short else "-")
    ml[key] += 1
    if len(exs[key]) < 4: exs[key].append(r["pattern"] + " [" + r["build"] + "]")
for k, v in sorted(ml.items()): print("   %-90s %6d  e.g. %s" % (k, v, "; ".join(exs[k])))
print("\n== known-defect rows (G2) and the W = 3 family (G3, r202 RS-16), and their unsound kinds")
for r in rows:
    if r.get("family") not in ("G2", "G3"): continue
    if r["status"] != "ok": print("   %-34s %-5s %s %s" % (r["pattern"], r["build"], r["status"], r.get("why", "")[:70])); continue
    bad = {k: v for k, v in r["counts"].items() if "UNSOUND" in k}
    agg = Counter()
    for k, v in bad.items(): agg[k.split("|")[0] + "/" + k.split("|")[1] + "/" + k.split("|")[3]] += v
    print("   %-34s %-5s %s W=%s %s pred=%s" % (r["pattern"], r["build"], r["kind"], r["W"], r["form"],
                                              {k: r["pred"][k] for k in ("s0fresh", "en", "obsfree", "endfree")}))
    for k, v in sorted(agg.items()): print("        %-40s %d" % (k, v))

# ---- the plant controls (RS-12) ----
if plants:
    g_rows, g_done = load(plants[0]); t_rows, t_done = load(plants[1])
    rej = sum(1 for r in g_rows if r["status"] == "gap" and r.get("why", "").startswith("model end != libpcre2"))
    g_unsound = sum(v for r in g_rows if r["status"] == "ok" for k, v in r["counts"].items() if k.endswith("admit-UNSOUND"))
    t_miss = sum(v for r in t_rows if r["status"] == "ok" for k, v in r["counts"].items() if "|THM-MISS|" in k)
    print("\n== plant controls: gate run: %d planted artifacts rejected by the faithfulness gate, admit-UNSOUND %d; "
          "gate-off run: THM-MISS %d" % (rej, g_unsound, t_miss))
    if g_done is None or t_done is None: RED.append("a plant control run has no trailer")
    if not rej: RED.append("plant control: the faithfulness gate rejected no planted artifact")
    if g_unsound: RED.append("plant control: admit-UNSOUND %d with the gate on" % g_unsound)
    if not t_miss: RED.append("plant control: THM-MISS 0 on planted machines with the gate off (the theorem shares the model's source)")
print()
for x in RED: print("RED:", x)
print("VERDICT", "RED" if RED else "GREEN")
sys.exit(1 if RED else 0)
