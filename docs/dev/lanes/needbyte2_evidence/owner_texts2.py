#!/usr/bin/env python3
"""owner_texts2.py SCRATCH NAME=PCREC .. -- instructions of a find-all over 16,000 bytes of each unit (review r344's and
report needbyte's texts, for the owner's price table), each compiler over the first."""
import os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
W = [(r"(?i)sel(?:ab)*ect", "utf8", "select", "the select of a row "), (r"[0-9]*aa[bc]", "byte", "aab", "the quick aab of a row "),
     (r"(?<=q)@(?:a|b)*z", "byte", "q@z"), (r"[a-z]+@x", "byte", "see bob@x now ", "a@x", "see bob@y or bob@x now "),
     (r"\b[a-z]+@x\b", "utf8", "a@x ", "see bob@x now "), (r"(?<=x)q[^;]*;", "byte", "xq;", "the xq; of a row ")]
for p, e, *us in W:
    d = tempfile.mkdtemp(dir=sys.argv[1]); fs = []
    for i, u in enumerate(us): fs.append("%s/t%d" % (d, i)); open(fs[-1], "w").write(u * (16000 // len(u)))
    R = []
    for n, b in (a.split("=") for a in sys.argv[2:]):
        os.mkdir(d + "/" + n)
        subprocess.run([b, "-p", "rx", "--features", "all", "-e", e, "-o", "%s/%s/rx.c" % (d, n), "--pattern", p], check=True)
        subprocess.run(["gcc", "-O2", "-w", "-I%s/%s" % (d, n), H + "/price2.c", "%s/%s/rx.c" % (d, n), "-o", d + "/x" + n], check=True)
        R.append((n, [list(map(int, l.split())) for l in subprocess.run([d + "/x" + n] + fs, capture_output=True, text=True).stdout.split("\n") if l]))
    for i, u in enumerate(us):
        b = R[0][1][i]
        print("%-20s %-4s %-26r %5d matches, %5.0f a match" % (p, e, u, b[0], b[2] / max(b[0], 1)), " ".join("%s %.2f" % (n, r[i][2] / b[2]) for n, r in R[1:]))
