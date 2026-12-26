"""limits.py BINDIR OLD NEW -- the design's limits.py (caretdesign3_evidence), reading the lever's own FIRSTRUN lines: the patterns that pass a limit under the lever, at every option that decides an engine: is what ships today's artifact?"""
import subprocess, sys, os, re, collections
B, old, new = sys.argv[1:4]; o = os.environ["TMPDIR"] + "/lim.%d.c" % os.getpid()
P = [("byte", r"(?:^|a)(?=[ab]{10}\d)\w+z"), ("utf8", r"(?:^|\s)(\p{L}+)\d\p{L}+"), ("utf8", r"(?:^|\s)\p{L}+\d"), ("byte", r"(^[ab]{14}a[ab]*c|d)(e|f)"), ("byte", r"^[ab]{14}a[ab]*c|d"),
     ("byte", r"^z|(?<=[bdfhjlnp])1|(?<=[cdghklop])2|(?<=[efghmnop])3|(?<=[i-p])4"), ("byte", r"^\w{16}\d\w*:|d$"), ("utf8", r"(?:^|\s)(\p{L}{2,5})\d\p{L}+"), ("utf8", r"(?:^|\s)(\p{L}{2,9})\d\w+"),
     ("utf8", r"(?:^|\s)\p{L}+\d\p{L}+"), ("byte", r"(?:^|\s)([ab]{11}a[ab]*(?:(?:(c|d){17}){17}){2}z)"), ("byte", r"(?:^|\s)([ab]{10}a[ab]*(?:(?:(?:(c|d){17}){17}){17}){17}z)"), ("byte", r"a{0,4}^"),
     # r368 F6, F7, F8
     ("byte", r"(?:^|x)[ab]*a[ab]{12}c"), ("byte", r"^a\z|(?m)(?:^|x)[ab]*a[ab]{11}\z"), ("byte", r"^[ab]{14}a[ab]*c\z|(?m)(?:^|x)b\z"), ("byte", r"(?:^|x)a{0,65535}b"), ("byte", r"(?:^|(?<=key=))a{0,65535}b"), ("byte", r"\w$|^x\s\b$|\s$")]
O = [[], ["--size-cap=refuse"], ["--engine=dfa"], ["--engine=vm"], ["-fprefilter"], ["--no-captures"], ["--tune=-1"], ["--tune=1"], ["-fno-anchored-dfa"]]
def emit(c, e, p, x):
    r = subprocess.run(["timeout", "100", B + "/" + c, "-p", "rx", "--features", "all", "-e", e, "-o", o, *x, "--pattern", p], capture_output=True, text=True, env=dict(os.environ, CARET_TRACE="1"))
    rung = [" ".join(l.split("\t")[2:]) for l in r.stderr.split("\n") if l.startswith("FIRSTRUN\t-\t")]; er = "\n".join(l for l in r.stderr.split("\n") if not l.startswith("FIRSTRUN"))
    return (open(o).read() if r.returncode == 0 else "REFUSED " + er), rung
t = collections.Counter()
for e, p in P:
    for x in O:
        a, _ = emit(old, e, p, x); b, r = emit(new, e, p, x)
        st = lambda c: "refused" if c.startswith("REFUSED") else "/".join(re.findall(r'#define RX_(?:ENGINE|DFA_SCAN|VM_PREFILTER|UNROLL_K|ENGINE_SEL) "?([^"\n]*)', c))
        v = "today's" if a == b else "moved"; t[v, bool(r)] += 1
        if r or v == "moved": print("%-8s %-5s %-60s %-20s fell back at %s | %s -> %s" % (v, e, p[:60], " ".join(x), ",".join(r) or "-", st(a), st(b)))
print({"%s, %s" % (k[0], "fell back" if k[1] else "fits"): n for k, n in t.items()})
