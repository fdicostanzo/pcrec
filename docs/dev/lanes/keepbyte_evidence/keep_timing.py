#!/usr/bin/env python3
"""keep_timing.py -- KEEP's timing run (docs/design/memfn/look_locate.md, "Timing verdicts": the protocol,
the named cells and KEEP's verdict table were fixed there before any data; ../looklocdes5_evidence/keepverdict.py is that table).

  keep_timing.py --count PCREC WORK   counted ratios (perf, instructions:u) of every cell -> counted.tsv here; COMMIT it first
  keep_timing.py --dry-run PCREC WORK files, hashes, builds, cells, the drill; times nothing
  keep_timing.py --run PCREC WORK     the timing, in a cleared window on a quiet box; prints the verdict

ONE pcrec binary on both sides, ONE difference: before = --memfn=no-lone-byte, after = the default. A cell is the median
ratio of 9 before/after pairs, the order alternating, at least 20 ms a run. Every file gets 3 null cells (the same
executable against itself): the run is good when 95% of them lie in 0.97..1.03 and none outside 0.90..1.10. A cell
between 1.02 and 1.08, or one that would give the STOP of row 4, is read once more with 27 pairs and the second reading
stands. A run with a verdict is never repeated; one without may be, twice."""
import glob, hashlib, math, os, random, re, subprocess, sys, tarfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../../../.."); sys.path.insert(0, HERE + "/../looklocdes5_evidence"); sys.dont_write_bytecode = True
from keepverdict import verdict
PIN = "98e1a5253"
FILES = {"english": (56203, "fa4a4750e6e8857c"), "csource": (1045268, "334b032c754f4f1a"), "apache": (1000000, "43cfdc461a4ccecd"), "synthlog": (999960, "a91f736b7e118a4c"),
         "json": (1048576, "316ba42d5b2b9096"), "keyvalue": (1048576, "014ac184ad45959e"), "randprint": (262144, "5091150c35849018")}   # cells3.txt
CRAFT = {"c-keyon": (b"key=on ", 1 << 20), "c-keyab16k": (b"key=ab ", 1 << 14), "c-foo12": (b"foo12,", 1 << 20), "c-foo12sp": (b"foo12," + b"mnopr uvw 3\n" * 4, 1 << 20),
         "c-late4k": (b" " * 4096 + b"\na", 1 << 20)}   # r293 C7: 4 KiB without the needed byte, then one match
KEY = r"(?<=key=)[a-z ]*,"
NAMED = [("cure", KEY, "c-keyon"), ("cure", KEY, "keyvalue"), ("cure", r"(?<=key=)[a-z]+[^#]*d(?:$|^)", "c-keyab16k"), ("real", r"q=[^&]*&", "english"), ("real", KEY, "english"),
         ("real", r"foo\d*,", "english"), ("real", r"(?<=ab|b)\d*e", "csource"), ("real", r"(?<=ab|b)a", "json"), ("dense", r"foo\d*,", "c-foo12"), ("dense", r"foo\d*,", "c-foo12sp"),
         ("real", r"(?m)^a", "c-late4k")]   # named by main at r293, before any timing: the known worst shape; above x1.65 the owner decides (D221)
DRV = r"""
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include "rx.c"
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e3+t.tv_nsec/1e6;}
int main(int c,char**v){(void)c;FILE*f=fopen(v[1],"rb");if(!f)return 2;fseek(f,0,2);size_t n=(size_t)ftell(f);rewind(f);unsigned char*s=malloc(n+1);if(fread(s,1,n,f)!=n)return 2;
int R=atoi(v[2]);long m=0;unsigned long h=0;double t0=0;for(int r=0;r<=R;r++){if(r==1||!R)t0=now();size_t at=0;m=0;h=0;while(at<=n){ptrdiff_t o[RX_NCAPS][2];int rc=rx_search(s,n,at,o);if(rc<0)return 3;if(!rc)break;
m++;h=h*31+(unsigned long)o[0][0]*7+(unsigned long)o[0][1];at=(size_t)o[0][1];if(o[0][1]==o[0][0])at++;}}
printf("%.9f %ld:%lu\n",R?(now()-t0)/R:0.0,m,h);return 0;}
"""


def files(work):
    """name -> path; every file from the pinned commit or generated, held to its hash (a wrong hash voids the run)."""
    d = work + "/files"; os.makedirs(d, exist_ok=True); src = work + "/pin"
    if not os.path.isdir(src):
        tar = work + "/pin.tar"
        subprocess.run(["git", "-C", ROOT, "archive", "-o", tar, PIN, "README.md", "CONTRIBUTING.md", "docs/guide", "src/gen/emit_dfa.c", "docs/dev/optloop/wf/wf_census.json",
                        "third_party/elastic-examples-apache-logs-bc53b584", "third_party/synth-log-lines-v1"], check=True)
        with tarfile.open(tar) as t: t.extractall(src, filter="data")
    r = lambda *g: b"\n".join(open(f, "rb").read() for q in g for f in sorted(glob.glob(src + "/" + q)))[:1 << 20]
    q = random.Random(1221); n = "alice bob carol dave erin frank grace heidi".split(); s = "ok done failed pending error queued".split(); h = "web1 web2 db1 cache1".split(); l = "info warn error debug".split()
    kv = "".join("ts=%d level=%s host=%s user=%s id=%d status=%s size=%d\n" % (1700000000 + 7 * i, q.choice(l), q.choice(h), q.choice(n), q.randrange(10**6), q.choice(s), q.randrange(10**5))
                 for i in range(14000)).encode()[:1 << 20]
    q.randbytes(1 << 18)      # spanreg.py draws its `random` file here: the next draw depends on it
    data = {"english": r("README.md", "CONTRIBUTING.md", "docs/guide/*.md"), "csource": r("src/gen/emit_dfa.c"), "json": r("docs/dev/optloop/wf/wf_census.json"), "keyvalue": kv,
            "apache": r("third_party/elastic*/apache_logs.txt")[:1000000], "synthlog": r("third_party/synth*/synthetic_log_lines.txt"), "randprint": bytes(q.randrange(32, 127) for _ in range(1 << 18))}
    bad = ["%s: %d bytes %s, listed %d %s" % (k, len(data[k]), hashlib.sha256(data[k]).hexdigest()[:16], *FILES[k]) for k in FILES if (len(data[k]), hashlib.sha256(data[k]).hexdigest()[:16]) != FILES[k]]
    if bad: sys.exit("VOID: a file is not the listed one: " + "; ".join(bad))
    data.update({k: u * (n // len(u)) for k, (u, n) in CRAFT.items()})
    for k, v in data.items(): open(d + "/" + k, "wb").write(v)
    return {k: d + "/" + k for k in data}


def build(pcrec, work, pat, deny):
    c = subprocess.run([pcrec, "--features", "all", "-e", "byte", "-p", "rx"] + (["--memfn=no-lone-byte"] if deny else []) + ["-o", "-", "--pattern", pat], capture_output=True, check=True).stdout
    d = work + "/b/" + hashlib.sha256(c + DRV.encode()).hexdigest()[:20]
    if not os.path.exists(d + "/x"):
        os.makedirs(d, exist_ok=True); open(d + "/rx.c", "wb").write(c); open(d + "/m.c", "w").write(DRV)
        subprocess.run([pcrec, "--features", "all", "-e", "byte", "-p", "rx"] + (["--memfn=no-lone-byte"] if deny else []) + ["-o", d + "/rx.c", "--pattern", pat], check=True)
        subprocess.run(["gcc", "-O2", "-w", "-I" + d, d + "/m.c", "-o", d + "/x"], check=True)
    return d + "/x"


def cells(pcrec, work):
    pop = [l.rstrip("\n") for l in open(HERE + "/movers_byte.txt", encoding="latin-1") if l.strip()]
    return [(k, p, f) for k, p, f in NAMED] + [("pop", p.encode("latin-1"), f) for p in pop for f in FILES]


def one(x, f, reps): t, a = subprocess.run([x, f, str(reps)], capture_output=True, check=True, text=True).stdout.split(); return float(t), a


def count(x, f):
    """The repeats that make one run of x last 20 ms, by running it: one count per side (a shared one ran a quadratic side
    100,000 times), and never from a single cold pass (351 of 429 runs were then under 15 ms). 2026-12-23."""
    n = 1
    while (ms := one(x, f, n)[0] * n) < 22: n = max(n + 1, min(n * 100, math.ceil(n * 24 / max(ms, 1e-6))))
    return n


def read(x0, x1, f, pairs):
    """(median ratio, answers equal)"""
    n1, n0 = count(x1, f), count(x0, f); R = []; eq = True
    for i in range(pairs):
        a, b = (one(x0, f, n0), one(x1, f, n1)) if i % 2 == 0 else (one(x1, f, n1), one(x0, f, n0))[::-1]
        eq &= a[1] == b[1]; R.append(b[0] / a[0])
    return sorted(R)[pairs // 2], eq


def instr(x, f, reps): return int(subprocess.run(["perf", "stat", "-e", "instructions:u", "-x,", x, f, str(reps)], capture_output=True, text=True, check=True).stderr.split(",")[0])


def main():
    mode, pcrec, work = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]); F = files(work); C = cells(pcrec, work)
    X = {p: (build(pcrec, work, p, True), build(pcrec, work, p, False)) for p in {c[1] for c in C}}
    same = [p for p, (a, b) in X.items() if a == b]
    print("cells %d (named %d, population %d), patterns %d, C equal with and without the switch: %d" % (len(C), len(NAMED), len(C) - len(NAMED), len(X), len(same)))
    if same: sys.exit("VOID: a pattern does not move: %r" % same[:3])
    name = lambda c: (c[0], c[1] if isinstance(c[1], str) else c[1].decode("latin-1"), c[2])
    if mode == "--count":
        with open(HERE + "/counted.tsv", "w", encoding="latin-1") as o:
            o.write("# kind\tpattern\tfile\tafter/before, instructions:u of one find-all pass\n")
            for c in C:
                a, b = [(instr(x, F[c[2]], 3) - instr(x, F[c[2]], 1)) / 2 for x in X[c[1]]]; o.write("%s\t%s\t%s\t%.6f\n" % (*name(c), b / a))
        return
    counted = {tuple(l.rstrip("\n").split("\t")[:3]): float(l.split("\t")[3]) for l in open(HERE + "/counted.tsv", encoding="latin-1") if not l.startswith("#")}
    if set(counted) != {name(c) for c in C}: sys.exit("VOID: counted.tsv does not hold this cell set")
    pred = [(c[0], 1, counted[name(c)], counted[name(c)], one(X[c[1]][0], F[c[2]], 0)[1] == one(X[c[1]][1], F[c[2]], 0)[1]) for c in C]
    print("the counts, through the verdict table:", verdict(pred))
    if mode == "--dry-run": return
    null = []
    for f in F:
        for p in (r"foo\d*,", KEY, r"q=[^&]*&"): null.append((read(X[p][1], X[p][1], F[f], 9)[0], f, p))
    noise = sum(.97 <= r <= 1.03 for r, _, _ in null) >= .95 * len(null) and all(.90 <= r <= 1.10 for r, _, _ in null)
    print("null cells %d, min %.3f max %.3f, noise rule %s" % (len(null), min(null)[0], max(null)[0], "met" if noise else "FAILED"))
    out = []
    for c in C:
        k = counted[name(c)]; r, eq = read(*X[c[1]], F[c[2]], 9); n = 9
        if 1.02 <= r <= 1.08 or c[0] == "cure" and r > math.sqrt(k): r, e2 = read(*X[c[1]], F[c[2]], 27); eq &= e2; n = 27
        out.append((c[0], 1, r, k, eq)); print("%s\t%s\t%s\tratio %.4f\tcounted %.4f\tpairs %d%s" % (*name(c), r, k, n, "" if eq else "\tANSWERS DIFFER"), flush=True)
    print("VERDICT", verdict(out, noise))


if __name__ == "__main__": main()
