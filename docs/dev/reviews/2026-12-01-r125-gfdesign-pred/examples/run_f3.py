import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D, pgraph as P
sys.path.insert(0, os.path.join(os.environ["PTREE"], "docs/dev/lanes/predfind1_evidence"))
_a = sys.argv; sys.argv = [sys.argv[0]]
import lockstep as LS
sys.argv = _a
KMAX = int(os.environ.get("KMAX", "4"))
def AND(a, b): return ('and', a, (b, False))
for fam, rows in (("CONTAINS", LS.CONTAINS), ("JSONL", LS.JSONL)):
    for k in range(1, KMAX + 1):
        e = ('rx', D.lit(rows[0]))
        for r in rows[1:k]: e = AND(e, D.lit(r))
        if k == 1: e = AND(('rx', D.lit(".*" if fam == "CONTAINS" else rows[0])), D.lit(rows[0]))
        t = time.time()
        M = D.build(e)
        n = D.count_states(M, cap=60000)
        # reference: pgraph's & product, determinized and minimized (the model's one-product count)
        env = P.Env(); f = env.file("prog"); P.CUR_ENV[0] = env
        prog = " & ".join("/%s/" % r for r in rows[:k])
        ref = P.Program(env, prog, f)
        d = P.determinize(ref.nfa); dm = d.minimize()
        print("%-8s k=%d design(thread-list DFA, unminimized, prune on)=%s  pgraph product det=%d min=%d  (%.1fs)" % (
            fam, k, n, len(d.T), len(dm.T), time.time() - t), flush=True)
