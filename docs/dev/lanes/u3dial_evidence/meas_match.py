import os, re, subprocess, sys, json
E = "/home/pcrec/projects/pcrec/worktrees/u3dial/docs/dev/lanes/u3plan_evidence"
S = "/var/tmp/pcrec-pcrec/scratch/u3dial"; B = "/home/pcrec/projects/pcrec-bench/bench"
P = "/home/pcrec/projects/pcrec"
# parse_trace: taken verbatim from rev10.py (the R10-2 parser), loaded without running its main
src = open(E + "/rev10.py").read()
head = src.split("def parse_trace")[1].split("def job(")[0]
g = {"re": re}
exec("def parse_trace" + head, g)
parse_trace = g["parse_trace"]
TREES = {"pin_cnt": S + "/pin", "pin": S + "/pinplain", "head": P + "/worktrees/u3dial"}
cells = []
for n in "end-lb-c-z end-nlb-c-z end-nlb-nl-c-dollar end-ab-lb-dollar end-ab-nlb-dollar end-alt-z-lb end-empty-alt-dash end-empty-alt-w reach-dense grow-nlb-x300 grow-lb-a300 grow-lb-alnum36 grow-lb-ab64 layered-k4 floor".split():
    cells.append(("lookflip", n, B + "/lookflip/patterns/%s.rx" % n, ""))
for n in "lka-neg lka-pos lka-nonatomic lkb-neg".split():
    cells.append(("syntax", n, B + "/syntax/patterns/%s.rx" % n, ""))
for n in "asr-lb-varwidth asr-lb-neg".split():
    cells.append(("utf8", n, B + "/utf8/patterns/%s.rx" % n, "-e utf8"))
STAMPS = "RX_ENGINE RX_ENGINE_SEL RX_ENGINE_WHY RX_DFA_SCAN RX_DFA_START RX_DFA_MATCH".split()


def run(tree, harness, extra, pat, enc, trace=False):
    b = tree + "/build/" + ("pcrec-harness" if harness else "pcrec")
    argv = [b, "-p", "rx", "-fcomments", "--features", "all"] + (enc.split() if enc else []) + \
           (["--harness=product"] if harness == "lever" else []) + extra
    o = S + "/out/art.c"
    if os.path.exists(o):
        os.remove(o)
    env = dict(os.environ)
    if trace:
        env["PCREC_DFA_BUILD_TRACE"] = "1"
    cmd = ["nice", "-n", "19"] + [a.encode() for a in argv] + [b"-o", o.encode(), b"--pattern", pat]
    r = subprocess.run(cmd, capture_output=True, env=env, timeout=300)
    d = open(o, "rb").read() if os.path.exists(o) else b""
    st = {}
    for k in STAMPS:
        m = re.search(rb'#define %s "([^"\n]*)"' % k.encode(), d)
        st[k] = m.group(1).decode() if m else "-"
    return {"rc": r.returncode, "bytes": len(d), "data": d, "st": st, "err": r.stderr.decode("utf8", "replace")}


os.makedirs(S + "/out", exist_ok=True)
rows = []
for fam, name, path, enc in [c for c in cells if c[0]=="syntax"]:
    pat = b"(?:" + open(path, "rb").read() + b")\\z"
    rec = {"set": fam, "pattern": name + "@match", "enc": enc or "-", "pat": pat.decode()}
    T = run(TREES["pin_cnt"], "lever", [], pat, enc, trace=True)
    rec.update(parse_trace(T["err"]))
    for key, tree, h, ex in [("pinL", "pin", "lever", []), ("pinD", "pin", None, []),
                             ("pinN", "pin", "lever", ["-fno-rev-end"]), ("pinDN", "pin", None, ["-fno-rev-end"]),
                             ("hdL", "head", "lever", []), ("hdD", "head", None, []),
                             ("hdN", "head", "lever", ["-fno-rev-end"])]:
        R = run(TREES[tree], h, ex, pat, enc)
        rec[key] = {"rc": R["rc"], "bytes": R["bytes"], "st": R["st"]}
        if key == "pinL":
            rec["cmp_cnt_vs_plain"] = "equal" if R["data"] == T["data"] else "DIFFERS"
    rec["cnt_rc"] = T["rc"]
    rec["cnt_stamps"] = T["st"]
    rec["cnt_bytes"] = T["bytes"]
    rows.append(rec)
    print(name, rec["acells0"], rec["lb"], rec["exit0"], rec["cmp_cnt_vs_plain"], rec["pinL"]["bytes"],
          rec["pinD"]["bytes"], rec["pinL"]["st"]["RX_ENGINE_SEL"], flush=True)
json.dump(rows, open(S + "/meas_match.json", "w"), indent=1)
