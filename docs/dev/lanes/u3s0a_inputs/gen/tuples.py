import resource, sys, os, subprocess, re, concurrent.futures
sys.path.insert(0, "/home/pcrec/projects/pcrec/worktrees/u3s0aprep/scripts")
import emit_sweep as es
W = "/home/pcrec/projects/pcrec/worktrees/u3s0aprep"
BIN = W + "/build/pcrec"
pats = es.distinct_patterns(es.enumerate_corpus(BIN, W, 30))
BASES = [("byte", []), ("utf8", ["-e", "utf8"])]
FLAGS = [("", []), ("--engine=dfa", ["--engine=dfa"]), ("-fprefilter", ["-fprefilter"]), ("-fno-ctx-node", ["-fno-ctx-node"])]
jobs = [(p, bn, ba, fn, fa) for p in pats for bn, ba in BASES for fn, fa in FLAGS]
sys.stderr.write("tuples %d patterns %d\n" % (len(jobs), len(pats)))
E_RX = re.compile(rb'^#define RX_ENGINE "([^"]*)"', re.M)
E_SEL = re.compile(rb'^#define RX_ENGINE_SEL (.*)$', re.M)
def one(j):
    p, bn, ba, fn, fa = j
    argv = [BIN, "-p", "rx", "--features", "all"] + ba + fa + ["-o", "-", "--pattern", p.decode("latin-1")]
    # pattern bytes: pass as raw bytes via os.fsencode-compatible surrogateescape
    argv[-1] = p.decode("utf-8", "surrogateescape")
    try:
        r = subprocess.run(argv, capture_output=True, timeout=30, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (2<<30, 2<<30)))
    except ValueError as e:
        return (j, "unrunnable", "", "argv: "+str(e))
    except subprocess.TimeoutExpired:
        return (j, "timeout", "", "timeout")
    if r.returncode == 0:
        m = E_RX.search(r.stdout); s = E_SEL.search(r.stdout)
        return (j, m.group(1).decode() if m else "?", s.group(1).decode() if s else "", "")
    return (j, "refused", "", r.stderr.decode("utf-8", "replace").strip().replace("\n", " | ").replace("\t", " ")[:400])
out = open(sys.argv[1], "w")
out.write("pattern_esc\tbase\tflags\trx_engine\trx_engine_sel\trefusal_text\n")
with concurrent.futures.ThreadPoolExecutor(12) as ex:
    for j, e, s, t in ex.map(one, jobs):
        out.write("%s\t%s\t%s\t%s\t%s\t%s\n" % (es.encode_escape(j[0]), j[1], j[3], e, s, t))
