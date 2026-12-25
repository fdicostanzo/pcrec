"""cause.py BINDIR old new -- why the largest loss is what it is (D233): `(?:^|\\W).*=\\d(?:$|\\s)` on `=a=a..=7`, one thing changed at a time in the emitted C.
as it is | the start state's memchr taken out | the backward pass taken out too (its answer is then wrong: a count only) | a pattern without `^` that main searches so today."""
import sys, subprocess, os, re, tempfile
B, old, new = sys.argv[1:]; A = os.path.dirname(os.path.abspath(__file__)) + "/../caretarch_evidence/two_drv.c"; t = "=a" * 8192 + "=7"
SH = 'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" rx.c o.o -o cmp'
def run(p, c, edit, enc, base=old, t=t):
    d = tempfile.mkdtemp(prefix="cause.", dir=os.environ["TMPDIR"]); os.mkdir(d + "/o")
    for b, o in ((base, d + "/o/rx.c"), (c, d + "/rx.c")): subprocess.run([B + "/" + b, "-p", "rx", "--features", "all", "-fno-comments", "-e", enc, "-o", o, "--pattern", p], check=True, capture_output=True)
    s = open(d + "/rx.c").read(); n = edit(s); open(d + "/rx.c", "w").write(n); assert (n != s) == (edit is not same); open(d + "/t", "w").write(t)
    subprocess.run(["sh", "-c", SH, "sh", d, A], check=True); r = subprocess.run([d + "/cmp", "file", d + "/t"], capture_output=True, text=True).stdout
    x = re.search(r"matches (\d+) before (\d+) after (\d+)", r); return "today %.1f, here %.1f a byte (%.2f)" % (int(x[2]) / len(t), int(x[3]) / len(t), int(x[3]) / int(x[2]))
same = lambda s: s
nomem = lambda s: re.sub(r"if \(forward_state == \d+ && last_accept_position == \(size_t\)-1\) \{", "if (0) {", s, count=1)
noback = lambda s: nomem(s).replace("        size_t match_end_position = last_accept_position;", "        size_t match_end_position = last_accept_position;\n        if (match_end_position) { capture_spans[0][0] = 0; capture_spans[0][1] = (ptrdiff_t)match_end_position; return 1; }", 1)
P = r"(?:^|\W).*=\d(?:$|\s)"
for enc in ("byte", "utf8"):
    print(enc, P); print("  as it is            ", run(P, new, same, enc))
    for n, e in (("no start-state memchr", nomem), ("and no backward pass ", noback)):
        try: print("  " + n, run(P, new, e, enc))
        except AssertionError: print("  " + n, "- nothing to take out")
    q = r"(?:\b|\W).*=\d(?:$|\s)"; print("  without ^, on main today:", q, run(q, old, same, enc))

def scan_of(p, enc):   # which search each compiler emits, for the reader of the figures
    r = []
    for c in (old, new):
        f = tempfile.mkdtemp(prefix="cause.", dir=os.environ["TMPDIR"]) + "/rx.c"; subprocess.run([B + "/" + c, "-p", "rx", "--features", "all", "-fno-comments", "-e", enc, "-o", f, "--pattern", p], check=True, capture_output=True)
        d = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', open(f).read())); r.append(d.get("DFA_SCAN", "-") + "/" + d.get("DFA_PREFILTER", "-"))
    return " -> ".join(r)
r = lambda u, n=16384: (u * (n // len(u) + 1))[:n]
print("the largest of the other kinds, and the named texts")
for enc, p, u in (("byte", r"(?:^|x)[a-z ]*zq(?:$|\s)", r("see xab zq now ")), ("byte", r"(?:^|\W)\w+@\w+(?:$|\s)", "=ab@b" + r("ab")), ("byte", r"(?:^|\n)\s*(?:\n|$)", r("\n")), ("byte", r"(?:^|,)[^,\n]*", r("ab,cd,efg,h\n")), ("utf8", r'(?:^|,)"[^"\n]*"', r('"abcdefgh ijklmnop qrstuvwx abcdefgh ijklmnop qrstuvwx abcdefgh ijklmnop qrstuvwx",')), ("byte", r"(?:^|\s)#\w+", r(" #tag"))):
    print(enc, p, scan_of(p, enc)); print("  as it is            ", run(p, new, same, enc, t=u))
    for n, e in (("no start-state search", nomem), ("and no backward pass ", noback)):
        try: print("  " + n, run(p, new, e, enc, t=u))
        except AssertionError: print("  " + n, "- the emitted C holds no such line")
