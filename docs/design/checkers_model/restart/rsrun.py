"""rsrun.py -- pool driver for rscheck.py (restart_theory.md section 5).

    RSBIN=.. RSWORK=.. python3 -I rsrun.py POOL N JOBS OUT [FIRST COUNT [STEP]]

POOL: rsgen.py's `family<TAB>pattern` lines; patterns [FIRST, FIRST+COUNT) are run on JOBS worker processes
(JOBS=1 is the serial control); STEP (rev 2) takes every STEP-th pattern from FIRST, COUNT of them, so a control slice
spans every family (the rev 2 control: `0 120 127`). Writes OUT (one JSON line per pattern and build, the family added) and ends it with a
trailer line `{"DONE": <patterns>, "seconds": ..}`; OUT.progress holds the running count."""
import json, multiprocessing as mp, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rscheck

_subs = None; _N = None


def init(N):
    global _subs, _N
    _N = N; _subs = rscheck.subjects(N)


def work(item):
    fam, pat = item; res = []; cache = {}
    for b in ("dflt", "lever"):
        try:
            r = rscheck.check(pat, b, _N, _subs, cache)
        except Exception as ex:
            r = dict(pattern=pat, build=b, status="crash", why=repr(ex)[:300])
        r["family"] = fam; res.append(r)
    return res


def main():
    pool_f, N, jobs, out_f = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    items = [tuple(l.rstrip("\n").split("\t", 1)) for l in open(pool_f) if l.strip()]
    if len(sys.argv) > 5:
        first, count = int(sys.argv[5]), int(sys.argv[6])
        step = int(sys.argv[7]) if len(sys.argv) > 7 else 1
        items = items[first::step][:count]
    t0 = time.time(); done = 0
    with open(out_f, "w") as out, mp.Pool(jobs, initializer=init, initargs=(N,)) as pool:
        for res in pool.imap_unordered(work, items, chunksize=1):
            for r in res: out.write(json.dumps(r) + "\n")
            out.flush(); done += 1
            if done % 20 == 0:
                with open(out_f + ".progress", "w") as pf: pf.write("%d/%d %.0fs\n" % (done, len(items), time.time() - t0))
        out.write(json.dumps({"DONE": done, "seconds": round(time.time() - t0)}) + "\n")


if __name__ == "__main__":
    main()
