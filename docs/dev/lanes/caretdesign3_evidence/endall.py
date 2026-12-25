"""endall.py BINDIR ENC -- corpus and realistic list: is the artifact of a compile whose first run was ended or held (endall) today's (old) to the byte? How many runs were ended, by which row."""
import sys, subprocess, os, re, collections, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../reread_evidence"); import census
B, enc = sys.argv[1:]; TMP = tempfile.mkdtemp(prefix="ea.", dir=os.environ["TMPDIR"]); loc = threading.local()
def e(c, p):
    if not hasattr(loc, "d"): loc.d = tempfile.mkdtemp(dir=TMP)
    f = loc.d + "/rx.c"; r = subprocess.run(["timeout", "60", B + "/" + c, "-p", "rx", "--features", "all", "-e", enc, "-o", f, "--pattern", p.encode("latin1")], capture_output=True, env=dict(os.environ, CARET_TRACE="1"))
    er = r.stderr.decode("latin1"); er2 = "\n".join(l for l in er.split("\n") if l.startswith("pcrec: error") or "error" in l)
    return (open(f, encoding="latin1").read() if r.returncode == 0 else "REFUSED " + er2), re.findall(r"^CARETRUNG (.*)$", er, re.M)
def one(a):
    x, _ = e("old", a[0]); y, r = e("endall", a[0]); return a[0], x == y, (r or ["-"])[0], x.startswith("REFUSED")
t = collections.Counter(); bad = []
with ThreadPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
    for p, ok, r, ref in ex.map(one, census.population(None)):
        t[r, "same" if ok else "DIFFERENT", "refused today" if ref else ""] += 1
        if not ok: bad.append(p)
print(enc, dict(("%s / %s %s" % k, n) for k, n in sorted(t.items()))); print("\n".join(b[:200] for b in bad[:20]))
