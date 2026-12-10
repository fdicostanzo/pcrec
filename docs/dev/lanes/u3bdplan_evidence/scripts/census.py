"""census.py TREE BASE_BIN_DIR PLANT_BIN OUT.tsv [JOBS] : the 3d-B / 3d-D fail-fast census (D191 add. 1), u3bdplan.

Population: every distinct pattern of TREE's .rxt corpus (scripts/emit_sweep.py's own enumerate_corpus +
distinct_patterns, so the population is the emit sweep's). Per pattern, three compiles, `-p rx --features all -o -`:
  dflt : BASE/pcrec                                   (the default arm: 3d-D's movers)
  lev  : BASE/pcrec-harness --harness=product         (the lever arm: 3d-B's and 3d-D's)
  plnt : PLANT_BIN --harness=product                  (mkplant.sh: 3d-B's admission modelled, stamps only)
Columns: the stamps RX_ENGINE, RX_DFA_PREFILTER, RX_REQ_HANDOFF, RX_DFA_START, RX_REQ_RUN per arm; `kind`
(primed if the artifact emits `rx_forward_primed_seed_state`, seeded if `rx_forward_seed_state`, else plain);
for a primed lever artifact the s0-fresh fact from its own tables (fresh_fact2.py). A compile failure is
recorded as `ERR` (counted, never dropped). Prints a trailer `== census DONE N` (N = patterns written)."""
import os, sys, subprocess, re
from multiprocessing import Pool
TREE, BASE, PLANT, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
JOBS = int(sys.argv[5]) if len(sys.argv) > 5 else 8
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TREE, "scripts"))
import emit_sweep as es
STAMPS = ("ENGINE", "DFA_PREFILTER", "REQ_HANDOFF", "DFA_START", "REQ_RUN")
def comp(argv, pat):
    try:
        r = subprocess.run(argv + ["-p", "rx", "--features", "all", "-o", "-", "--pattern", pat],
                           capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        return None
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None
def stamps(t):
    if t is None: return ["ERR"] * len(STAMPS) + ["-"]
    v = []
    for s in STAMPS:
        m = re.search(r'#define RX_%s "([^"]*)"' % s, t); v.append(m.group(1) if m else "?")
    kind = "primed" if "rx_forward_primed_seed_state" in t else ("seeded" if "rx_forward_seed_state" in t else "plain")
    return v + [kind]
def one(pat):
    d = comp([os.path.join(BASE, "pcrec")], pat)
    lv = comp([os.path.join(BASE, "pcrec-harness"), "--harness=product"], pat)
    pl = comp([PLANT, "--harness=product"], pat)
    fact = "-"
    if lv is not None and "rx_forward_primed_seed_state" in lv:
        tmp = os.path.join(os.environ.get("CENSUS_TMP", "/var/tmp"), "c%d.c" % os.getpid())
        open(tmp, "w").write(lv)
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "fresh_fact2.py"), tmp], capture_output=True, timeout=120)
        fact = (r.stdout.decode().split(":")[0].strip() or "ERR") if r.returncode == 0 else "ERR"
    esc = (pat if isinstance(pat, bytes) else pat.encode("utf-8", "surrogateescape")).hex()
    return "\t".join([esc] + stamps(d) + stamps(lv) + stamps(pl) + [fact])
if __name__ == "__main__":
    lb = os.path.join(BASE, "pcrec")
    pats = es.distinct_patterns(es.enumerate_corpus(lb, TREE, 60))
    if os.environ.get("CENSUS_EVERY"): pats = pats[::int(os.environ["CENSUS_EVERY"])]
    hdr = ["pattern_hex"] + ["%s_%s" % (a, s) for a in ("dflt", "lev", "plnt") for s in STAMPS + ("kind",)] + ["lev_s0fresh"]
    with open(OUT, "w") as fh, Pool(JOBS) as pool:
        fh.write("\t".join(hdr) + "\n")
        n = 0
        for line in pool.imap(one, pats, chunksize=8):
            fh.write(line + "\n"); n += 1
    print("== census DONE %d" % n)
