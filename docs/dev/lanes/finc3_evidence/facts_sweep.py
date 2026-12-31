#!/usr/bin/env python3
"""facts_sweep.py TREE BIN_A BIN_B JOBS "OPTIONS" ...

Compares `--emit-facts=byte,utf8` of two pcrec binaries (stdout, stderr, exit
status) over every distinct corpus pattern of TREE, once per OPTIONS string.
scripts/emit_sweep.py's own facts stream runs without its `--extra` options.
Exit 1 on a mover, or where fewer than half the patterns give a listing."""
import os, shlex, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
tree, a, b, jobs, optsets = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5:]
sys.path.insert(0, os.path.join(tree, "scripts"))
import emit_sweep as es
pats = list(dict.fromkeys(p for _, _, p in es.enumerate_corpus(b, tree, 60)))


def run(binary, opts, pat):
    r = subprocess.run([binary, "-p", "rx", "--features", "all", "--emit-facts=byte,utf8", *opts, "--pattern", pat],
                       capture_output=True, timeout=120)
    return r.returncode, r.stdout, r.stderr


bad = 0
for text in optsets:
    opts = shlex.split(text)
    listed, movers = 0, []
    with ThreadPoolExecutor(jobs) as ex:
        for p, (x, y) in zip(pats, ex.map(lambda p: (run(a, opts, p), run(b, opts, p)), pats)):
            listed += x[0] == 0
            if x != y:
                movers.append(p)
    print("facts [%s] patterns=%d listed=%d movers=%d" % (text or "default", len(pats), listed, len(movers)), flush=True)
    for p in movers[:10]:
        print("  MOVER %r" % (p,))
    bad |= bool(movers) or listed * 2 < len(pats)
print("facts_sweep: DONE rc=%d" % bad)
sys.exit(bad)
