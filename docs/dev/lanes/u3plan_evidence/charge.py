#!/usr/bin/env python3
"""u3plan: sum of PCREC_DFA_BUILD_TRACE charged elements per lever compile (movers + witnesses)."""
import csv, os, sys, subprocess, re
from concurrent.futures import ThreadPoolExecutor
W = os.environ["W"]; OUT = os.environ["OUTDIR"]; os.makedirs(OUT, exist_ok=True)
def job(r):
    pat = r["pattern"].encode().decode("unicode_escape").encode("latin-1")
    a = [W + "/build/pcrec-harness", "--harness=product", "--features", "all", "-p", "rx"]
    if r["enc"] in ("utf8",) or "utf8" in r["flags"]: a += ["-e", "utf8"]
    if "i" in r["flags"].replace("utf8", ""): a.append("-i")
    if "ucp" in r["flags"]: a.append("--ucp")
    o = "%s/%s.c" % (OUT, r["tag"].replace("/", "_").replace(" ", "_"))
    a = [x.encode() for x in a] + [b"-o", o.encode(), b"--pattern", pat]
    env = dict(os.environ, PCREC_DFA_BUILD_TRACE="1")
    p = subprocess.run(a, capture_output=True, env=env, timeout=600)
    tot = 0; mx = 0; sites = []
    for l in p.stderr.decode("utf8", "replace").split("\n"):
        m = re.search(r"site=(\S+).*charged=(\d+)", l)
        if m:
            c = int(m.group(2)); tot += c; mx = max(mx, c); sites.append("%s:%d" % (m.group(1), c))
    for x in (o, o[:-2] + ".h"):
        if os.path.exists(x): os.remove(x)
    return "\t".join([r["tag"], r["src"], str(tot), str(mx), " ".join(sites)[:300], r["pattern"][:80]])
R = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
with ThreadPoolExecutor(8) as ex:
    for l in ex.map(job, R): print(l, flush=True)
