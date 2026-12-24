#!/usr/bin/env python3
"""forms.py OLD NEW [--enc E] [--opt FLAG]... -- stamps only, no C compiler: for every corpus and realistic pattern with a `^` or `\\A`,
the search form today (OLD) and under the prototype (NEW), counted by class. Classes: split (the compound of [MATCH-SPLIT]), one (one
attempt), line (`(?m)^` on every branch: the jump to a newline), some (every position). For NEW a `^` pattern on the VM or on the attempt
scan is listed. --list prints every row."""
import collections, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "reread_evidence"))
import census
av = sys.argv[1:]; ENC = ["-e", av[av.index("--enc") + 1] if "--enc" in av else "byte"] + [av[i + 1] for i, x in enumerate(av) if x == "--opt"]
def emit_src(cc, p, f):
    r = subprocess.run(["timeout", "20", cc, "-p", "rx", "--features", "all", "-fno-comments", *ENC, "-o", f, "--pattern", p.encode("latin1")], capture_output=True)
    return None if r.returncode else open(f, encoding="latin1").read()
def emit(cc, p):
    f = tempfile.mkdtemp(prefix="caret.f.") + "/a.c"
    r = subprocess.run(["timeout", "20", cc, "-p", "rx", "--features", "all", "-fno-comments", *ENC, "-o", f, "--pattern", p.encode("latin1")], capture_output=True)
    if r.returncode: return None, (r.stderr or b"").decode("latin1").strip().split("\n")[0][:110]
    c = open(f, encoding="latin1").read(); s = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', c)); m = re.search(r"const size_t start_max = (\w+)", c)
    scan = s.get("DFA_SCAN", "none"); cls = "-"
    if s.get("COMPOUND", "none") != "none": cls = "split"
    elif scan == "attempt": cls = "some" if m and m[1] == "subject_length" else "one"
    if cls == "some" and s.get("DFA_PREFILTER") == "memchr": cls = "line"
    return cls, s.get("ENGINE", "") + "/" + scan
def one(a): return a, emit(av[0], a[0]), emit(av[1], a[0])
if __name__ != "__main__": census_only = True
else:
    pop = [a for a in census.population(None) if "^" in a[0] or "\\A" in a[0]]
    t = collections.Counter(); g = collections.Counter()
    with ThreadPoolExecutor(3) as ex:
        for (p, tag), (c, f), (d, h) in ex.map(one, pop):
            g[c if c else "refused", tag] += 1
            if c in (None, "-") and (d in (None, "-") and f == h): continue
            t[c or "refused", f if c else "", "->", h] += 1
            if "--list" in av or c is None or d is None or c == "split" or f[:3] != h[:3] or c == "-": print(c, f, "->", h, tag, p[:150], sep="\t")
    for k, n in sorted(g.items(), key=str): print("# class", n, *k)
    for k, n in sorted(t.items(), key=lambda x: (str(x[0][0]), -x[1])): print("#", n, *k)
