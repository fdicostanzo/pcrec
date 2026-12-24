#!/usr/bin/env python3
"""price.py OLD NEW DRILL.tsv ROW OUT.tsv [--enc E] [--jump] [--skip-split] -- instructions, today (OLD) against a trial (NEW), for the patterns
drill.py put on ROW. caretarch2's script with its floor removed (r332 G4). One line each, tab separated: the LARGEST ratio over ALL probe texts
(8 KiB of prefix+unit*n+suffix), the largest at 64 and at 256 KiB (of the five texts with the largest ratios at 8 KiB), the ratio on the costliest
text, find-all over 256 KiB of the specification text (ordinary text) and one call over it, object bytes, one match-here in 16 KiB, the
largest ratio over only the texts today reads in more than 20,000 instructions (revision 2's figure), both instruction counts behind the largest
at 8 and at 256 KiB, the text, the pattern. Every answer is compared. --jump: the kit's planned one-byte jump written by hand (two.py's). Texts are a sorted list and
seeded by the pattern, so two runs print the same texts; instruction counts repeat to a few units."""
import os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "caretarch_evidence")
sys.path.insert(0, os.path.join(HERE, "..", "reread_evidence")); sys.path.insert(0, A)
import census, two
av = sys.argv[1:]; OLD, NEW, DRILL, ROW, OUT = av[:5]; ENC = av[av.index("--enc") + 1] if "--enc" in av else "byte"
TMP = tempfile.mkdtemp(prefix="caret2p."); TEXT = TMP + "/text"
open(TEXT, "wb").write(b"".join(open(os.path.join(census.ROOT, "docs/spec", x), "rb").read() for x in ("tuning.md", "match_api.md", "limits.md"))[:262144])
def run(a, t=120):
    try: return subprocess.run(a, capture_output=True, text=True, timeout=t, errors="replace")
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(a, 124, "", "")
def num(o, k="before"):
    m = re.search(k + r".*?(\d+) after (\d+)" if k == "before" else k + r".*?before (\d+) after (\d+)", o); return (int(m[1]), int(m[2])) if m else (0, 0)
def one(a):
    i, p = a; d = TMP + "/%d" % i; os.makedirs(d + "/o"); cs = []
    for cc, o in ((OLD, d + "/o/rx.c"), (NEW, d + "/rx.c")):
        subprocess.run([cc, "-p", "rx", "--features", "all", "-fno-comments", "-e", ENC, "-o", o, "--pattern", p.encode("latin1")], capture_output=True)
        cs.append(open(o, encoding="latin1").read())
    if "--jump" in av: open(d + "/rx.c", "w", encoding="latin1").write(two.jump(cs[1])[0])
    b = run(["sh", "-c", 'cd "$1" && gcc -O2 -w -Io -c o/rx.c -o o.o && gcc -O2 -w -I. -c rx.c -o m.o && nm -g --defined-only o.o | awk \'{print $3 " o_" $3}\' > sym && size o.o m.o | awk \'NR>1{print $1+$2}\' > sz && objcopy --redefine-syms=sym o.o && gcc -O2 -w -I. "$2" o.o m.o -o cmp', "sh", d, A + "/two_drv.c"])
    if b.returncode: return None, p, b.stderr[-200:]
    ts = {t[1:] for c in cs for t in census.texts(p, c, random.Random(p))[0]}
    ts |= {(u, b"") for u, s in ts} | {(u[:3] + b"\n", b"") for u, s in ts} | {(u[:2] + b" ", s) for u, s in ts}
    h = census.hx; find = lambda t, n: run([d + "/cmp", "find", "-", h(t[0]), h(t[1]), str(n)])
    al, cost, bad = [], (0, 0.0), False
    for t in sorted(t for t in ts if t[0]):
        r = find(t, 8192); bad |= r.returncode == 1; x = num(r.stdout)
        if x[0]: al.append((round(x[1] / x[0], 2), x, t))   # rounded: a tie goes to the first text in order
        if x[0]: cost = max(cost, (max(x), x[1] / x[0]))
    al.sort(key=lambda z: -z[0]); top = al[0]; dear = max([z[0] for z in al if z[1][0] > 20000] or [0.0])
    big = [max((num(find(z[2], n).stdout) for z in al[:5]), key=lambda x: x[1] / max(1, x[0])) for n in (65536, 262144)]
    f = run([d + "/cmp", "file", TEXT]); m = run([d + "/cmp", "match", "78", "16384"]); bad |= 1 in (f.returncode, m.returncode)
    return (("DIFFERENT" if bad else "same"), "%.2f" % top[0], *("%.2f" % (y / max(1, x)) for x, y in big), "%.2f" % cost[1], *num(f.stdout, "all"), *num(f.stdout, "call"),
            *open(d + "/sz").read().split(), *num(m.stdout, "match"), "%.2f" % dear, *top[1], *big[1], " ".join(map(h, top[2]))), p, ""
pats = [l.rstrip("\n").split("\t") for l in open(DRILL, encoding="latin1")]
pats = [x[5] for x in pats if x[0] == ROW and "/empty/" not in x[3] and not ("--skip-split" in av and "/split/" in x[3])]
with open(OUT, "w", encoding="latin1") as f, ThreadPoolExecutor(3) as ex:
    f.write("# answers, largest ratio at 8K, 64K, 256K, costliest-text ratio, find-all old new, call old new, object old new, match-here old new, largest over 20,000 only, largest's old new at 8K, at 256K, text, pattern\n")
    for r, p, e in ex.map(one, enumerate(pats)): f.write("\t".join(map(str, r or ("NOBUILD", e))) + "\t" + p + "\n"); f.flush()
