#!/usr/bin/env python3
"""charwalk.py REF NEW MOVERS.tsv SCRATCH -- the character walk's pre-check: instructions of a find-all, NEW over
REF, on 16,000 bytes of a unit that matches (dense), the unit among words, prose, each byte of the needed run
repeated (F7 of review r344: the run's scan byte dense, no match), the same with the unit at the end (F2 of review
r348: the pre-check reads all of the text and then the walk does), and prose without the unit's bytes."""
import json, os, random, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import price2 as P
ref, new, movers, scratch = sys.argv[1:5]
prose = open(P.ROOT + "/docs/dev/decisions.md", "rb").read()[:16000]
prose = bytes(b if b < 128 else 32 for b in prose)
for l in open(movers):
    e, pat, *r = (l.rstrip("\n") + "\t").split("\t")
    if not r or r[0] != "char-step": continue
    pat = json.loads(pat); p = pat.encode("latin1"); d = tempfile.mkdtemp(dir=scratch); st = ""
    for n, b in (("r", ref), ("n", new)):
        os.mkdir(d + "/" + n)
        subprocess.run([b, "-p", "rx", "--features", "all", "-e", e, "-o", "%s/%s/rx.c" % (d, n), "--pattern", p], check=True)
        subprocess.run(["gcc", "-O2", "-w", "-I%s/%s" % (d, n), P.HERE + "/price2.c", "%s/%s/rx.c" % (d, n), "-o", d + "/x" + n], check=True)
        st = open("%s/%s/rx.c" % (d, n), encoding="latin1").read()
    run, by = [re.search(r'RX_REQ_%s "([^"@/]*)' % k, st)[1] for k in ("RUN", "BYTE")]
    bs = {int(x, 16) for x in re.findall("..", re.sub(r"\[.*?\]", "", run))} if run != "none" else {int(by)}
    u = P.unit(p, True, random.Random(1)) or b"foo "
    if (b"foo" in p): u = b"foo\n" if b"$" in p else b"foo "
    T = {"dense": u * (16000 // len(u)), "words": (b"the " + u + b"of it ") * (16000 // (len(u) + 10)), "prose": prose}
    T.update({"%s.." % chr(b): bytes([b]) * 16000 for b in sorted(bs)})
    T.update({"%s..u" % chr(b): bytes([b]) * 16000 + b" " + u.rstrip(b" ") for b in sorted(bs) if b < 128})
    T["absent"] = bytes(32 if b in bs else b for b in prose)
    fs = []
    for i, t in enumerate(T.values()): fs.append("%s/t%d" % (d, i)); open(fs[-1], "wb").write(t)
    o = [[list(map(int, x.split())) for x in subprocess.run([d + "/x" + n] + fs, capture_output=True).stdout.decode().split("\n") if x] for n in "rn"]
    print(e, repr(pat), "unit", u, "run", run, " ".join("%s %d->%d=%.2f%s" % (k, a[2], b[2], b[2] / a[2], "" if a[0] == b[0] else " MATCHES DIFFER") for k, a, b in zip(T, *o)))
