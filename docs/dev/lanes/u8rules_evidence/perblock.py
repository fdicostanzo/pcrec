#!/usr/bin/env python3
"""u8ana per-block check: for every Unicode block with an assigned non-ASCII non-control
code point, generate witnesses from UCD (UnicodeData.txt + Blocks.txt) and compile each
under every arm with the frozen prototype binary; record the memchr byte(s) scanned and
whether the emitted matcher's ANSWERS agree across arms (stop rule).
usage: perblock.py UCDDIR TABDIR BIN OUT.jsonl [LIMIT]   (env U8_JOBS, default 2)"""
import sys, os, re, subprocess, hashlib, json, tempfile, concurrent.futures as cf
ucd, tab, BIN, out = sys.argv[1:5]
limit = int(sys.argv[5]) if len(sys.argv) > 5 else 0
ARMS = ["base", "T1_2", "T1_10", "T1_30", "G12_2", "G12_10", "G12_30", "G12P_2", "G12P_10", "G12P_30", "T1P_10"]
# --- UCD ---
blocks = []
for ln in open(ucd + "/Blocks.txt", encoding="utf8"):
    ln = ln.split("#")[0].strip()
    if not ln: continue
    r, name = ln.split(";")
    lo, hi = [int(x, 16) for x in r.split("..")]
    blocks.append((lo, hi, name.strip()))
gc = {}   # cp -> general category (assigned only)
rng = None
for ln in open(ucd + "/UnicodeData.txt", encoding="utf8"):
    f = ln.split(";")
    cp = int(f[0], 16)
    if f[1].endswith(", First>"): rng = cp; continue
    if f[1].endswith(", Last>"):
        for c in range(rng, cp + 1): gc[c] = f[2]
        rng = None; continue
    gc[cp] = f[2]
def ok(c): return c >= 0x80 and gc.get(c, "Cn") not in ("Cc", "Cs", "Co", "Cn")
def lead(c): return chr(c).encode("utf8")[0]
work = []
for lo, hi, name in blocks:
    cps = [c for c in range(max(lo, 0x80), hi + 1) if ok(c)]
    if not cps: continue
    ls = [c for c in cps if gc[c][0] in "LS"]
    C = ls[0] if ls else cps[0]
    rule = "first L*/S*" if ls else "FALLBACK first non-control (no letter/symbol)"
    nxt = next((c for c in range(C + 1, 0x110000) if ok(c)), None)
    leads = {lead(c) for c in cps}
    work.append(dict(block=name, lo=lo, hi=hi, C=C, D=nxt, rule=rule, gc=gc[C], leads=sorted(leads), n=len(cps)))
if limit: work = work[:limit]
def env_for(arm):
    env = dict(os.environ); env.pop("U8R_COUNTS", None); env.pop("U8R_P", None)
    if arm != "base":
        env["U8R_COUNTS"] = "%s/%s.txt" % (tab, arm.replace("G12P", "G12").replace("T1P", "T1"))
        if "P_" in arm: env["U8R_P"] = "1"
    return env
def comp(pat, arm):
    p = subprocess.run(["nice", "timeout", "60", BIN, "-p", "rx", "-e", "utf8", "--features", "lookaround", "--emit-main", "-o", "-", "--pattern", pat],
                       capture_output=True, env=env_for(arm))
    return p.stdout.decode("utf8", "replace") if p.returncode == 0 else None
def scan(txt):
    if txt is None: return None
    return sorted({int(m) for m in re.findall(r'memchr\w*\([^;]*?,\s*(\d+)\s*,', txt)})
def answers(txt, subjects):
    d = tempfile.mkdtemp(dir=os.environ["PCREC_TMPDIR"] + "/scratch/u8ana")
    c = d + "/m.c"; open(c, "w").write(txt)
    g = subprocess.run(["nice", "timeout", "120", "gcc", "-O0", "-w", "-o", d + "/m", c], capture_output=True)
    if g.returncode: return "GCCFAIL"
    res = []
    for s in subjects:
        r = subprocess.run(["timeout", "10", d + "/m", s], capture_output=True)
        res.append((r.returncode, r.stdout.decode("utf8", "replace")))
    subprocess.run(["rm", "-rf", d])
    return res
def job(w):
    C, D = chr(w["C"]), chr(w["D"])
    shapes = {"lookbehind": ("(?<=%s)x" % C, ["%sx" % C, "x", "a%sxx" % C, "%s%sx" % (C, C)]),
              "literal": ("a%sb" % C, ["a%sb" % C, "ab", "xa%sbab%sb" % (C, C)]),
              "class": ("[%s%s]y" % (C, D), ["%sy" % C, "%sy" % D, "y", "%s%sy" % (C, C)])}
    rec = dict(w, shapes={})
    for sh, (pat, subj) in shapes.items():
        per = {}; byhash = {}
        for a in ARMS:
            t = comp(pat, a)
            if t is None: per[a] = None; continue
            norm = re.sub(r'RX_FINDINGS .*|\.findings\s*=\s*"[^"]*",?', '', t)
            h = hashlib.md5(norm.encode()).hexdigest()
            per[a] = scan(t); byhash.setdefault(h, (a, t))
        ans = {}
        for h, (a, t) in byhash.items(): ans[h] = answers(t, subj)
        same = len({json.dumps(v) for v in ans.values()}) == 1
        rec["shapes"][sh] = dict(pat=pat, scan=per, distinct_c=len(byhash), answers_same=same)
    return rec
os.makedirs(os.environ["PCREC_TMPDIR"] + "/scratch/u8ana", exist_ok=True)
with cf.ThreadPoolExecutor(int(os.environ.get("U8_JOBS", "2"))) as ex, open(out, "w") as f:
    for rec in ex.map(job, work):
        f.write(json.dumps(rec) + "\n"); f.flush()
sys.stderr.write("== perblock COMPLETE: %d blocks\n" % len(work))
