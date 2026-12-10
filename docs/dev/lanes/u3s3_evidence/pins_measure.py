#!/usr/bin/env python3
"""u3s3 step-3 binding measurement over rev11_arms.py's PINS x (auto, dfa, pf).

VERDICT RULES, fixed before any data was read:
 R1 SITE: the step-3 binary's site per pin-arm EQUALS rev111_site.txt's
    SITE_designed. Observed site: the driver's `DFABUILD\tdecline=product\tsite=X`
    line (lb -> A, cells -> B, any other X -> C); no such line and RX_ENGINE
    "dfa" -> admit; under -fprefilter no line -> yields. Any difference is a finding.
 R2 DECLINED (a decline line, auto arm): RX_ENGINE_SEL "declined-lookaround-dfa";
    the WHY names the site (A "lower bound", B "cells > budget", C neither);
    the artifact cmp-equal to build/pcrec's (today's default) after removing
    THE STAMP LINE SET (RX_ENGINE_SEL, RX_ENGINE_WHY, .engine_why, the
    `forced by:` comment); the facts listing (--emit-facts=byte,utf8) equal
    after removing its RX_ENGINE_SEL / RX_ENGINE_WHY rows; stderr equal
    (trace lines removed).
 R3 --engine=dfa arm with a decline line: rc and stderr EQUAL build/pcrec's.
 R4 -fprefilter arm: NO decline line, and bytes, rc and stderr EQUAL
    build/pcrec -fprefilter's.
 R5 SEQUENCE: for every declined pin-arm, the step-3 trace build's fired
    `fallback` rows EQUAL ["decline-product"] + the BASE trace build's
    (main 2619c16e8, no lever) for the same pattern and arm.
Scratch only."""
import os, re, sys, subprocess, csv
from concurrent.futures import ThreadPoolExecutor
W = os.environ["W"]; S = os.environ["S"]
EV = os.path.join(W, "docs/dev/lanes/u3plan_evidence")
sys.path.insert(0, EV)
import importlib.util
spec = importlib.util.spec_from_file_location("arms", os.path.join(EV, "rev11_arms.py"))
src = open(os.path.join(EV, "rev11_arms.py")).read()
# only the PINS table + its helpers: execute up to ALL_ARMS
ns = {}
exec(src[:src.index("# Every arm the design pins")].split('"""', 2)[-1] if False else
     src[:src.index("# Every arm the design pins")], ns)
PINS = ns["PINS"]
DES = {}
for r in csv.DictReader(open(os.path.join(EV, "rev111_site.txt")), delimiter="\t"):
    if r.get("arm") and r.get("SITE_designed"):
        DES[(r["pattern"], r["arm"])] = r["SITE_designed"]
ARMS = [("auto", ""), ("dfa", "--engine=dfa"), ("pf", "-fprefilter")]
HARN = W + "/build/pcrec-harness"; PC = W + "/build/pcrec"
TSTEP = S + "/tr/harness_step"; TBASE = S + "/tr/harness_base"
STAMP = re.compile(rb'^(#define RX_ENGINE_SEL |#define RX_ENGINE_WHY |    \.engine_why = |/\* Engine: ).*\n', re.M)
FSTAMP = re.compile(rb'^[a-z0-9]+\tRX_ENGINE_(SEL|WHY)\t.*\n', re.M)
TRACE = re.compile(rb'^(DFABUILD|DFACHK|CANDTRACE)\t.*\n', re.M)


def run(argv, d, pat, env=None, out=True):
    os.makedirs(d, exist_ok=True); o = os.path.join(d, "a.c")
    if os.path.exists(o): os.remove(o)
    a = argv + (["-o", o] if out else []) + ["--pattern", pat]
    try:
        r = subprocess.run(a, capture_output=True, timeout=600, env=env)
    except subprocess.TimeoutExpired:
        return {"rc": "TIMEOUT", "err": b"", "out": b"", "c": b""}
    c = open(o, "rb").read() if out and os.path.exists(o) else b""
    return {"rc": r.returncode, "err": r.stderr, "out": r.stdout, "c": c}


def stamp(c, n):
    m = re.search(rb'#define RX_' + n.encode() + rb' "(.*)"', c)
    return m.group(1).decode("utf8", "replace") if m else ""


def seq(err):
    return [l.split(b"\t")[3].split(b" ")[0].decode() for l in err.split(b"\n")
            if l.startswith(b"CANDTRACE\tfallback\t")]


def job(item):
    tag, grp, pat, base = item
    out = []
    for arm, af in ARMS:
        d = os.path.join(S, "pins", re.sub(r"[^A-Za-z0-9_-]", "_", tag + "_" + arm))
        fl = ["--features", "all", "-p", "rx"] + base.split() + af.split()
        env = dict(os.environ, PCREC_DFA_BUILD_TRACE="1")
        T = run([HARN, "--harness=product"] + fl, d + "/T", pat, env=env)
        D = run([PC] + fl, d + "/D", pat)
        m = re.search(rb'DFABUILD\tdecline=product\tsite=(\S+)', T["err"])
        dsite = m.group(1).decode() if m else ""
        eng = stamp(T["c"], "ENGINE")
        if dsite:
            obs = "A" if dsite == "lb" else "B" if dsite == "cells" else "C"
        elif arm == "pf":
            obs = "yields"
        elif T["rc"] == 0 and eng == "dfa":
            obs = "admit"
        else:
            obs = "rc%s:%s" % (T["rc"], eng or "-")
        des = DES.get((pat, arm), "?")
        notes = []
        if obs != des: notes.append("R1 site %s != designed %s" % (obs, des))
        terr = TRACE.sub(b"", T["err"]); derr = D["err"]
        if dsite and arm == "auto":
            if stamp(T["c"], "ENGINE_SEL") != "declined-lookaround-dfa": notes.append("R2 stamp " + stamp(T["c"], "ENGINE_SEL"))
            why = stamp(T["c"], "ENGINE_WHY")
            want = {"A": "lower bound", "B": "cells > budget"}.get(obs)
            if not why.startswith("lookaround DFA: ") or (want and want not in why) or (obs == "C" and "cells > budget" in why):
                notes.append("R2 why '%s'" % why)
            if STAMP.sub(b"", T["c"]) != STAMP.sub(b"", D["c"]) or not T["c"]: notes.append("R2 artifact differs beyond the stamp set")
            Ft = run([HARN, "--harness=product", "--emit-facts=byte,utf8"] + fl, d + "/Ft", pat, out=False)
            Fd = run([PC, "--emit-facts=byte,utf8"] + fl, d + "/Fd", pat, out=False)
            if FSTAMP.sub(b"", Ft["out"]) != FSTAMP.sub(b"", Fd["out"]) or not Fd["out"]: notes.append("R2 facts differ beyond the stamp rows")
            if terr != derr: notes.append("R2 stderr differs")
        if dsite and arm == "dfa":
            if T["rc"] != D["rc"] or terr != derr: notes.append("R3 rc/stderr %s/%s vs %s/%s" % (T["rc"], terr[:80], D["rc"], derr[:80]))
        if arm == "pf":
            if dsite: notes.append("R4 a decline line under -fprefilter")
            if T["c"] != D["c"] or T["rc"] != D["rc"] or terr != derr: notes.append("R4 differs from build/pcrec -fprefilter")
        sq = sb = None
        if dsite:
            Q = run([TSTEP, "--harness=product"] + fl, d + "/Q", pat)
            B = run([TBASE] + fl, d + "/B", pat)
            sq, sb = seq(Q["err"]), seq(B["err"])
            if sq != ["decline-product"] + sb: notes.append("R5 seq %s vs base %s" % (sq, sb))
            if b"invariant" in Q["err"].lower(): notes.append("R5 trace invariant: " + Q["err"].decode("utf8", "replace")[-200:])
        out.append("\t".join([tag, grp, arm, des, obs, dsite or "-", str(T["rc"]), eng or "-",
                              stamp(T["c"], "ENGINE_SEL") or "-", str(len(T["c"])),
                              ",".join(sq) if sq is not None else "-", ",".join(sb) if sb is not None else "-",
                              "; ".join(notes) or "ok", stamp(T["c"], "ENGINE_WHY")[:90], pat[:60]]))
        subprocess.run(["rm", "-rf", d])
    return out


rows = []
with ThreadPoolExecutor(int(os.environ.get("J", "8"))) as ex:
    for o in ex.map(job, PINS):
        rows += o
print("tag\tgroup\tarm\tdesigned\tobserved\tdsite\trc\tengine\tsel\tbytes\tseq_step\tseq_base\tverdict\twhy\tpattern")
for r in rows: print(r)
bad = [r for r in rows if r.split("\t")[12] != "ok"]
print("\npin-arms: %d; findings: %d" % (len(rows), len(bad)))
