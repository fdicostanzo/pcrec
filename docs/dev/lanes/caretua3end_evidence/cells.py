"""cells.py BINDIR A,B[,C..] < CELLS -- find-all instructions of compiler A's artifact against each other one's, on named cells. CELLS: one per line, tab
separated: encoding, pattern, prefix, unit, suffix (python escapes; \\\\ for a backslash), bytes; '@file' as the unit reads a file. Answers are compared.
Prints ratio, both counts, instructions a byte, matches, stamps."""
import sys, subprocess, re, os, tempfile
B, cs = sys.argv[1], sys.argv[2].split(","); A = "/home/pcrec/projects/pcrec/worktrees/caretua3fix/docs/dev/lanes/caretarch_evidence/two_drv.c"; memo = {}
SH = 'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" rx.c o.o -o cmp'
def build(enc, p, c):
    k = (enc, p, c)
    if k in memo: return memo[k]
    d = tempfile.mkdtemp(prefix="cell.", dir=os.environ["TMPDIR"]); os.mkdir(d + "/o")
    for b, o in ((cs[0], d + "/o/rx.c"), (c, d + "/rx.c")):
        r = subprocess.run([B + "/" + b, "-p", "rx", "--features", "all", "-fno-comments", "-e", enc, "-o", o, "--pattern", p], capture_output=True, text=True)
        if r.returncode: memo[k] = (None, b + ": " + r.stderr[:100]); return memo[k]
    s = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', open(d + "/rx.c").read()))
    subprocess.run(["sh", "-c", SH, "sh", d, A], check=True)
    memo[k] = (d + "/cmp", "/".join(s.get(x, "-") for x in ("ENGINE", "DFA_SCAN", "DFA_PREFILTER", "REQ_WHY", "REQ_HANDOFF"))); return memo[k]
un = lambda s: s.encode("latin1").decode("unicode_escape").encode("latin1")
for l in sys.stdin:
    l = l.rstrip("\n")
    if not l or l[0] == "#": print(l); continue
    enc, p, pre, u, suf, n = l.split("\t"); n = int(n)
    if u[0] == "@": body = open(u[1:], "rb").read(); body = (body * (n // max(1, len(body)) + 1))[:n]
    else: body = un(u) * (n // max(1, len(un(u))))
    t = un(pre) + body + un(suf); out = []
    fd, f = tempfile.mkstemp(prefix="t.", dir=os.environ["TMPDIR"]); os.write(fd, t); os.close(fd)
    for c in cs[1:]:
        x, st = build(enc, p, c)
        if not x: out.append("%-6s refused %s" % (c, st)); continue
        r = subprocess.run(["timeout", "100", x, "file", f], capture_output=True, text=True).stdout; z = re.search(r"ended before (-?\d+) after (-?\d+)", r); m = re.search(r"matches (\d+) before (\d+) after (\d+)( DIFF)?", r)
        if not m: out.append("%-6s timeout" % c); continue
        a, b = int(m[2]), int(m[3])
        out.append("%-6s %8.2f  %d -> %d, %.1f a byte, %s matches%s  %s" % (c, b / max(1, a), a, b, b / max(1, len(t)), m[1], (" DIFFERENT" if m[4] else "") + (" ENDED %s,%s" % (z[1], z[2]) if z[0][-1] != "0" or z[1] != "0" else ""), st))
    print("%s  %s  | %s + %s x%d + %s\n    %s" % (enc, p, pre[:20], u[-40:], n, suf[:20], "\n    ".join(out)), flush=True)
