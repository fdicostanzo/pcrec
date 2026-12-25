#!/usr/bin/env python3
"""[ENG-TDFA] U4 recount (lane capdesign, 2026-12-24): the census population compiled by today's compiler (BASE) and by the
scratch trial (TRIAL = BASE + trial.patch: row 1 reads group_offsets, the success writer writes per-group lines).
One line per pattern whose captures-on build is a VM build for a capture, a refusal, or that differs in TRIAL.
  BASE=build/pcrec TRIAL=... TESTS=tests BENCH=.../bench J=3 python3 -I recount.py > recount.tsv
Compile side only; nothing is run or timed."""
import os, re, subprocess, sys
from multiprocessing import Pool
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../design/dfa_engine/dfa_captures")
sys.path.insert(0, D)
os.environ["PCREC"] = os.environ["BASE"]
import census as C
BASE, TRIAL = os.environ["BASE"], os.environ["TRIAL"]

def rows(path):
    r = subprocess.run([BASE, "--list-source", path], capture_output=True, timeout=120)
    for l in r.stdout.split(b"\n"):
        f = l.split(b"\t")
        if l.startswith(b"#") or len(f) < len(C.COLS): continue
        d = dict(zip(C.COLS, f))
        if d["kind"] in (b"pattern", b"pattern-esc"):
            yield (C.dec(d["pattern"]), d["flags"].decode(), d["encoding"].decode(),
                   b"bool-ops" in d["features"] or b"bool-ops" in d["features_only"]), d["name"].decode("utf8", "replace")

def population():
    seen, pats = {}, set()
    def add(k, tag):
        if k[0] not in pats: pats.add(k[0]); seen[k] = tag
    for root, ds, files in os.walk(os.environ["TESTS"]):
        ds.sort()
        for fn in sorted(files):
            if fn.endswith(".rxt"):
                for k, n in rows(os.path.join(root, fn)): add(k, ("corpus", os.path.relpath(os.path.join(root, fn), os.environ["TESTS"])))
    B = os.environ["BENCH"]
    for sb in sorted(os.listdir(B)):
        d = os.path.join(B, sb); f = os.path.join(d, "patterns.rxt"); pd = os.path.join(d, "patterns")
        if os.path.isfile(f):
            for k, n in rows(f): add(k, ("bench:" + sb, n))
        elif os.path.isdir(pd):
            for fn in sorted(os.listdir(pd)):
                if fn.endswith(".rx"): add((open(os.path.join(pd, fn), "rb").read(), "", "", False), ("bench:" + sb, fn[:-3]))
    return seen

def comp(exe, k, nocaps):
    pat, fl, enc, bo = k
    a = [exe, "--features", "all,bool-ops" if bo else "all", "--emit-facts", "-p", "rx"]
    if "i" in fl: a.append("-i")
    if "u" in fl: a.append("--ucp")
    if enc in ("utf8", "utf-8"): a += ["-e", "utf8"]
    if nocaps: a.append("--no-captures")
    try: r = subprocess.run(a + ["--pattern", pat], capture_output=True, timeout=300)
    except subprocess.TimeoutExpired: return {"RX_ENGINE": "TIMEOUT"}
    if r.returncode: return {"RX_ENGINE": "REFUSED", "RX_ENGINE_WHY": r.stderr.decode("utf8", "replace").split("\n")[0]}
    st = {}
    for l in r.stdout.decode("utf8", "replace").split("\n"):
        f = l.split("\t")
        if len(f) == 3 and f[1].startswith("RX_"): st.setdefault(f[1], f[2].strip('"'))
        if len(f) > 6 and f[1] == "group_offsets" and f[2] == "pattern": st["go"] = f[6]
    return st

COL = "src name enc flags boolops ncaps engine why prefilter offsets engine_nc why_nc trial_engine trial_why pattern_esc".split()
def one(it):
    k, (src, name) = it
    s = comp(BASE, k, False); t = comp(TRIAL, k, False)
    e, w = s.get("RX_ENGINE", ""), s.get("RX_ENGINE_WHY", "")
    te, tw = t.get("RX_ENGINE", ""), t.get("RX_ENGINE_WHY", "")
    cap = "capture group" in w or "captures" in w
    n = comp(BASE, k, True) if cap else {}
    keep = cap or (e, w) != (te, tw) or s.get("RX_NCAPS", "1") != "1"
    v = [src, name, k[2], k[1], str(int(k[3])), s.get("RX_NCAPS") or t.get("RX_NCAPS", ""), e, w, s.get("RX_VM_PREFILTER", ""),
         s.get("go") or t.get("go", ""), n.get("RX_ENGINE", ""), n.get("RX_ENGINE_WHY", ""), te, tw,
         k[0].decode("latin-1").encode("unicode_escape").decode()]
    return keep, e, "\t".join(x.replace("\t", " ") for x in v)

if __name__ == "__main__":
    pop = population(); eng = {}
    print("\t".join(COL))
    with Pool(int(os.environ.get("J", "3"))) as p:
        for keep, e, l in p.imap(one, list(pop.items()), chunksize=8):
            eng[e] = eng.get(e, 0) + 1
            if keep: print(l)
    print("# population %d, BASE engines %s" % (len(pop), sorted(eng.items())), file=sys.stderr)
