#!/usr/bin/env python3
"""u3rev11 (checkers.md REVISION 11): THE ARM SWEEP (review r193 process
change, manager ruling 4: "a readiness lens first compiles one small mover
under the lever in EVERY pinned arm before anything else") and the PER-ARM
expected site of every step-3 pin (r193 F18), both on the counter build of
R10-1 (CNT; patch_counter.py, artifacts byte-identical to build/pcrec-harness).

Per (pin, arm), four compiles:
  D   build/pcrec (today's default), instructions:u in the auto arm
  L   build/pcrec-harness --harness=product (the lever), instructions:u in
      the auto arm
  T   the counter build, lever on, PCREC_DFA_BUILD_TRACE=1, no budget: attempt
      0's DFACHK lines (pb0, lb), its largest running `acells`, how it ended
  K   the counter build at PCREC_U3_BUDGET=16384 (site B's exit probe, rc 8)
The SITE column applies REVISION 11's rules (not the counter's): the attempt
is PRODUCT-BEARING iff the port recorded a `product` node (r193 F2 ruled: the
bit is decided at the lowering-row record, before site A); evidence form:
attempt 0 built a checker, OR the lever moved the artifact (D and L differ in
rc or bytes: the lever's ONLY reader is the `product` row's test, so a moved
artifact has a product node). Then: lb > 16384 -> A; acells0 > 16384 -> B;
attempt 0 did not end `done` -> C; else `admit`; not product-bearing ->
`none`. Under `-fprefilter` the SITE column also states what r193 F1's ruling
makes it: `yields` (row 2 does not apply: today's artifact).
WHY lines: the number of lines of D's artifact that carry D's ENGINE_WHY text
(r193 F4 (iii): three by default, four under -fcomments).
Scratch only (OUTDIR); output: one TSV on stdout (rev11_arms.tsv, committed).
"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

W = os.environ["W"]; OUT = os.environ["OUTDIR"]; CNT = os.environ["CNT"]
B = 16384
EV = os.path.join(W, "docs/dev/lanes/u3plan_evidence")
sys.path.insert(0, EV)
os.makedirs(OUT, exist_ok=True)


def r161(rep):
    alts = "|".join("%s(?<=%s%s{1,250})" % (chr(ord('n') + i), chr(ord('a') + i), chr(ord('n') + i)) for i in range(13))
    return "(?:%s){%d}" % (alts, rep)


BEHIND = ["(?<=[a-z]{3})", "(?<!x[0-9])", "(?<=[a-m][a-z]{2})", "(?<![A-Z]{2})"]
AHEAD = ["(?=[a-z0-9]{4})", "(?![aeiou]{3})", "(?=[a-z0-9]{2}[a-z])", "(?!\\d{3})"]


def layered(k):   # composed.py's layered family, verbatim
    b = [BEHIND[i // 2] for i in range(0, k, 2)]
    a = [AHEAD[i // 2] for i in range(1, k, 2)]
    return "".join(b) + "[a-z0-9]{2,6}" + "".join(a)


# (tag, step-3 group as REVISION 11 lists it, pattern, base flags)
PINS = [
    ("mover", "small", "(?<=ab)c", ""),
    ("A-x65", "A", "(?<=a{65535})x", ""), ("A-x65b", "A", "(?<=(?:a{1000}){65})x", ""),
    ("A-31999", "A", "(?<=a{31999})x", ""), ("A-32000", "A", "(?<=a{32000})x", ""),
    ("A-ahead32000", "A", "x(?=y{32000})", ""), ("A-nest", "A", "(?<=(?:ab{99}){400})x", ""),
    ("A-two9000", "A", "(?<=a{9000})x(?=y{9000})", ""),
    ("B-pL", "B", "(?<=\\p{L})x", "-e utf8"), ("B-npL", "B", "(?<!\\p{L})x", "-e utf8"),
    ("B-r161-1", "B", r161(1), ""), ("B-r161-2", "B", r161(2), ""), ("B-r161-5", "B", r161(5), ""),
    ("B-r161-10", "B", r161(10), ""),
    ("B-ucp", "B", "(?<!é)\\w+", "-e utf8 --ucp"),
    ("B-aab13", "B", "(?<=a[ab]{13})b*", ""), ("B-AZ12", "B", "(?<=[A-Z][A-Za-z]{12})x", ""),
    ("B-adot12", "B", "(?<=a.{12})x", ""), ("B-dw10", "B", "(?<=\\d\\w{10})\\s", ""),
    ("B-a2000", "B", "(?<=a{2000})x", ""),
    ("B-adot13", "B", "(?<=a.{13})x", ""), ("B-adot14", "B", "(?<=a.{14})x", ""),
    ("B-aab14", "B", "(?<=a[ab]{14})b*", ""),
    ("B-zz12", "B", "(?<=zz)[ab]*a[ab]{12}c", ""), ("B-zz13", "B", "(?<=zz)[ab]*a[ab]{13}c", ""),
    ("B-layered5", "B", layered(5), ""),
    ("B-crep", "B", "(?<=ab)c{20000}", ""), ("B-dblexit", "B", "(?<=ab)c[ab]*a[ab]{20}", ""),
    ("B-two3000", "B", "(?<=a{3000})x(?=y{3000})", ""), ("B-ahead9000", "B", "x(?=y{9000})", ""),
    ("B-dead", "B", "(?:(?<=ab)x){0}[ab]*a[ab]{12}c", ""),
    ("C-a8000", "C", "(?<=a{8000})x", ""), ("C-nfacap", "C", "x(?=(?:y{1,50000}){3})", ""),
    ("C-goto", "C", "^(?s)(?=.{2}).{12000}", ""),
    ("C-nfacap-pre", "C", "(?:y{1,50000}){3}(?<=ab)c", ""),
    ("adm-m5904", "admit", "(?<=abcdefghijklmnopqrstuvwxyz0123456789)!", ""),
    ("adm-x300", "admit", "(?<!x{300})c+", ""), ("adm-a300", "admit", "(?<=a{300})c+", ""),
    ("adm-ab64", "admit", "(?<=ab{64})b*", ""), ("adm-ab32", "admit", "(?<=ab{32})b*", ""),
    ("adm-y300", "admit", "x(?=y{300})", ""),
    ("adm-dead40000", "admit", "(?:(?<=a{40000})x){0}y", ""),
    ("adm-layered4", "admit", layered(4), ""),
    ("adm-define9000", "admit", "(?(DEFINE)(?<=a{9000})x)(?<=ab{3})y", ""),
    ("adm-define20000", "admit", "(?(DEFINE)(?<=a{20000})x)(?<=ab{3})y", ""),
    ("adm-row1", "admit", "(?<=ab{3})x(?:(?<=x)){5000}y", ""),
    ("adm-rep2", "admit", "(?:(?<=ab{40})c){2,}", ""),
    ("adm-e100", "admit", "(?<=é{100})x", "-e utf8"),
]

# Every arm the design pins (GU1's arm list); the small mover runs in all of
# them, the pins in the three step 3 pins per arm.
ALL_ARMS = [("auto", ""), ("dfa", "--engine=dfa"), ("pf", "-fprefilter"), ("utf8", "-e utf8"),
            ("ucp", "-e utf8 --ucp"), ("cmt", "-fcomments"), ("noctx", "-fno-ctx-node")]
PIN_ARMS = [("auto", ""), ("dfa", "--engine=dfa"), ("pf", "-fprefilter")]


def argv(binary, lever, base, arm):
    a = [binary, "--features", "all", "-p", "rx"]
    if lever: a.append("--harness=product")
    return a + base.split() + arm.split()


def run(av, d, pat, perf=False, env=None):
    os.makedirs(d, exist_ok=True); o = os.path.join(d, "art.c")
    pre = ["nice", "-n", "19"] + (["perf", "stat", "-x", ",", "-e", "instructions:u", "--"] if perf else [])
    try:
        r = subprocess.run([x.encode() for x in pre + av + ["-o", o, "--pattern"]] + [pat.encode()],
                           capture_output=True, timeout=600, env=env)
    except subprocess.TimeoutExpired:
        return {"rc": "TIMEOUT", "err": "", "bytes": 0, "eng": "-", "sel": "-", "ins": "", "why": "", "wl": 0}
    err = r.stderr.decode("utf8", "replace"); ins = ""
    for l in err.split("\n"):
        f = l.split(",")
        if len(f) > 2 and f[2].startswith("instructions"): ins = f[0]
    eng = sel = why = "-"; n = 0; wl = 0
    if r.returncode == 0 and os.path.exists(o) and os.path.getsize(o):
        data = open(o, "rb").read(); n = len(data)
        m = re.search(rb'#define RX_ENGINE "([a-z]+)"', data); eng = m.group(1).decode() if m else "?"
        m = re.search(rb'#define RX_ENGINE_SEL "([a-z-]+)"', data); sel = m.group(1).decode() if m else "?"
        m = re.search(rb'#define RX_ENGINE_WHY "((?:[^"\\]|\\.)*)"', data)
        if m:
            why = m.group(1).decode("utf8", "replace")
            # the WHY's own tail (its offset clause) is in every copy, escaped or not
            tail = re.search(r"at pattern offset \d+$", why)
            key = tail.group(0).encode() if tail else m.group(1)
            wl = sum(1 for line in data.split(b"\n") if key in line)
    msg = "" if r.returncode == 0 else " ".join(err.strip().split("\n")[-1:])[:90]
    return {"rc": r.returncode, "ins": ins, "bytes": n, "eng": eng, "sel": sel, "why": why, "wl": wl,
            "err": err, "msg": msg}


def parse_trace(err):
    att = -1; nat = 0; ac = 0; pb = False; refused = []; lb = 0; first = True
    for l in err.split("\n"):
        if l.startswith("DFABUILD\tattempt="):
            att = int(l.split("=")[1]); nat += 1; continue
        if att != 0: continue
        if l.startswith("DFACHK"):
            pb = True
            if first: lb += int(re.search(r"bmin=(-?\d+)", l).group(1)) + 1
            continue
        if not l.startswith("DFABUILD"): continue
        m = re.search(r"acells=(\d+)", l)
        if m: ac = max(ac, int(m.group(1)))
        s = re.search(r"site=(\S+)", l)
        if s and not s.group(1).startswith("checker-"): first = False
        if "\trefused" in l and s: refused.append(s.group(1))
    exit0 = ("refused:" + refused[0]) if refused else ("retry" if nat > 1 else "done")
    return {"pb0": int(pb), "lb": lb, "ac": ac, "exit0": exit0, "nat": nat}


def site(D, L, T, armtag):
    moved = (D["rc"] != L["rc"]) or (D["bytes"] != L["bytes"])
    pbr = bool(T["pb0"]) or moved
    if armtag == "pf":
        return "yields" if L["rc"] != 0 or moved else "none"   # r193 F1 ruled: row 2 yields to -fprefilter
    if not pbr: return "none"
    if T["lb"] > B: return "A"
    if T["ac"] > B: return "B"
    if T["exit0"] != "done": return "C"
    return "admit"


def job(item):
    tag, grp, pat, base, armtag, arm = item
    d = os.path.join(OUT, "j", "%s.%s" % (tag, armtag))
    perf = armtag == "auto"
    D = run(argv(W + "/build/pcrec", False, base, arm), os.path.join(d, "D"), pat, perf)
    L = run(argv(W + "/build/pcrec-harness", True, base, arm), os.path.join(d, "L"), pat, perf)
    same = "-"
    if D["bytes"] and L["bytes"]:
        same = "cmp-equal" if open(os.path.join(d, "D", "art.c"), "rb").read() == \
            open(os.path.join(d, "L", "art.c"), "rb").read() else "differ"
    T = run(argv(CNT + "/pcrec-harness", True, base, arm), os.path.join(d, "T"), pat,
            env=dict(os.environ, PCREC_DFA_BUILD_TRACE="1"))
    tr = parse_trace(T["err"])
    K = run(argv(CNT + "/pcrec-harness", True, base, arm), os.path.join(d, "K"), pat,
            env=dict(os.environ, PCREC_U3_BUDGET=str(B)))
    kd = re.search(r"decline=product\tsite=(\S+)\tacells=(\d+)", K["err"])
    row = [tag, grp, armtag, (base + " " + arm).strip() or "-",
           D["rc"], D["eng"], D["sel"], D["bytes"], D["ins"], D["wl"],
           L["rc"], L["eng"], L["sel"], L["bytes"], L["ins"], same,
           tr["pb0"], tr["lb"], tr["ac"], tr["exit0"], tr["nat"],
           K["rc"], ("%s:%s" % kd.groups()) if kd else "-",
           site(D, L, tr, armtag), D["why"][:70] or "-", L["msg"] or "-",
           pat.encode("unicode_escape").decode()[:80]]
    import shutil; shutil.rmtree(d, ignore_errors=True)
    return "\t".join(map(str, row))


HDR = ["tag", "group", "arm", "flags", "D_rc", "D_eng", "D_sel", "D_bytes", "D_ins", "D_whylines",
       "L_rc", "L_eng", "L_sel", "L_bytes", "L_ins", "D_vs_L", "T_pb0", "T_lb", "T_acells0", "T_exit0",
       "T_attempts", "K_rc", "K_decline", "SITE_rev11", "D_why", "L_refusal", "pattern"]


def main():
    items = []
    for tag, grp, pat, base in PINS:
        for armtag, arm in (ALL_ARMS if grp == "small" else PIN_ARMS):
            items.append((tag, grp, pat, base, armtag, arm))
    only = os.environ.get("ONLY")
    if only: items = [x for x in items if re.search(only, x[0])]
    print("\t".join(HDR), flush=True)
    with ThreadPoolExecutor(int(os.environ.get("PROCS", "8"))) as ex:
        for line in ex.map(job, items):
            print(line, flush=True)


if __name__ == "__main__":
    main()
