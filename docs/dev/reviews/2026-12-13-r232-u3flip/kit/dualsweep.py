#!/usr/bin/env python3
"""kit/dualsweep.py OUTDIR [--enc byte|utf8] [--jobs N] [--patterns FILE] [--extra "flags"]

THE DUAL IDENTITY (coordinator's job): over the corpus (every pattern /
pattern-esc row of tests/**/*.rxt in the SUBJECT tree, --features all, -p rx)
compares, after kit/norm.sh's abi normalization:
  pairA: BASE `pcrec-harness --harness=product`  vs  SUBJECT `pcrec`          (the flip claim)
  pairB: BASE `pcrec`                            vs  SUBJECT `pcrec -fno-long-lookaround-dfa` (the deny restores BASE)
  pairC: BASE `pcrec`                            vs  SUBJECT `pcrec`          (the mover list)
Each side: stdout .c+.h bytes (normalized), rc, stderr. Writes OUTDIR/<enc>.tsv:
  idx  pairA  pairB  pairC  baseeng  subjeng  pattern(escaped)
with SAME / DIFF-C / DIFF-RC / DIFF-ERR per pair.
"""
import sys, os, subprocess, argparse, concurrent.futures as cf, hashlib, re
sys.path.insert(0, "/home/pcrec/projects/pcrec/scripts")
R = "/var/tmp/pcrec-pcrec/scratch/crit-u3flip"
SUBJ = "/home/pcrec/projects/pcrec/worktrees/crit-u3flip"
BASEB = R + "/base/build"
ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("--enc", default="byte")
ap.add_argument("--jobs", type=int, default=6)
ap.add_argument("--patterns"); ap.add_argument("--extra", default="")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

def decode_escape(s):
    out = bytearray(); b = s.encode("utf-8", "surrogateescape"); i = 0; n = len(b)
    while i < n:
        c = b[i]
        if c == 0x5C and i + 1 < n:
            x = b[i + 1]
            if x == ord('t'): out.append(9); i += 2; continue
            if x == ord('n'): out.append(10); i += 2; continue
            if x == ord('r'): out.append(13); i += 2; continue
            if x == 0x5C: out.append(0x5C); i += 2; continue
            if x == ord('x') and i + 3 < n:
                try: out.append(int(bytes(b[i+2:i+4]), 16)); i += 4; continue
                except ValueError: pass
        out.append(c); i += 1
    return bytes(out)

pats = []
if a.patterns:
    pats = [l.rstrip("\n").encode("utf-8", "surrogateescape") for l in open(a.patterns, encoding="utf-8", errors="surrogateescape") if l.strip() and not l.startswith("#")]
else:
    files = []
    for dp, dn, fn in os.walk(SUBJ + "/tests"):
        for f in fn:
            if f.endswith(".rxt"): files.append(os.path.join(dp, f))
    seen = set()
    for f in sorted(files):
        r = subprocess.run([SUBJ + "/build/pcrec", "--list-source", f], capture_output=True)
        if r.returncode: continue
        for line in r.stdout.decode("utf-8", "surrogateescape").splitlines():
            if line.startswith("#"): continue
            fl = line.split("\t")
            if len(fl) >= 5 and fl[0] in ("pattern", "pattern-esc"):
                p = decode_escape(fl[4])
                if p not in seen: seen.add(p); pats.append(p)
encf = ["-e", "utf8"] if a.enc == "utf8" else []
extra = a.extra.split()
NORM = re.compile(rb'(\(abi |PCREC_RX_ABI_H(?: \+ 0\)\) != | )|\.abi = )11[67]\b')
def norm(b):
    out = []
    for l in b.split(b"\n"):
        if b"(abi " in l or b"PCREC_RX_ABI_H" in l or b".abi =" in l:
            l = re.sub(rb'\b11[67]\b', b'ABI', l)
        out.append(l)
    return b"\n".join(out)

def comp(argv, pat, d, tag):
    os.makedirs(os.path.join(d, tag), exist_ok=True)
    o = os.path.join(d, tag, "rx.c")
    for f in (o, o[:-2] + ".h"):
        if os.path.exists(f): os.remove(f)
    try:
        r = subprocess.run(argv + ["-p", "rx", "--features", "all"] + encf + extra + ["-o", o, "--pattern", pat], capture_output=True, timeout=120)
        rc, err = r.returncode, r.stderr
    except subprocess.TimeoutExpired:
        return (b"", "TIMEOUT", b"", "?")
    c = b""
    for f in (o, o[:-2] + ".h"):
        if os.path.exists(f): c += open(f, "rb").read(); os.remove(f)
    eng = re.search(rb'#define RX_ENGINE "([^"]*)"', c)
    return (norm(c), rc, err.replace(b"116", b"ABI").replace(b"117", b"ABI"), eng.group(1).decode() if eng else "-")

def cmp(x, y):
    if x[1] != y[1]: return "DIFF-RC"
    if x[0] != y[0]: return "DIFF-C"
    if x[2] != y[2]: return "DIFF-ERR"
    return "SAME"

def job(i):
    p = pats[i]; d = os.path.join(a.out, "w", "%d" % (i % 64)); os.makedirs(d, exist_ok=True)
    d = os.path.join(d, str(i)); os.makedirs(d, exist_ok=True)
    bl = comp([BASEB + "/pcrec-harness", "--harness=product"], p, d, "bl")
    b = comp([BASEB + "/pcrec"], p, d, "b")
    s = comp([SUBJ + "/build/pcrec"], p, d, "s")
    sd = comp([SUBJ + "/build/pcrec", "-fno-long-lookaround-dfa"], p, d, "sd")
    for t in ("bl", "b", "s", "sd"):
        try: os.rmdir(os.path.join(d, t))
        except OSError: pass
    try: os.rmdir(d)
    except OSError: pass
    return i, cmp(bl, s), cmp(b, sd), cmp(b, s), b[3], s[3], bl[3]

with open(os.path.join(a.out, a.enc + ".tsv"), "w") as o, cf.ThreadPoolExecutor(a.jobs) as ex:
    o.write("idx\tA_lever_vs_subj\tB_base_vs_subjdeny\tC_base_vs_subj\tbase_eng\tsubj_eng\tbaselever_eng\tpattern\n")
    for res in ex.map(job, range(len(pats))):
        i = res[0]
        o.write("%d\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n" % (res + (pats[i].decode("utf-8", "backslashreplace").encode("unicode_escape").decode("ascii"),)))
print("dualsweep: DONE n=%d enc=%s" % (len(pats), a.enc))
