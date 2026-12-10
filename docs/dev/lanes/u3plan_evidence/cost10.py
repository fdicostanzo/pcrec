#!/usr/bin/env python3
"""u3rev10: the COMPILE COST of a decline, measured with the counter build's
two exit probes (u3plan_evidence/patch_counter.py, scratch only):
  site A: PCREC_U3_STOP=1 exits(7) in the first checker_build right after the
          body's width walk (lowering + host NFA + one body NFA: the work a
          bound read off the lowered NFA's checker entries has done);
  site B: PCREC_U3_BUDGET=B exits(8) when a product-bearing attempt interns
          its (B+1)-th mandatory cell.
Rows: every row of rev10_run1 (argv[1]) that the budget B (env BUDGET) declines
at site A (lb > B) or site B (acells0 > B, attempt 0 product-bearing). The
declined compile's cost is then pre + D (the retry lowers with the product
denied, i.e. today's default compile; D_ins from rev9_4a887001c.tsv, the
composed TSV, or rev10's own D column). instructions:u, one run, nice 19.
Patterns are rebuilt by rev10.py's own item list (the TSV truncates them).
"""
import csv, os, re, subprocess, sys
W = os.environ["W"]; CNT = os.environ["CNT"]; B = int(os.environ.get("BUDGET", "16384"))
EV = os.path.join(W, "docs/dev/lanes/u3plan_evidence")
OUT = os.environ["OUTDIR"]; os.makedirs(OUT, exist_ok=True)
sys.argv_saved = list(sys.argv)
import importlib.util
spec = importlib.util.spec_from_file_location("rev10", os.path.join(EV, "rev10.py"))
rev10 = importlib.util.module_from_spec(spec); spec.loader.exec_module(rev10)


def items():
    out = {}
    for r in csv.DictReader(open(os.path.join(EV, "movers_4a887001c.tsv")), delimiter="\t"):
        if not r["idx"].isdigit(): continue
        pat = r["pattern_esc"].encode().decode("unicode_escape").encode("latin-1")
        fl = []
        if r["enc"] in ("utf8", "utf-8") or "u" in r["flags"] or r["src"] == "bench:utf8": fl.append("utf8")
        if "i" in r["flags"]: fl.append("i")
        out["m" + r["idx"]] = (pat, " ".join(fl))
    for tag, pat, fl in rev10.WITNESS9 + rev10.WITNESS10 + rev10.composed_items():
        out[tag] = (pat.encode("utf8"), fl)
    return out


def perf(argv, pat, env):
    o = os.path.join(OUT, "art.c")
    r = subprocess.run([x.encode() for x in ["nice", "-n", "19", "perf", "stat", "-x", ",", "-e", "instructions:u", "--"]
                        + argv + ["-o", o, "--pattern"]] + [pat], capture_output=True, timeout=900,
                       env=dict(os.environ, **env))
    ins = ""
    for l in r.stderr.decode("utf8", "replace").split("\n"):
        f = l.split(",")
        if len(f) > 2 and f[2].startswith("instructions"): ins = f[0]
    return r.returncode, ins


def main():
    run = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
    pats = items()
    print("\t".join(["tag", "site", "rc", "pre_ins", "lb", "acells0", "exit0"]))
    for r in run:
        lb = int(r["lb"]); ac = int(r["acells0"])
        site = "A" if lb > B else ("B" if r["pb0"] == "1" and ac > B else None)
        if not site: continue
        pat, fl = pats[r["tag"]]
        env = {"PCREC_U3_STOP": "1"} if site == "A" else {"PCREC_U3_BUDGET": str(B)}
        rc, ins = perf(rev10.args(CNT + "/pcrec-harness", fl, True), pat, env)
        print("\t".join(map(str, [r["tag"], site, rc, ins, lb, ac, r["exit0"]])), flush=True)


if __name__ == "__main__":
    main()
