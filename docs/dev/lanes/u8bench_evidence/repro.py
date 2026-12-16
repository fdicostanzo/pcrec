#!/usr/bin/env python3
"""u8bench reproduction check. For every Unicode block (witnesses exactly as u8rules_evidence/perblock.py:
lookbehind `(?<=C)x`, literal `aCb`, class `[CD]y`), compile under -e utf8 with
  PROTO  = the u8rules prototype binary + env U8R_COUNTS=<counts file>   (the frozen arm)
  SHIP   = main's build/pcrec + `-I ANADIR --analysis NAME`               (no patch)
and compare (a) the emitted C with the findings stamp removed, (b) the memchr bytes scanned; also
compile with no analysis (BASE) and compare ANSWERS of the emitted matcher (gcc, run on subjects) across
every distinct emitted text of a (block, shape): an analysis moves speed, never an answer.
usage: repro.py UCDDIR COUNTSDIR ANADIR PROTO_BIN SHIP_BIN OUT.jsonl [LIMIT]   (env U8_JOBS, default 2)"""
import sys, os, re, subprocess, hashlib, json, tempfile, concurrent.futures as cf
ucd, counts, ana, PROTO, SHIP, out = sys.argv[1:7]
limit = int(sys.argv[7]) if len(sys.argv) > 7 else 0
ARMS = ["u8g2s2", "u8g2s10", "u8g2s30", "u8g2s50", "u8t1s10", "u8t0"]
blocks = []
for ln in open(ucd + "/Blocks.txt", encoding="utf8"):
    ln = ln.split("#")[0].strip()
    if not ln: continue
    r, name = ln.split(";"); lo, hi = [int(x, 16) for x in r.split("..")]
    blocks.append((lo, hi, name.strip()))
gc = {}; rng = None
for ln in open(ucd + "/UnicodeData.txt", encoding="utf8"):
    f = ln.split(";"); cp = int(f[0], 16)
    if f[1].endswith(", First>"): rng = cp; continue
    if f[1].endswith(", Last>"):
        for c in range(rng, cp + 1): gc[c] = f[2]
        rng = None; continue
    gc[cp] = f[2]
def ok(c): return c >= 0x80 and gc.get(c, "Cn") not in ("Cc", "Cs", "Co", "Cn")
work = []
for lo, hi, name in blocks:
    cps = [c for c in range(max(lo, 0x80), hi + 1) if ok(c)]
    if not cps: continue
    ls = [c for c in cps if gc[c][0] in "LS"]
    C = ls[0] if ls else cps[0]
    D = next((c for c in range(C + 1, 0x110000) if ok(c)), None)
    work.append(dict(block=name, C=C, D=D))
if limit: work = work[:limit]
def comp(pat, arm, ship):
    env = dict(os.environ); env.pop("U8R_COUNTS", None); env.pop("U8R_P", None)
    cmd = ["nice", "timeout", "60"]
    base = ["-p", "rx", "-e", "utf8", "--features", "lookaround", "--emit-main", "-o", "-", "--pattern", pat]
    if arm is None: cmd += [SHIP] + base
    elif ship: cmd += [SHIP, "-I", ana, "--analysis", arm] + base
    else:
        env["U8R_COUNTS"] = "%s/%s.txt" % (counts, arm); cmd += [PROTO] + base
    p = subprocess.run(cmd, capture_output=True, env=env)
    return p.stdout.decode("utf8", "replace") if p.returncode == 0 else None
def strip(t): return re.sub(r'RX_FINDINGS .*|\.findings\s*=\s*"[^"]*",?', '', t)
def scan(t): return None if t is None else sorted({int(m) for m in re.findall(r'memchr\w*\([^;]*?,\s*(\d+)\s*,', t)})
def stamp(t): m = re.search(r'RX_FINDINGS "([^"]*)"', t or ""); return m.group(1) if m else None
def answers(txt, subjects):
    d = tempfile.mkdtemp(dir=os.environ["PCREC_TMPDIR"] + "/scratch/u8bench")
    open(d + "/m.c", "w").write(txt)
    if subprocess.run(["nice", "timeout", "120", "gcc", "-O0", "-w", "-o", d + "/m", d + "/m.c"], capture_output=True).returncode: return "GCCFAIL"
    res = []
    for s in subjects:
        r = subprocess.run(["timeout", "10", d + "/m", s], capture_output=True)
        res.append((r.returncode, r.stdout.decode("utf8", "replace")))
    subprocess.run(["rm", "-rf", d]); return res
def job(w):
    C, D = chr(w["C"]), chr(w["D"])
    shapes = {"lookbehind": ("(?<=%s)x" % C, ["%sx" % C, "x", "a%sxx" % C, "%s%sx" % (C, C)]),
              "literal": ("a%sb" % C, ["a%sb" % C, "ab", "xa%sbab%sb" % (C, C)]),
              "class": ("[%s%s]y" % (C, D), ["%sy" % C, "%sy" % D, "y", "%s%sy" % (C, C)])}
    rec = dict(w, shapes={})
    for sh, (pat, subj) in shapes.items():
        r = dict(pat=pat, base_scan=scan(comp(pat, None, True)), arms={}); texts = {}
        for a in ARMS:
            tp, ts = comp(pat, a, False), comp(pat, a, True)
            same_text = tp is not None and ts is not None and strip(tp) == strip(ts)
            r["arms"][a] = dict(proto_scan=scan(tp), ship_scan=scan(ts), same_text=same_text,
                                same_scan=scan(tp) == scan(ts), proto_stamp=stamp(tp), ship_stamp=stamp(ts))
            if ts is not None: texts.setdefault(hashlib.md5(strip(ts).encode()).hexdigest(), ts)
        tb = comp(pat, None, True)
        if tb is not None: texts.setdefault(hashlib.md5(strip(tb).encode()).hexdigest(), tb)
        ans = {h: answers(t, subj) for h, t in texts.items()}
        r["distinct_texts"] = len(texts); r["answers_same"] = len({json.dumps(v) for v in ans.values()}) == 1
        rec["shapes"][sh] = r
    return rec
os.makedirs(os.environ["PCREC_TMPDIR"] + "/scratch/u8bench", exist_ok=True)
with cf.ThreadPoolExecutor(int(os.environ.get("U8_JOBS", "2"))) as ex, open(out, "w") as f:
    for rec in ex.map(job, work):
        f.write(json.dumps(rec) + "\n"); f.flush()
sys.stderr.write("== repro COMPLETE: %d blocks\n" % len(work))
