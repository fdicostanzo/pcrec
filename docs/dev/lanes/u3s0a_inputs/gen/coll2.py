import resource, sys, os, subprocess, re, concurrent.futures
sys.path.insert(0, "/home/pcrec/projects/pcrec/worktrees/u3s0aprep/scripts")
import emit_sweep as es
W = "/home/pcrec/projects/pcrec/worktrees/u3s0aprep"
BIN = W + "/build/pcrec"
OUT = sys.argv[1]
COLS = ("kind line name value pattern flags features features_only encoding engine budget_steps budget_frames with from pcrec export tags oracle esc tune").split()
E_RX = re.compile(rb'^#define RX_ENGINE "([^"]*)"', re.M)
E_SC = re.compile(rb'^#define RX_DFA_SCAN "([^"]*)"', re.M)
def blocks(path):
    r = subprocess.run([BIN, "--list-source", path], capture_output=True, timeout=120)
    for l in r.stdout.split(b"\n"):
        if l.startswith(b"#") or not l.strip(): continue
        f = l.split(b"\t")
        if len(f) < len(COLS): continue
        d = dict(zip(COLS, f))
        if d["kind"] not in (b"pattern", b"pattern-esc"): continue
        yield (d["line"].decode(), es.decode_escape(d["pattern"].decode("utf-8", "surrogateescape")), d["flags"].decode(), d["encoding"].decode(), d["engine"].decode())
def compile_(pat, fl, enc, axis, extra=()):
    a = [BIN, "--features", "all", "-p", "rx"]
    if "i" in fl: a.append("-i")
    if enc in ("utf8", "utf-8") or "u" in fl: a += ["-e", "utf8"]
    a += list(extra)
    if axis: a.append(axis)
    a += ["-o", "-", "--pattern", pat.decode("utf-8", "surrogateescape")]
    try:
        r = subprocess.run(a, capture_output=True, timeout=30, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (2<<30, 2<<30)))
    except subprocess.TimeoutExpired:
        return "timeout", ""
    except ValueError as e:
        return "unrunnable", str(e)
    if r.returncode == 0:
        m = E_RX.search(r.stdout)
        return (m.group(1).decode() if m else "?"), ""
    return "refused", r.stderr.decode("utf-8", "replace").strip().replace("\n", " | ").replace("\t", " ")[:400]
def files_under(p):
    if os.path.isdir(p):
        return sorted(os.path.join(d, f) for d, _, fs in os.walk(p) for f in fs if f.endswith(".rxt"))
    return [p]
def rel(p): return os.path.relpath(p, W)
pool = concurrent.futures.ThreadPoolExecutor(12)
def run_rows(rows):  # rows: tuples (meta..., pat, fl, enc, axis); returns outcomes
    return list(pool.map(lambda r: (compile_(r[-4], r[-3], r[-2], r[-1])), rows))

# ---- axes.tsv
rows = []
for f in files_under(W + "/tests"):
    pass
allf = sorted(os.path.join(d, fn) for d, _, fs in os.walk(W + "/tests") for fn in fs if fn.endswith(".rxt"))
for f in allf:
    for line, pat, fl, enc, eng in blocks(f):
        rows.append((rel(f), line, "--engine=dfa", pat, fl, enc, eng, "--engine=dfa"))
isl = W + "/tests/utf8/island_illformed.rxt"
for line, pat, fl, enc, eng in blocks(isl):
    rows.append((rel(isl), line, "-fno-ctx-node", pat, fl, enc, eng, "-fno-ctx-node"))
base = run_rows([(r[3], r[4], r[5], "") for r in rows]) if False else None
res_axis = list(pool.map(lambda r: compile_(r[3], r[4], r[5], r[7]), rows))
res_base = list(pool.map(lambda r: compile_(r[3], r[4], r[5], ""), rows))
with open(OUT + "/axes.tsv", "w") as o:
    o.write("axis_group\tfile\tline\tpattern_esc\trxt_flags\trxt_encoding\trxt_engine_col\taxis_flag\tbase_rx_engine\tbase_refusal\taxis_rx_engine\taxis_refusal\n")
    for r, (be, bt), (ae, at) in zip(rows, res_base, res_axis):
        grp = "island-file" if r[7] == "-fno-ctx-node" else "engine-dfa-corpus"
        o.write("\t".join([grp, r[0], r[1], es.encode_escape(r[3]), r[4], r[5], r[6], r[7], be, bt, ae, at]) + "\n")

# ---- witnesses.tsv
sab = W + "/tests/mech/sabotages"
rows = []
for n in (122,123,124,125,127,129,130,131,132,140):
    f = [x for x in os.listdir(sab) if x.startswith("S%d_" % n)][0]
    txt = open(os.path.join(sab, f)).read()
    tgt = re.search(r'^SAB_HARNESS_TARGET="([^"]*)"', txt, re.M).group(1)
    suites = re.search(r'^SAB_SUITES="([^"]*)"', txt, re.M).group(1)
    for rf in files_under(os.path.join(W, tgt)):
        for line, pat, fl, enc, eng in blocks(rf):
            rows.append(("S%d" % n, tgt, suites, rel(rf), line, pat, fl, enc, eng))
res = list(pool.map(lambda r: compile_(r[5], r[6], r[7], ""), rows))
with open(OUT + "/witnesses.tsv", "w") as o:
    o.write("sab_row\tharness_target\tsuites\tfile\tline\tpattern_esc\trxt_flags\trxt_encoding\trxt_engine_col\trx_engine\trefusal_text\n")
    for r, (e, t) in zip(rows, res):
        o.write("\t".join([r[0], r[1], r[2], r[3], r[4], es.encode_escape(r[5]), r[6], r[7], r[8], e, t]) + "\n")

# ---- island.tsv
legs = [("R10-a", "(?<=ab)\\bc", ["-e", "utf8", "--ucp"], "leg a: `(?<=ab)\\bc` -e utf8 --ucp (leg b is the same pattern under a lever flag, not compiled)"),
        ("R10-b-default", "(?<=ab)\\bc", ["-e", "utf8", "--ucp"], "leg b's pattern at today's default (the leg itself adds a lever flag, not compiled)"),
        ("R10-c", "a\\bc", ["-e", "utf8", "--ucp"], "leg c: product-free control")]
with open(OUT + "/island.tsv", "w") as o:
    o.write("leg\tpattern_esc\tflags\trc\trx_engine\trx_dfa_scan\toutput_text\tnote\n")
    for name, pat, fl, note in legs:
        r = subprocess.run([BIN, "--features", "all"] + fl + ["-p", "rx", "-o", "-", "--pattern", pat], capture_output=True, timeout=30)
        eng = E_RX.search(r.stdout); sc = E_SC.search(r.stdout)
        o.write("\t".join([name, es.encode_escape(pat.encode()), " ".join(fl), str(r.returncode), eng.group(1).decode() if eng else "", sc.group(1).decode() if sc else "", r.stderr.decode().strip().replace("\n"," | ").replace("\t"," "), note]) + "\n")
