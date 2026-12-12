"""rsexec.py -- the EXECUTED-C verdict of restart_theory.md rev 2 (r202 R-A, FIDELITY-7).

    RSBIN=<dir with pcrec, pcrec-harness, rsexec_oracle, and rsexec_drv.c> RSWORK=<scratch>
        python3 -I rsexec.py POOL N JOBS OUT

The bounded check (rscheck.py) applies ABSTRACT restarts to a model of the machine; it never runs the emitted NEXT rows.
This verdict does: for every pattern of POOL and each of the four build x flag configurations (dflt / lever, each with
the check's flags and with `--default` = `--features all`, the shipped engine and optimizations), the emitted C is
compiled with rsexec_drv.c and run over EVERY subject over {a,b,c} of length 0..N at EVERY start f (rx_search), plus
the artifact's own find-all loop (rx_next), and compared line for line with libpcre2 10.46 (rsexec_oracle: first match
per f, PCRE2 global iteration).  It is the only evidence that the real rows land inside [q, t(q)], write what ADMIT
assumes (KEEP / FRESH / parked), and that the default-flag forms (VM hybrids, edge forms, handoff entries) answer right.
One JSON line per (pattern, config); trailer `{"DONE": patterns, "wrong": W, ...}`; prints `== rsexec VERDICT GREEN|RED`
and exits 1 on any wrong (subject, f) or find-all line, a gcc error, a driver crash/timeout, or an oracle error.
CONTROL: RSEXEC_CTLPAT=<pattern> feeds the ORACLE another pattern; such a run must exit 1 (the comparison can fail)."""
import hashlib, itertools, json, multiprocessing as mp, os, subprocess, sys, time

BIN = os.environ["RSBIN"]; WORK = os.environ["RSWORK"]
CHK = ["--features", "all", "--engine=dfa", "-fno-scan-edge", "-fno-rev-end", "-fno-landmark-walk"]
DEF = ["--features", "all"]
CONFIGS = {"dflt-chk": ("pcrec", [], CHK), "dflt-def": ("pcrec", [], DEF),
           "lever-chk": ("pcrec-harness", ["--harness=product"], CHK), "lever-def": ("pcrec-harness", ["--harness=product"], DEF)}
_inp = None


def init(N):
    global _inp
    subs = [""]
    for n in range(1, N + 1): subs += ["".join(t) for t in itertools.product("abc", repeat=n)]
    _inp = "\n".join(s.encode().hex() for s in subs) + "\n"


def work(item):
    fam, pat = item; res = []
    o = subprocess.run([os.path.join(BIN, "rsexec_oracle"), os.environ.get("RSEXEC_CTLPAT", pat), "b"], input=_inp, capture_output=True, text=True, timeout=600)
    if o.returncode:
        return [dict(pattern=pat, family=fam, status="oracle-err", why=o.stdout[:80])]
    ol = o.stdout.splitlines()
    for cname, (exe, pre, fl) in CONFIGS.items():
        r = dict(pattern=pat, family=fam, config=cname)
        h = hashlib.md5((pat + cname).encode()).hexdigest()[:12] + "_%d" % os.getpid()
        c = os.path.join(WORK, h + ".c"); x = os.path.join(WORK, h)
        try:
            e = subprocess.run([os.path.join(BIN, exe), "-p", "rx"] + pre + fl + ["-o", c, "--pattern", pat],
                               capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            r["status"] = "compile-timeout"; res.append(r); continue
        if e.returncode:
            r["status"] = "refused"; r["why"] = (e.stderr.strip().splitlines() or [""])[-1][:120]; res.append(r); continue
        t = open(c).read()
        for k in ("RX_ENGINE", "RX_DFA_PREFILTER", "RX_DFA_START", "RX_REQ_HANDOFF", "RX_DFA_SCAN_EDGE"):
            m = __import__("re").search(r'#define %s "([^"]*)"' % k, t)
            r[k[3:].lower()] = m.group(1) if m else None
        g = subprocess.run(["gcc", "-O1", "-w", "-include", c, "-o", x, os.path.join(BIN, "rsexec_drv.c")],
                           capture_output=True, text=True)
        if g.returncode:
            r["status"] = "gcc-err"; r["why"] = g.stderr[:200]; res.append(r); os.unlink(c); continue
        try:
            p = subprocess.run([x, "b"], input=_inp, capture_output=True, text=True, timeout=300)
            rl = p.stdout.splitlines(); rc = p.returncode
        except subprocess.TimeoutExpired:
            rl, rc = [], "timeout"
        bad = [(a, b) for a, b in zip(rl, ol) if a != b]
        r["lines"] = len(ol)
        if len(rl) != len(ol) or rc != 0:
            r["status"] = "driver-err"; r["why"] = "lines %d vs %d rc %s" % (len(rl), len(ol), rc)
        elif bad:
            r["status"] = "WRONG"; r["wrong"] = len(bad); r["ex"] = bad[0]
        else:
            r["status"] = "ok"
        res.append(r)
        for f in (c, x):
            if os.path.exists(f): os.unlink(f)
    return res


def main():
    pool_f, N, jobs, out_f = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    items = [tuple(l.rstrip("\n").split("\t", 1)) for l in open(pool_f) if l.strip()]
    os.makedirs(WORK, exist_ok=True)
    t0 = time.time(); done = 0; tally = {}
    with open(out_f, "w") as out, mp.Pool(jobs, initializer=init, initargs=(N,)) as pool:
        for res in pool.imap_unordered(work, items, chunksize=1):
            for r in res:
                out.write(json.dumps(r) + "\n")
                k = (r.get("config", "-"), r["status"]); tally[k] = tally.get(k, 0) + 1
            out.flush(); done += 1
            if done % 50 == 0:
                with open(out_f + ".progress", "w") as pf: pf.write("%d/%d %.0fs\n" % (done, len(items), time.time() - t0))
        bad = {"|".join(k): v for k, v in tally.items() if k[1] not in ("ok", "refused")}
        out.write(json.dumps({"DONE": done, "seconds": round(time.time() - t0), "tally": {"|".join(k): v for k, v in sorted(tally.items())},
                              "bad": bad}) + "\n")
    for k, v in sorted(tally.items()): print("  %-12s %-16s %d" % (k[0], k[1], v))
    print("== rsexec DONE %d patterns, %d bad artifacts" % (done, sum(bad.values())))
    print("== rsexec VERDICT", "RED" if bad else "GREEN")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
