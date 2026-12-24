#!/usr/bin/env python3
"""lane capdesign2: three artifacts of every resolved captures-only pattern (recount.tsv: 503) from ONE compiler, the
trial (trial2.patch): CAPMODE unset = today, `move` = the whole pattern on the DFA, `split` = today's hybrid whose
SEARCH ends at the DFA's span and fills the groups by addition (match-here is today's code). Per artifact the object's
size, per cell the instructions of drv3.c; every span and group of the three compared. Cells and texts are
capdesign's losses.py, plus `here-last`: the shortest match with its last byte changed so that nothing matches at 0.
  TRIAL= SCR= J=3 TUNE=0 python3 split3.py recount.tsv prose.txt > split_TUNE.tsv"""
import csv, os, re, subprocess, sys, tempfile
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "../../../..")
os.environ.setdefault("BASE", os.environ["TRIAL"])
sys.path.insert(0, os.path.join(HERE, "../capdesign_evidence"))
import losses as L
F, oracle = L.F, L.oracle
TRIAL, SCR, TUNE = os.environ["TRIAL"], os.environ["SCR"], os.environ.get("TUNE", "0")
ART = (("va", ""), ("ta", "move"), ("sa", os.environ.get("SPLIT", "splitb")))
HEAD = "src enc ncaps cell kind len matches today move split same frameless frames matchform splits pattern_esc".replace(" ", "\t")

def one(r):
    pat = F.dec(r["pattern_esc"]); fl = r["flags"]; utf8 = r["enc"] in ("utf8", "utf-8")
    nc = int(r["ncaps"]) - 1; pre = [r["src"], r["enc"], r["ncaps"]]; esc = r["pattern_esc"]
    bad = lambda m: ["\t".join(pre + [m.replace("\n", " ").replace("\t", " ")[:200]] + [""] * 11 + [esc])]
    P = oracle.Pcre2(pat, fl.replace("u", ""), utf8, nc)
    d = tempfile.mkdtemp(dir=SCR); st = {}
    for p, mode in ART:
        a = [TRIAL, "--features", "all", "--tune=" + TUNE, "-p", p, "-o", d + "/" + p + ".c"] + (["-i"] if "i" in fl else []) \
            + (["--ucp"] if "u" in fl else []) + (["-e", "utf8"] if utf8 else [])
        env = dict(os.environ); env.pop("CAPMODE", None)
        if mode: env["CAPMODE"] = mode
        q = subprocess.run(a + ["--pattern", pat], capture_output=True, timeout=300, env=env)
        if q.returncode: return bad("EMIT-FAIL " + p + q.stderr.decode("utf8", "replace"))
        st[p] = open(d + "/" + p + ".c", errors="replace").read() + open(d + "/" + p + ".h", errors="replace").read()
        q = subprocess.run(["gcc", "-O2", "-w", "-c", p + ".c", "-o", p + ".o"], cwd=d, capture_output=True, timeout=300)
        if q.returncode: return bad("CC-FAIL " + p + q.stderr.decode())
    q = subprocess.run(["gcc", "-O2", "-w", "-I", d, HERE + "/drv3.c"] + [d + "/" + p + ".o" for p, _ in ART] + ["-o", d + "/x"],
                       capture_output=True, timeout=300)
    if q.returncode: return bad("DRV-FAIL " + q.stderr.decode())
    g = lambda p, k: (re.search(r"#define %s_%s (\S+)" % (p.upper(), k), st[p]) or [0, "-"])[1]
    tail = [g("va", "VM_FRAMELESS"), g("va", "RESUME_FRAMES"), g("ta", "DFA_MATCH"),
            str(int(st["va"].replace("va", "sa").replace("VA", "SA") != st["sa"].replace("va", "sa").replace("VA", "SA"))), esc]
    sz = [str(sum(int(l.split()[1]) for l in subprocess.run(["size", "-A", d + "/" + p + ".o"], capture_output=True).stdout.decode().split("\n")
          if l.startswith((".text", ".rodata", ".data")))) for p, _ in ART]
    alone, long, fill = L.texts(P, pat, fl, utf8)
    cs = L.cells(P, alone, long, fill, utf8)
    if alone:
        w = alone[0]
        for c in b" ~Q7,x\n;\x01":
            t = w[:-1] + bytes([c])
            if utf8 and not F._valid(t): continue
            m = F.pmatch(P, t, 0, 0)
            if m is None or m[0][0] > 0: cs.append(("here-last", "m", 0, t)); break
    inp = "".join("%s %s %d %s\n" % (n, k, pos, t.hex()) for n, k, pos, t in cs)
    q = subprocess.run([ROOT + "/scripts/watchdog", "-s", "120", "-m", "2g", "-c", "100", "-S", "capdesign2", "--", d + "/x"], input=inp.encode(), capture_output=True)
    out = ["\t".join(pre + ["size", "-", "0", "0"] + sz + ["same"] + tail)]
    for l in q.stdout.decode().split("\n"):
        f = l.split("\t")
        if len(f) == 8: out.append("\t".join(pre + f + tail))
    if q.returncode or len(out) != len(cs) + 1: out += bad("RUN-RC%d rows %d of %d" % (q.returncode, len(out) - 1, len(cs)))
    return out

if __name__ == "__main__":
    R = [r for r in csv.DictReader(open(sys.argv[1]), delimiter="\t", quoting=csv.QUOTE_NONE)
         if r["engine"] == "vm" and r["why"].startswith("capture group") and r["trial_engine"] == "dfa"]
    if len(sys.argv) > 3: R = R[::int(sys.argv[3])]
    print(HEAD)
    with Pool(int(os.environ.get("J", "3"))) as p:
        for ls in p.imap(one, R):
            for l in ls: print(l)
            sys.stdout.flush()
