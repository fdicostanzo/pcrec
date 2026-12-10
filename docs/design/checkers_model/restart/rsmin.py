import sys, json, random, subprocess
sys.path.insert(0, sys.argv[1]); import rscheck
S = sys.argv[2]
recs = [json.loads(l) for l in open(S + "/sweep7.out")]
recs = [r for r in recs if r.get("status") == "ok"]
random.seed(3); sample = random.sample(recs, 300)
def refine(states, nsym, step, out):
    blk = {s: out(s) for s in states}
    while True:
        sig = {s: (blk[s],) + tuple(blk.get(step(s, c)) for c in range(nsym)) for s in states}
        ids = {}; nb = {s: ids.setdefault(sig[s], len(ids)) for s in states}
        if len(ids) == len(set(blk.values())): return len(states), len(ids)
        blk = nb
res = {}
for r in sample:
    flags = ["--features", "all", "--engine=dfa", "-fno-scan-edge", "-fno-rev-end", "-fno-landmark-walk"]
    cmd = ([S + "/bin/pcrec"] if r["build"] == "dflt" else [S + "/bin/pcrec-harness", "--harness=product"]) + ["-p", "rx"] + flags + ["-o", S + "/mincheck/g.c", "--pattern", r["pattern"]]
    if subprocess.run(cmd, capture_output=True).returncode: continue
    M = rscheck.Machine(open(S + "/mincheck/g.c").read())
    roots = [M.s0] + list(M.seed or []) + list(M.pseed or [])
    seen = set(); st = [x for x in roots]
    while st:
        s = st.pop()
        if s in seen: continue
        seen.add(s)
        if M.is_dead(s): continue
        st += [M.stepc(s, c) for c in range(M.NF)]
    def out(s):
        if M.is_dead(s): return ("dead",)
        return (bool(M._acc(s)),) + (tuple(bool(M._accc(s, c)) for c in range(M.NF)) if M.byclass else ())
    def stp(s, c): return s if M.is_dead(s) else M.stepc(s, c)
    n, m = refine(sorted(seen), M.NF, stp, out)
    row = res.setdefault(M.kind + "/fwd", [0, 0]); row[0] += 1; row[1] += (n != m)
    if M.kind == "primed":
        NR = len(M.pnext) // M.NP
        rows = list(range(NR))
        def pout(x): return tuple(M.pseed[x * M.PS + c] for c in range(M.PS)) if x * M.PS + M.PS <= len(M.pseed) else ("none",)
        n2, m2 = refine(rows, M.NP, lambda x, c: M.pnext[x * M.NP + c], pout)
        row = res.setdefault("primed/priming", [0, 0, 0, 0]); row[0] += 1; row[1] += (n2 != m2); row[2] += n2; row[3] += m2
print(json.dumps(res))
