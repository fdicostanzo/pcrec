#!/usr/bin/env python3
"""lane capdesign: LOSSES FIRST. For every admitted pattern of recount.tsv (TRIAL compiles it as "dfa", BASE as "vm" for the
capture): both artifacts, the .text+.rodata of each object, and the instructions per call of drv.c's cells. Texts are
made with libpcre2 (studies/dfacap_spike/oracle.py): M = a short match, L = a long one (>= 200 bytes, when the
pattern has one), filler = a byte that starts no match. Every reported span and group is compared between the two
artifacts, and M's cells also against libpcre2.
  BASE= TRIAL= SCR= J=3 python3 losses.py recount.tsv prose.txt > losses.tsv"""
import csv, os, random, subprocess, sys, tempfile
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "../../../..")
os.environ.setdefault("SPIKE_DIR", os.path.join(ROOT, "studies/dfacap_spike"))
sys.path[:0] = [os.path.join(ROOT, "docs/design/dfa_engine/dfa_captures"), os.environ["SPIKE_DIR"]]
import fixcap_fact as F, oracle
csv.field_size_limit(1 << 24)
BASE, TRIAL, SCR = os.environ["BASE"], os.environ["TRIAL"], os.environ["SCR"]
PROSE = open(sys.argv[2], "rb").read()

def texts(P, pat, fl, utf8):
    rnd = random.Random(5); seen = {}
    for s in F.subjects(pat, fl, utf8, rnd):
        m = F.pmatch(P, s, 0, 0)
        if m and m[0][1] > m[0][0]: seen.setdefault(s[m[0][0]:m[0][1]], s)
    # keep the ones that match alone, over their whole length
    alone = [w for w in seen if (lambda m: m and m[0] == (0, len(w)))(F.pmatch(P, w, 0, 0))]
    alone.sort(key=lambda w: (len(w), w))
    long = None
    for w in alone[-40:]:
        for i in range(len(w)):
            for j in range(i + 1, min(len(w), i + 6) + 1):
                t = w[:i] + w[i:j] * (300 // (j - i)) + w[j:]
                m = F.pmatch(P, t, 0, 0)
                if m and m[0][1] - m[0][0] >= 200 and (long is None or len(t) < len(long)): long = t
            if long: break
        if long: break
    fill = None
    for c in b" ~Q7,x\n;":
        if F.pmatch(P, bytes([c]) * 64, 0, 0) is None: fill = bytes([c]); break
    return alone, long, fill

def cells(P, alone, long, fill, utf8):
    out = []
    M = alone[0] if alone else b""
    out += [("one", "s", 0, M), ("one", "f", 0, M), ("here", "m", 0, M)]
    if alone:
        mid = alone[len(alone) // 2]
        out += [("one-mid", "s", 0, mid), ("here-mid", "m", 0, mid)]
    if fill:
        out += [("none256", "s", 0, fill * 256), ("none4096", "s", 0, fill * 4096), ("here-no", "m", 0, fill * 32), ("here-no4096", "m", 0, fill * 4096)]
        for w in alone[:12]:
            t = fill * 8 + w + fill * 8; m = F.pmatch(P, t, 0, 0)
            if m and m[0][0] >= 8:
                out += [("small", "s", 0, t), ("small", "f", 0, t)]
                for n in (256, 4096):
                    out += [("sparse%d" % n, "s", 0, fill * (n - len(w) - 8) + w + fill * 8)]
                d = b"".join(rw + fill for rw in (alone[:8] * 4096))[:4096]
                if utf8:
                    while d and not F._valid(d): d = d[:-1]
                out += [("dense4096", "f", 0, d), ("dense4096", "s", 0, d)]
                pr = PROSE[:4000]
                out += [("prose4096", "s", 0, pr + b" " + w + b" "), ("prose4096", "f", 0, pr + b" " + w + b" ")]
                break
    if long:
        out += [("long", "s", 0, long), ("long", "f", 0, long), ("herelong", "m", 0, long)]
        if fill: out += [("long-in", "s", 0, fill * 8 + long + fill * 8)]
    return out

def one(r):
    pat = F.dec(r["pattern_esc"]); fl = r["flags"]; utf8 = r["enc"] in ("utf8", "utf-8")
    nc = int(r["ncaps"]) - 1; pre = [r["src"], r["enc"], r["ncaps"], r["prefilter"]]; tail = r["pattern_esc"]
    try: P = oracle.Pcre2(pat, fl.replace("u", ""), utf8, nc)
    except Exception as e: return ["\t".join(pre + ["PCRE2-REFUSED"] + [""] * 6 + [tail])]
    d = tempfile.mkdtemp(dir=SCR)
    for exe, p in ((BASE, "va"), (TRIAL, "ta")):
        a = [exe, "--features", "all", "-p", p, "-o", d + "/" + p + ".c"] + (["-i"] if "i" in fl else []) + (["--ucp"] if "u" in fl else []) \
            + (["-e", "utf8"] if utf8 else [])
        q = subprocess.run(a + ["--pattern", pat], capture_output=True, timeout=300)
        if q.returncode: return ["\t".join(pre + ["EMIT-FAIL " + p] + [""] * 6 + [tail])]
    for p in ("va", "ta"):
        q = subprocess.run(["gcc", "-O2", "-w", "-c", p + ".c", "-o", p + ".o"], cwd=d, capture_output=True, timeout=300)
        if q.returncode: return ["\t".join(pre + ["CC-FAIL " + p + q.stderr.decode()[:200].replace("\n", " ").replace("\t", " ")] + [""] * 6 + [tail])]
    q = subprocess.run(["gcc", "-O2", "-w", "-I", d, HERE + "/drv.c", d + "/va.o", d + "/ta.o", "-o", d + "/x"], capture_output=True, timeout=300)
    if q.returncode: return ["\t".join(pre + ["DRV-FAIL " + q.stderr.decode()[:300].replace("\n", " ").replace("\t", " ")] + [""] * 6 + [tail])]
    sz = [str(sum(int(l.split()[1]) for l in subprocess.run(["size", "-A", d + "/" + p + ".o"], capture_output=True).stdout.decode().split("\n")
          if l.startswith((".text", ".rodata", ".data")))) for p in ("va", "ta")]
    cs = cells(P, *texts(P, pat, fl, utf8), utf8)
    inp = "".join("%s %s %d %s\n" % (n, k, pos, t.hex()) for n, k, pos, t in cs)
    q = subprocess.run([ROOT + "/scripts/watchdog", "-s", "120", "-m", "2g", "-c", "100", "-S", "capdesign", "--", d + "/x"], input=inp.encode(), capture_output=True)
    out = ["\t".join(pre + ["size", "-", "0", "0", sz[0], sz[1], "same", tail])]
    for l in q.stdout.decode().split("\n"):
        f = l.split("\t")
        if len(f) == 7: out.append("\t".join(pre + f + [tail]))
    if q.returncode: out.append("\t".join(pre + ["RUN-RC%d" % q.returncode] + [""] * 6 + [tail]))
    return out

if __name__ == "__main__":
    R = [r for r in csv.DictReader(open(sys.argv[1]), delimiter="\t", quoting=csv.QUOTE_NONE)
         if r["engine"] == "vm" and r["why"].startswith("capture group") and r["trial_engine"] == "dfa"]
    if len(sys.argv) > 3: R = R[::int(sys.argv[3])]
    print("src enc ncaps prefilter cell kind len matches base trial same pattern_esc".replace(" ", "\t"))
    with Pool(int(os.environ.get("J", "3"))) as p:
        for ls in p.imap(one, R):
            for l in ls: print(l)
            sys.stdout.flush()
