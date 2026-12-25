"""mh.py BINDIR old A [B..] < CELLS -- one match-here at position 1 of UNIT repeated to 1, 16 and 256 KiB: instructions of each trial against today's (r368 F6). CELLS: encoding, pattern, unit in hex."""
import sys, subprocess, os, re, tempfile
B, old, *vs = sys.argv[1:]; A = os.path.dirname(os.path.abspath(__file__)) + "/../caretarch_evidence/two_drv.c"
SH = 'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" rx.c o.o -o cmp'
for l in sys.stdin:
    if not l.strip(): continue
    enc, p, u = l.rstrip("\n").split("\t")
    for v in vs:
        d = tempfile.mkdtemp(prefix="mh.", dir=os.environ["TMPDIR"]); os.mkdir(d + "/o"); st = []
        for b, o in ((old, d + "/o/rx.c"), (v, d + "/rx.c")):
            subprocess.run([B + "/" + b, "-p", "rx", "--features", "all", "-fno-comments", "-e", enc, "-o", o, "--pattern", p], capture_output=True, check=True)
            s = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', open(o).read())); st.append("/".join(s.get(k, "-") for k in ("ENGINE", "DFA_SCAN", "DFA_MATCH")))
        subprocess.run(["sh", "-c", SH, "sh", d, A], check=True); out = []
        for n in (1024, 16384, 262144):
            x = re.search(r"before (\d+) after (\d+)", subprocess.run(["timeout", "60", d + "/cmp", "match", u, str(n)], capture_output=True, text=True).stdout); out.append("%s -> %s" % (x[1], x[2]) if x else "?")
        print("%-5s %-5s %-45s %s | %s | %s" % (enc, v, p, " | ".join(out), st[0], st[1]), flush=True)
