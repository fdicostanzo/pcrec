"""lane capdesign: match-here three ways on one pattern: today's VM (va), the trial DFA (ta) and the trial DFA with
`_match`'s table walk replaced BY HAND by the direct test of the W fixed bytes (the test the artifact's own `cover`
search makes at a candidate). Instructions per call, drv.c. BASE= TRIAL= SCR= python3 hand_here.py"""
import os, re, subprocess
H = os.environ["SCR"] + "/../hand"; E = os.path.dirname(os.path.abspath(__file__))
CASES = [("foo(bar)", 6, 'memcmp(p, "foobar", 6) == 0', b"foobar", b"foobaz", b"~~~~~~~~"),
         ("(cat)xcat", 7, 'memcmp(p, "catxcat", 7) == 0', b"catxcat", b"catxcaz", b"~~~~~~~~"),
         ("(a|b)[0-9]c", 3, "(unsigned char)(p[0] - 'a') <= 1 && (unsigned char)(p[1] - '0') <= 9 && p[2] == 'c'", b"a5c", b"a5d", b"~~~~~~~~")]
for pat, w, test, hit, late, miss in CASES:
    for exe, p in ((os.environ["BASE"], "va"), (os.environ["TRIAL"], "ta")):
        subprocess.run([exe, "--features", "all", "-p", p, "-o", H + "/" + p + ".c", "--pattern", pat], check=True)
    t = open(H + "/ta.c").read()
    a = t.index("\nptrdiff_t ta__match(const rx_ctx *ctx)\n{"); b = t.index("\n}\n", a)
    h = t[:a] + "\nptrdiff_t ta__match(const rx_ctx *ctx)\n{\n    if (ctx->pos > ctx->len || ctx->len - ctx->pos < %d) return -1;\n    const unsigned char *p = ctx->subject + ctx->pos;\n    return %s ? %d : -1;" % (w, test, w) + t[b:]
    out = {}
    for name, src in (("dfa", t), ("direct", h)):
        open(H + "/tb.c", "w").write("#include <string.h>\n" + src)
        for f, o in (("va.c", "va.o"), ("tb.c", "ta.o")): subprocess.run(["gcc", "-O2", "-w", "-c", f, "-o", o], cwd=H, check=True)
        subprocess.run(["gcc", "-O2", "-w", "-I", H, E + "/drv.c", H + "/va.o", H + "/ta.o", "-o", H + "/x"], check=True)
        sz = [sum(int(l.split()[1]) for l in subprocess.run(["size", "-A", H + "/" + o], capture_output=True).stdout.decode().split("\n") if l.startswith((".text", ".rodata", ".data"))) for o in ("va.o", "ta.o")]
        q = subprocess.run([H + "/x"], input="".join("%s m 0 %s\n" % (n, x.hex()) for n, x in (("hit", hit), ("late-miss", late), ("miss", miss))).encode(), capture_output=True).stdout.decode()
        out[name] = (sz, [l.split("\t") for l in q.strip().split("\n")])
    v = out["dfa"][1]
    print(pat, "bytes VM %d DFA %d direct %d;" % (out["dfa"][0][0], out["dfa"][0][1], out["direct"][0][1]),
          "; ".join("%s VM %s DFA %s direct %s (%s)" % (v[i][0], v[i][4], v[i][5], out["direct"][1][i][5], out["direct"][1][i][6]) for i in range(3)))
