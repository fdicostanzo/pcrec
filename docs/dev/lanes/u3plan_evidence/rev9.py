#!/usr/bin/env python3
"""u3rev9 (checkers.md REVISION 9): the re-scored size-policy population.

ONE population: the 522 movers of movers_4a887001c.tsv (520 vm->dfa + the 2
same-engine artifact movers) plus the r190 witnesses (F1/F5/F6, the r161 reps,
the lower-bound edge). Per pattern, measured on the build tree (W):
  D = build/pcrec (today's default)        -> <job>/D/art.c
  L = build/pcrec-harness --harness=product -> <job>/L/art.c   (r190 ruling 4:
      two dirs, ONE basename, so D and L differ only where the compile differs)
  N = $N1M/pcrec-harness --harness=product, a reference build with
      -DPCREC_MAX_AUTO_DFA_ELEMS=1000000: N1's mandatory-only, AUTO-only,
      per-attempt elements budget at 1M, i.e. F3's "a product column of N1's
      row" simulated with today's code (its fallback is today's overflow
      ladder, so only its COST and WHETHER it fires are read, never its bytes).
Columns: instructions:u (perf, one run), bytes, engine/sel per arm; L's emitted
table cells (sum and max of rx_*_next_state[N]); L's DFABUILD trace (max
interned states, summed charge, refused sites); each lookaround body's min/max
width (sre, characters; pcrec's width fact, bytes, where sre cannot parse);
the lower bound LB = max over bodies of (min width + 1) states.
Scratch only (OUTDIR); the committed extract is rev9_<base>.tsv.
"""
import csv, os, re, sys, subprocess, shutil, warnings
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings("ignore")
try:
    import re._parser as sp
except ImportError:
    import sre_parse as sp

W = os.environ["W"]; OUT = os.environ["OUTDIR"]; N1M = os.environ["N1M"]
EV = os.path.join(W, "docs/dev/lanes/u3plan_evidence")
os.makedirs(OUT, exist_ok=True)


def r161(rep):
    alts = "|".join("%s(?<=%s%s{1,250})" % (chr(ord('n') + i), chr(ord('a') + i), chr(ord('n') + i)) for i in range(13))
    return "(?:%s){%d}" % (alts, rep)


# (tag, pattern, flags) ; flags: subset of {"utf8","ucp","i"}
WITNESS = [
    ("w:r161rep1", r161(1), ""), ("w:r161rep2", r161(2), ""), ("w:r161rep5", r161(5), ""),
    ("w:r161rep10", r161(10), ""),
    ("w:ucp", "(?<!é)\\w+", "utf8 ucp"),
    ("w:ab64", "(?<=ab{64})b*", ""), ("w:ab32", "(?<=ab{32})b*", ""), ("w:ab36", "(?<=ab{36})b*", ""),
    ("w:y300", "x(?=y{300})", ""),
    # F1 (SIZEPOLICY-1): the subset blow-up class and the x8-x9 grower
    ("w:F1-aab13", "(?<=a[ab]{13})b*", ""), ("w:F1-AZ12", "(?<=[A-Z][A-Za-z]{12})x", ""),
    ("w:F1-adot12", "(?<=a.{12})x", ""), ("w:F1-dw10", "(?<=\\d\\w{10})\\s", ""),
    # F5 (SIZEPOLICY-5): the states-cap and emit-cap exits
    ("w:F5-adot14", "(?<=a.{14})x", ""), ("w:F5-aab14", "(?<=a[ab]{14})b*", ""),
    ("w:F5-adot13", "(?<=a.{13})x", ""),
    # F6 (SIZEPOLICY-6): large today, product about today's price
    ("w:F6-zz12", "(?<=zz)[ab]*a[ab]{12}c", ""), ("w:F6-zz13", "(?<=zz)[ab]*a[ab]{13}c", ""),
    # the lower bound's edge (Manager ruling 2): a counted body around the state cap
    ("w:LB-a2000", "(?<=a{2000})x", ""), ("w:LB-a8000", "(?<=a{8000})x", ""),
    ("w:LB-a31999", "(?<=a{31999})x", ""), ("w:LB-a32000", "(?<=a{32000})x", ""),
    ("w:LB-ahead32000", "x(?=y{32000})", ""), ("w:LB-nest", "(?<=(?:ab{99}){400})x", ""),
]

LOOK_OPEN = re.compile(r"\(\?(?:<?[=!*])|\(\*(?:pla|plb|nla|nlb|napla|naplb|positive_look(?:ahead|behind)|"
                       r"negative_look(?:ahead|behind)|non_atomic_positive_look(?:ahead|behind)):")


def bodies(p):
    """Each lookaround body's text (balanced parens; escapes, \\Q..\\E and classes skipped)."""
    out = []; i = 0; n = len(p)
    while i < n:
        m = LOOK_OPEN.match(p, i)
        if m:
            j = m.end(); depth = 1; k = j
            while k < n and depth:
                c = p[k]
                if c == "\\":
                    if p.startswith("\\Q", k):
                        e = p.find("\\E", k + 2); k = n if e < 0 else e + 2; continue
                    k += 2; continue
                if c == "[":
                    k += 1
                    if k < n and p[k] == "^": k += 1
                    if k < n and p[k] == "]": k += 1
                    while k < n and p[k] != "]":
                        if p[k] == "\\": k += 2; continue
                        if p.startswith("[:", k):
                            e = p.find(":]", k + 2); k = k + 1 if e < 0 else e + 2; continue
                        k += 1
                    k += 1; continue
                if c == "(": depth += 1
                elif c == ")": depth -= 1
                k += 1
            if depth == 0:
                out.append(p[j:k - 1])
            i = m.end(); continue
        c = p[i]
        if c == "\\":
            if p.startswith("\\Q", i):
                e = p.find("\\E", i + 2); i = n if e < 0 else e + 2; continue
            i += 2; continue
        if c == "[":
            i += 1
            if i < n and p[i] == "^": i += 1
            if i < n and p[i] == "]": i += 1
            while i < n and p[i] != "]":
                if p[i] == "\\": i += 2; continue
                i += 1
            i += 1; continue
        i += 1
    return out


def sre_width(body):
    try:
        lo, hi = sp.parse(body).getwidth()
        return lo, hi
    except Exception:
        return None


def pcrec_width(body, fl):
    a = [W + "/build/pcrec", "--features", "all", "--emit-facts"]
    if "utf8" in fl: a += ["-e", "utf8"]
    if "i" in fl.split(): a.append("-i")
    try:
        r = subprocess.run(a + ["--pattern", "(?:" + body + ")"], capture_output=True, timeout=120)
    except subprocess.TimeoutExpired:
        return None
    for l in r.stdout.decode("utf8", "replace").split("\n"):
        f = l.split("\t")
        if len(f) > 6 and f[1] == "width":
            m = re.match(r"\[(\d+),(\d+|inf)", f[6])
            if m:
                return int(m.group(1)), (10 ** 9 if m.group(2) == "inf" else int(m.group(2)))
    return None


def args(b, fl, lever):
    a = [b, "--features", "all", "-p", "rx"]
    if lever: a.append("--harness=product")
    f = fl.split()
    if "i" in f: a.append("-i")
    if "utf8" in f: a += ["-e", "utf8"]
    if "ucp" in f: a.append("--ucp")
    return a


def stamps(o):
    st = {}; cells = []
    if not os.path.exists(o) or not os.path.getsize(o):
        return st, 0, 0
    data = open(o, "rb").read()
    for l in data.split(b"\n"):
        if l.startswith(b"#define RX_ENGINE"):
            f = l.decode("utf8", "replace").split(None, 2)
            if len(f) == 3: st[f[1]] = f[2].strip().strip('"')
    for m in re.finditer(rb"rx_[a-z_]*?next_state\[([0-9]+)\]", data):
        cells.append(int(m.group(1)))
    return st, len(data), cells


def run(argv, d, pat, perf=True, env=None):
    os.makedirs(d, exist_ok=True); o = os.path.join(d, "art.c")
    cmd = ([b"nice", b"-n", b"19", b"perf", b"stat", b"-x", b",", b"-e", b"instructions:u", b"--"] if perf else [b"nice", b"-n", b"19"]) \
        + [x.encode() for x in argv] + [b"-o", o.encode(), b"--pattern", pat]
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=900, env=env)
    except subprocess.TimeoutExpired:
        return {"rc": "TIMEOUT"}
    err = r.stderr.decode("utf8", "replace"); ins = ""
    for l in err.split("\n"):
        f = l.split(",")
        if len(f) > 2 and f[2].startswith("instructions"): ins = f[0]
    st, n, cells = stamps(o)
    res = {"rc": r.returncode, "ins": ins, "bytes": n, "eng": st.get("RX_ENGINE", "-"),
           "sel": st.get("RX_ENGINE_SEL", "-"), "cells_sum": sum(cells) if cells else 0,
           "cells_max": max(cells) if cells else 0, "err": err}
    return res


def job(item):
    tag, pat, fl, src = item
    d = os.path.join(OUT, "j", re.sub(r"[^A-Za-z0-9_.-]", "_", tag))
    D = run(args(W + "/build/pcrec", fl, False), os.path.join(d, "D"), pat)
    L = run(args(W + "/build/pcrec-harness", fl, True), os.path.join(d, "L"), pat)
    N = run(args(N1M + "/pcrec-harness", fl, True), os.path.join(d, "N"), pat)
    T = run(args(W + "/build/pcrec-harness", fl, True), os.path.join(d, "T"), pat, perf=False,
            env=dict(os.environ, PCREC_DFA_BUILD_TRACE="1"))
    mx = 0; chg = 0; refused = []
    for l in T.get("err", "").split("\n"):
        if l.startswith("DFABUILD"):
            m = re.search(r"site=(\S+)", l); s = m.group(1) if m else "?"
            mi = re.search(r"interned=(\d+)", l); mc = re.search(r"charged=(\d+)", l)
            if mi: mx = max(mx, int(mi.group(1)))
            if mc: chg += int(mc.group(1))
            if "refused" in l: refused.append(s)
    ps = pat.decode("utf8", "replace")
    lo_all = []; hi_all = []; wsrc = "sre"
    for b in bodies(ps):
        w = sre_width(b)
        if w is None:
            w = pcrec_width(b, fl); wsrc = "pcrec"
        if w is None:
            wsrc = "none"; continue
        lo_all.append(w[0]); hi_all.append(w[1])
    minw = max(lo_all) if lo_all else -1
    maxw = max(hi_all) if hi_all else -1
    lb = (minw + 1) if minw >= 0 else -1
    shutil.rmtree(d, ignore_errors=True)
    row = [tag, src, fl or "-", len(lo_all), wsrc, minw, maxw if maxw < 10 ** 8 else "inf", lb,
           D.get("rc"), D.get("ins"), D.get("bytes"), D.get("eng"), D.get("sel"),
           L.get("rc"), L.get("ins"), L.get("bytes"), L.get("eng"), L.get("sel"), L.get("cells_sum"), L.get("cells_max"),
           mx, chg, ",".join(refused) or "-",
           N.get("rc"), N.get("ins"), N.get("eng"), N.get("sel"),
           pat.decode("latin-1").encode("unicode_escape").decode()[:120]]
    return "\t".join(map(str, row))


HDR = ["tag", "src", "flags", "nbodies", "wsrc", "minw", "maxw", "LB", "D_rc", "D_ins", "D_bytes", "D_eng", "D_sel",
       "L_rc", "L_ins", "L_bytes", "L_eng", "L_sel", "L_cells_sum", "L_cells_max", "L_max_interned", "L_charge_sum",
       "L_refused", "N_rc", "N_ins", "N_eng", "N_sel", "pattern"]


def main():
    items = []
    for r in csv.DictReader(open(os.path.join(EV, "movers_4a887001c.tsv")), delimiter="\t"):
        if not r["idx"].isdigit():
            continue
        pat = r["pattern_esc"].encode().decode("unicode_escape").encode("latin-1")
        fl = []
        if r["enc"] in ("utf8", "utf-8") or "u" in r["flags"]: fl.append("utf8")
        if "i" in r["flags"]: fl.append("i")
        items.append(("m" + r["idx"], pat, " ".join(fl), r["src"]))
    only = os.environ.get("ONLY")
    for tag, pat, fl in WITNESS:
        items.append((tag, pat.encode("utf8"), fl, "witness"))
    if only:
        items = [x for x in items if re.search(only, x[0])]
    print("\t".join(HDR))
    with ThreadPoolExecutor(int(os.environ.get("PROCS", "8"))) as ex:
        for line in ex.map(job, items):
            print(line, flush=True)


if __name__ == "__main__":
    main()
