#!/usr/bin/env python3
"""u3rev10 (checkers.md REVISION 10): the cells budget scored AT SITE B, by
site B's own instrument (review r191 F5/F6, Manager ruling 1).

THE INSTRUMENT is a scratch counter build (CNT = its build dir), made from
this tree's src/ by u3plan_evidence/patch_counter.py (never committed to
src/; its diff is counter.patch beside this file). It adds, per compile
attempt, a running total `acells` = cells interned by MANDATORY machines:
each state `intern` (dfa.c) creates adds its row's cell count (ncls, + nchr
on an island machine); each priming row `prime_walk_body` interns adds the
priming table's ncls; an OPTIONAL machine (its build-site row's `optional`;
priming by its host's kind) adds nothing; payload/gchk tuples add nothing.
That is the unit and the two counting sites rev 10's site B names. Every
DFABUILD trace line carries `ncell`, `opt`, `acells`; a line
`DFABUILD\tattempt=N` opens each attempt; `checker_build` prints
`DFACHK\tbmin=..` (the body's minimum width in BYTES, from the body's own
NFA, `pcrec_width_walk`: the walk site A's bound reads).

Columns (one compile per row, the lever arm of the counter build, trace on):
  acells0   the largest `acells` of attempt 0 (the product-bearing attempt
            under the lever): the quantity site B compares with the budget
  pb0       attempt 0 built a checker (product-bearing)
  exit0     how attempt 0 ended: `done` (every machine built), `refused:<site>`
            (a mandatory cap refused: a site-C state/NFA exit), or `retry`
            (no refusal line but a later attempt exists: a post-build exit,
            the emit cap or N1 refusing outside a build line)
  lb        THE LOWER BOUND as rev 10 states it: the sum, over the checker
            entries of attempt 0's FIRST mandatory NFA (the DFACHK lines
            before the first non-checker build line), of (bmin + 1)
  chk_states  the interned states of those same checker builds (premise
            (1) summed: lb <= chk_states must hold on every row)
  nattempts, L_sel / L_eng (the counter build's artifact stamps; its
            artifact is byte-identical to build/pcrec-harness's, checked)
For the rows NEW in rev 10 (WITNESS10, the composed family) D and L are
also measured on this tree's build/ (instructions:u, bytes, engine), as
rev9.py does; the 546 rev-9 rows keep rev9_4a887001c.tsv's D/L columns
except the two bench:utf8 rows, re-measured under `-e utf8` (r191 F19: the
bench's utf8 sub-bench compiles with `-e utf8`, outbox O-58's argv).
Scratch only (OUTDIR); the committed extract is rev10_<base>.tsv.
"""
import csv, os, re, sys, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor

W = os.environ["W"]; OUT = os.environ["OUTDIR"]; CNT = os.environ["CNT"]
EV = os.path.join(W, "docs/dev/lanes/u3plan_evidence")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, EV)


def r161(rep):
    alts = "|".join("%s(?<=%s%s{1,250})" % (chr(ord('n') + i), chr(ord('a') + i), chr(ord('n') + i)) for i in range(13))
    return "(?:%s){%d}" % (alts, rep)


# rev9.py's 24 witnesses, verbatim (tag, pattern, flags)
WITNESS9 = [
    ("w:r161rep1", r161(1), ""), ("w:r161rep2", r161(2), ""), ("w:r161rep5", r161(5), ""),
    ("w:r161rep10", r161(10), ""),
    ("w:ucp", "(?<!é)\\w+", "utf8 ucp"),
    ("w:ab64", "(?<=ab{64})b*", ""), ("w:ab32", "(?<=ab{32})b*", ""), ("w:ab36", "(?<=ab{36})b*", ""),
    ("w:y300", "x(?=y{300})", ""),
    ("w:F1-aab13", "(?<=a[ab]{13})b*", ""), ("w:F1-AZ12", "(?<=[A-Z][A-Za-z]{12})x", ""),
    ("w:F1-adot12", "(?<=a.{12})x", ""), ("w:F1-dw10", "(?<=\\d\\w{10})\\s", ""),
    ("w:F5-adot14", "(?<=a.{14})x", ""), ("w:F5-aab14", "(?<=a[ab]{14})b*", ""),
    ("w:F5-adot13", "(?<=a.{13})x", ""),
    ("w:F6-zz12", "(?<=zz)[ab]*a[ab]{12}c", ""), ("w:F6-zz13", "(?<=zz)[ab]*a[ab]{13}c", ""),
    ("w:LB-a2000", "(?<=a{2000})x", ""), ("w:LB-a8000", "(?<=a{8000})x", ""),
    ("w:LB-a31999", "(?<=a{31999})x", ""), ("w:LB-a32000", "(?<=a{32000})x", ""),
    ("w:LB-ahead32000", "x(?=y{32000})", ""), ("w:LB-nest", "(?<=(?:ab{99}){400})x", ""),
]

# rev 10's new witnesses (r191 F1, F2, F4, F7, F20 (c)), each with its reason
WITNESS10 = [
    ("x:F1-define", "(?(DEFINE)(?<=a{9000})x)(?<=ab{3})y", ""),     # a DEFINE body: no checker
    ("x:F1-row1", "(?<=ab{3})x(?:(?<=x)){5000}y", ""),               # row 1 takes the 5,000 copies
    ("x:F1-row1-noctx", "(?<=ab{3})x(?:(?<=x)){5000}y", "noctx"),    # ... and under -fno-ctx-node they are checkers
    ("x:F2-copies", "(?:(?<=a{40})a){200}", ""),                      # 200 copies of one node (R1's shape)
    ("x:F4-crep", "(?<=ab)c{20000}", ""),                              # a counted repetition OUTSIDE the body
    ("x:F7-nfacap", "x(?=(?:y{1,50000}){3})", ""),                     # the NFA-cap exit
    ("x:F7-search", "(?<=ab)c[ab]*a[ab]{20}", ""),                     # the search-machine state cap (double exit)
    ("x:pin-two", "(?<=a{3000})x(?=y{3000})", ""),                     # two live occurrences (the SUM)
    ("x:pin-rep2", "(?:(?<=ab{40})c){2,}", ""),                        # a {2,} enclosure (c >= 2 today)
    ("x:pin-ahead", "x(?=y{9000})", ""),                               # a lookahead body
    ("x:utf8-e100", "(?<=é{100})x", "utf8"),                           # bytes, not characters
]


def composed_items():
    import importlib.util
    spec = importlib.util.spec_from_file_location("composed_fams", os.path.join(EV, "composed.py"))
    src = open(os.path.join(EV, "composed.py")).read()
    src = src[:src.index("print(")]          # the family definitions only, no run
    g = {"__name__": "composed_fams", "os": os, "re": re, "subprocess": subprocess,
         "W": W, "OUT": OUT}
    exec(compile(src.replace('W = os.environ["W"]; OUT = os.environ["OUTDIR"]', ''), "composed.py", "exec"), g)
    out = []
    for fam, fn, ks in g["FAMILIES"]:
        for k in ks:
            out.append(("c:%s%d" % (fam, k), fn(k), ""))
    return out


def args(b, fl, lever):
    a = [b, "--features", "all", "-p", "rx"]
    if lever: a.append("--harness=product")
    f = fl.split()
    if "i" in f: a.append("-i")
    if "utf8" in f: a += ["-e", "utf8"]
    if "ucp" in f: a.append("--ucp")
    if "noctx" in f: a.append("-fno-ctx-node")
    return a


def run(argv, d, pat, perf, env=None):
    os.makedirs(d, exist_ok=True); o = os.path.join(d, "art.c")
    pre = ["nice", "-n", "19"] + (["perf", "stat", "-x", ",", "-e", "instructions:u", "--"] if perf else [])
    try:
        r = subprocess.run([x.encode() for x in pre + argv + ["-o", o, "--pattern"]] + [pat],
                           capture_output=True, timeout=900, env=env)
    except subprocess.TimeoutExpired:
        return {"rc": "TIMEOUT", "err": ""}
    err = r.stderr.decode("utf8", "replace"); ins = ""
    for l in err.split("\n"):
        f = l.split(",")
        if len(f) > 2 and f[2].startswith("instructions"): ins = f[0]
    eng = sel = "-"; n = 0
    if os.path.exists(o) and os.path.getsize(o):
        data = open(o, "rb").read(); n = len(data)
        m = re.search(rb'#define RX_ENGINE "([a-z]+)"', data); eng = m.group(1).decode() if m else "?"
        m = re.search(rb'#define RX_ENGINE_SEL "([a-z-]+)"', data); sel = m.group(1).decode() if m else "?"
    return {"rc": r.returncode, "ins": ins, "bytes": n, "eng": eng, "sel": sel, "err": err}


def parse_trace(err):
    """Attempt 0's site-B figures from the counter build's trace."""
    att = -1; nat = 0; acells0 = 0; pb0 = False; refused = []; overflowed = []
    lb = 0; chk_states = 0; first_group = True; nlb = 0
    for l in err.split("\n"):
        if l.startswith("DFABUILD\tattempt="):
            att = int(l.split("=")[1]); nat += 1; continue
        if att != 0:
            continue
        if l.startswith("DFACHK"):
            pb0 = True
            if first_group:
                lb += int(re.search(r"bmin=(-?\d+)", l).group(1)) + 1; nlb += 1
            continue
        if not l.startswith("DFABUILD"):
            continue
        m = re.search(r"acells=(\d+)", l)
        if m: acells0 = max(acells0, int(m.group(1)))
        site = re.search(r"site=(\S+)", l).group(1)
        if site.startswith("checker-"):
            if first_group:
                mi = re.search(r"interned=(\d+)", l)
                if mi: chk_states += int(mi.group(1))
        else:
            first_group = False
        if "\trefused" in l: refused.append(site)
        elif "overflowed" in l: overflowed.append(site)
    exit0 = ("refused:" + refused[0]) if refused else ("retry" if nat > 1 else "done")
    return {"nattempts": nat, "acells0": acells0, "pb0": int(pb0), "exit0": exit0,
            "opt_overflowed0": ",".join(overflowed) or "-", "lb": lb, "nlb": nlb, "chk_states": chk_states}


def job(item):
    tag, pat, fl, src, measure = item
    d = os.path.join(OUT, "j", re.sub(r"[^A-Za-z0-9_.:-]", "_", tag))
    T = run(args(CNT + "/pcrec-harness", fl, True), os.path.join(d, "T"), pat, False,
            env=dict(os.environ, PCREC_DFA_BUILD_TRACE="1"))
    tr = parse_trace(T.get("err", ""))
    D = L = {}
    if measure:
        D = run(args(W + "/build/pcrec", fl, False), os.path.join(d, "D"), pat, True)
        L = run(args(W + "/build/pcrec-harness", fl, True), os.path.join(d, "L"), pat, True)
        same = "-"
        if L.get("bytes"):
            same = "cmp-equal" if open(os.path.join(d, "L", "art.c"), "rb").read() == \
                open(os.path.join(d, "T", "art.c"), "rb").read() else "CMP-DIFFERS"
    else:
        same = "-"
    shutil.rmtree(d, ignore_errors=True)
    row = [tag, src, fl or "-", T.get("eng"), T.get("sel"), tr["nattempts"], tr["pb0"], tr["acells0"], tr["exit0"],
           tr["opt_overflowed0"], tr["nlb"], tr["lb"], tr["chk_states"],
           D.get("ins", ""), D.get("bytes", ""), D.get("eng", ""), L.get("ins", ""), L.get("bytes", ""), L.get("eng", ""),
           same, pat.decode("latin-1").encode("unicode_escape").decode()[:120]]
    return "\t".join(map(str, row))


HDR = ["tag", "src", "flags", "T_eng", "T_sel", "nattempts", "pb0", "acells0", "exit0", "opt_overflowed0", "nlb", "lb",
       "chk_states", "D_ins", "D_bytes", "D_eng", "L_ins", "L_bytes", "L_eng", "T_vs_L", "pattern"]


def main():
    items = []
    for r in csv.DictReader(open(os.path.join(EV, "movers_4a887001c.tsv")), delimiter="\t"):
        if not r["idx"].isdigit():
            continue
        pat = r["pattern_esc"].encode().decode("unicode_escape").encode("latin-1")
        fl = []
        if r["enc"] in ("utf8", "utf-8") or "u" in r["flags"] or r["src"] == "bench:utf8": fl.append("utf8")
        if "i" in r["flags"]: fl.append("i")
        items.append(("m" + r["idx"], pat, " ".join(fl), r["src"], r["src"] == "bench:utf8"))
    for tag, pat, fl in WITNESS9:
        items.append((tag, pat.encode("utf8"), fl, "witness", False))
    for tag, pat, fl in WITNESS10:
        items.append((tag, pat.encode("utf8"), fl, "witness10", True))
    for tag, pat, fl in composed_items():
        items.append((tag, pat.encode("utf8"), fl, "composed", False))
    only = os.environ.get("ONLY")
    if only:
        items = [x for x in items if re.search(only, x[0])]
    print("\t".join(HDR))
    with ThreadPoolExecutor(int(os.environ.get("PROCS", "8"))) as ex:
        for line in ex.map(job, items):
            print(line, flush=True)


if __name__ == "__main__":
    main()
