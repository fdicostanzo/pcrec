"""size.py BINDIR ENC old new -- object bytes (text and data, gcc -O2) of short patterns with `^` on some branches: the loss probe's heads and bodies, no tail. Median, largest, by scan."""
import sys, subprocess, os, re, statistics, tempfile, itertools
B, ENC, old, new = sys.argv[1:]; s = open(os.path.dirname(os.path.abspath(__file__)) + "/loss.py").read(); g = {}
exec(s[s.index("heads = ["):s.index("if os.environ.get(\"FIXED\")")], g); d = tempfile.mkdtemp(prefix="sz.", dir=os.environ["TMPDIR"]); R = []
def sz(c, p):
    if subprocess.run([B + "/" + c, "-p", "rx", "--features", "all", "-fno-comments", "-e", ENC, "-o", d + "/rx.c", "--pattern", p], capture_output=True).returncode: return 0
    subprocess.run(["gcc", "-O2", "-w", "-c", d + "/rx.c", "-o", d + "/o.o"], check=True); x = subprocess.run(["size", d + "/o.o"], capture_output=True, text=True).stdout.split("\n")[1].split(); return int(x[0]) + int(x[1])
short = [h + b[1] for (h, _), b in itertools.product(g["heads"], g["bodies"])] + [h + b for (h, _), b in itertools.product(g["heads"], ("foo", "x", "#\\w+", "\\d+", "foo(?:\\s|$)"))]
for p in short:
    a, b = sz(old, p), sz(new, p)
    if a and b: R.append((b / a, a, b, p))
R.sort(); v = [x[0] for x in R]; print(ENC, len(R), "short patterns, object bytes new against today: median %.2f, largest %.2f, over 1.5: %d, over 2: %d; at %s %d -> %d" % (statistics.median(v), v[-1], sum(x > 1.5 for x in v), sum(x > 2 for x in v), R[-1][3], R[-1][1], R[-1][2]))
