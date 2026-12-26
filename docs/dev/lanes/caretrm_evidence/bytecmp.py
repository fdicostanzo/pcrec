#!/usr/bin/env python3
"""bytecmp.py BASE NEW POP OUT.tsv [JOBS] -- does NEW emit BASE's bytes?

  bytecmp.py --population OUT     write the population: every distinct `pattern` line of tests/**/*.rxt and of the
                                  three realistic lists (reread_evidence/census.py), one hex pattern a line.

Every pattern of POP under each ARM (encoding by engine), all features: C text, exit code and stderr of the two compilers
compared. A pattern that moves is one line of OUT (arm, kind, stamps of both sides, pattern). Exit 1 on any."""
import collections, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
ARMS = [(e, x) for x in ("", "--engine=dfa", "--engine=vm") for e in ("byte", "utf8")]
if os.environ.get("ARMS") == "default": ARMS = ARMS[:2]
KEYS = ("ENGINE", "DFA_SCAN", "COMPOUND", "REQ_WHY")


def run(b, enc, x, p):
    a = [b, "-p", "rx", "--features", "all", "-e", enc] + ([x] if x else []) + ["-o", "-", "--pattern", p]
    r = subprocess.run(["/usr/bin/gnutimeout", "120"] + a, capture_output=True)
    return r.returncode, r.stdout, r.stderr.replace(b.encode(), b"PCREC")


def stamps(r):
    if r[0]: return "rc%d %s" % (r[0], r[2][-120:].decode("latin1").strip().replace("\n", " "))
    d = dict(re.findall(rb'#define RX_(\w+) "([^"\n]*)"', r[1]))
    return "/".join(d.get(k.encode(), b"-").decode("latin1") for k in KEYS)


def main():
    if sys.argv[1] == "--population":
        sys.path.insert(0, os.path.join(HERE, "..", "reread_evidence"))
        import census
        with open(sys.argv[2], "w") as f:
            for p, _tag in census.population(None): f.write(p.encode("latin1").hex() + "\n")
        return 0
    base, new, pop, out = sys.argv[1:5]
    jobs = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    pats = [bytes.fromhex(l.strip()) for l in open(pop) if l.strip()]
    pats = [p for p in pats if b"\0" not in p]
    total = 0
    with open(out, "w", encoding="latin1") as f, ThreadPoolExecutor(jobs) as ex:
        for enc, x in ARMS:
            def one(p): return p, run(base, enc, x, p), run(new, enc, x, p)
            n = collections.Counter()
            for p, a, b in ex.map(one, pats):
                n["compiled" if a[0] == 0 else "refused"] += 1
                if a != b:
                    n["MOVED"] += 1
                    f.write("\t".join((enc + x, stamps(a), stamps(b), p.decode("latin1"))) + "\n")
            total += n["MOVED"]
            print("ARM %s %s: %d patterns, %d compiled, %d refused, %d moved" % (enc, x or "default", len(pats), n["compiled"], n["refused"], n["MOVED"]), flush=True)
    print("== BYTECMP COMPLETE: %d moved over %d arms" % (total, len(ARMS)))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
