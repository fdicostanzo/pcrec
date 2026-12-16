#!/usr/bin/env python3
"""u8census sweep: every utf8 triple of scripts/cls_identity.py's population,
compiled with (A) no utf8 table [today], (B..D) the T1/T2/T3 scratch tables
(U8CENSUS_COUNTS env, scratch patch to src/core/findings.c, never committed),
under two routes: default (build/pcrec) and the product lever
(build/pcrec-harness --harness=product, the U3-flip route). Writes a TSV.
usage: sweep.py WORKTREE TABDIR OUT.jsonl [LIMIT]   (u8rules: single route; the product lever is retired, U3 flip is default)"""
import sys, os, re, hashlib, subprocess, json, concurrent.futures as cf
wt, tab, out = sys.argv[1:4]
limit = int(sys.argv[4]) if len(sys.argv) > 4 else 0
sys.path.insert(0, wt + "/scripts")
import cls_identity as ci
import emit_sweep as es
ci.BENCH_ROOT = os.environ.get('U8_BENCH_ROOT', ci.BENCH_ROOT)  # pcrec-bench is read-only
BIN = os.environ.get("U8_BIN", wt + "/build/pcrec")  # frozen prototype binary
ONLY = os.environ.get('U8_ONLY_POP')
STAMPS = ["REQ_BYTE", "REQ_RUN", "REQ_HANDOFF", "REQ_WHY", "DFA_PREFILTER", "VM_PREFILTER",
          "VM_START_SCAN", "DFA_PREFILTER_OFFSETS", "MEMFN_FORMS", "FINDINGS", "ENGINE"]
ARMS = ["base", "T1_2", "T1_10", "T1_30", "G12_2", "G12_10", "G12_30", "G12P_2", "G12P_10", "G12P_30", "T1P_10"]
def run(argv, env):
    try:
        p = subprocess.run(argv, capture_output=True, timeout=60, env=env)
    except subprocess.TimeoutExpired:
        return None
    return p.stdout.decode("utf-8", "replace") if p.returncode == 0 else None
def sig(txt):
    if txt is None: return None
    st = {}
    for k in STAMPS:
        m = re.search(r'^#define RX_%s (.*)$' % k, txt, re.M)
        st[k] = m.group(1) if m else ""
    kit, own = [], []
    for ln in txt.splitlines():
        for m in re.finditer(r'memchr\w*\([^;]*?,\s*(\d+)\s*,', ln):
            (kit if "rx_mf" in ln else own).append(m.group(1))
    mc = (tuple(own), tuple(kit))
    norm = re.sub(r'#define RX_FINDINGS .*', '', txt)
    norm = re.sub(r'\.findings\s*=\s*"[^"]*",?', '', norm)
    return st, mc, hashlib.md5(norm.encode()).hexdigest()
def one(args):
    t, route, table = args
    argv = ci.argv_for(BIN, t)
    env = dict(os.environ)
    env.pop("U8R_COUNTS", None); env.pop("U8R_P", None)
    if table != "base":
        env["U8R_COUNTS"] = "%s/%s.txt" % (tab, table.replace("G12P", "G12").replace("T1P", "T1"))
        if "P_" in table: env["U8R_P"] = "1"
    return (t.key(), route, table), sig(run(argv, env))
if __name__ == "__main__":
    pop, _cnt = ci.build_population(BIN, wt, 60)
    tr = [t for t in pop if t.enc == "utf8" and (not ONLY or t.pop == ONLY)]
    sys.stderr.write("utf8 triples: %d\n" % len(tr))
    if limit: tr = tr[:limit]
    jobs = [(t, r, tb) for t in tr for r in ("default",) for tb in ARMS]
    res = {}
    with cf.ThreadPoolExecutor(int(os.environ.get("U8_JOBS", "4"))) as ex:
        for k, v in ex.map(one, jobs, chunksize=16): res[k] = v
    with open(out, "w") as f:
        for t in tr:
            for r in ("default",):
                row = {tb: res[(t.key(), r, tb)] for tb in ARMS}
                f.write(json.dumps({"pop": t.pop, "pat": t.pat.decode("utf-8", "replace"), "feat": t.feat,
                    "flags": "".join(t.flags), "eng": t.engine, "route": r, "sig": row}) + "\n")
    sys.stderr.write("== u8rules sweep COMPLETE: %d triples x %d arms\n" % (len(tr), len(ARMS)))
