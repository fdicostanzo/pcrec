"""same.py BINDIR ENC A B -- corpus and realistic list: which patterns' artifact differs between trials A and B."""
import sys, subprocess, os, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../reread_evidence"); import census
B, enc, x, y = sys.argv[1:]; TMP = tempfile.mkdtemp(prefix="same.", dir=os.environ["TMPDIR"]); loc = threading.local()
def e(c, p):
    if not hasattr(loc, "d"): loc.d = tempfile.mkdtemp(dir=TMP)
    r = subprocess.run(["timeout", "60", B + "/" + c, "-p", "rx", "--features", "all", "-fno-comments", "-e", enc, "-o", loc.d + "/rx.c", "--pattern", p.encode("latin1")], capture_output=True)
    return open(loc.d + "/rx.c", encoding="latin1").read() if r.returncode == 0 else None
pop = census.population(None)
with ThreadPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex: d = [p for p, s in ex.map(lambda a: (a[0], e(x, a[0]) == e(y, a[0])), pop) if not s]
print(enc, len(pop), "patterns;", x, "against", y, "differ on", len(d)); print("\n".join(p[:160] for p in d))
