#!/usr/bin/env python3
"""moved.py REF_PCREC NEW_PCREC > movers.tsv -- every corpus pattern (byte and utf8, --features all) whose artifact
differs, with NEW's scan and the two REQ_WHY stamps. REF is main built with this branch's abi number."""
import collections, concurrent.futures as cf, json, os, re, subprocess, sys
ROOT = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../../..")
sys.path.insert(0, ROOT + "/scripts")
import emit_sweep as E

ref, new = sys.argv[1:3]
pats = sorted({x[2] for x in E.enumerate_corpus(new, ROOT, 60)})


def one(a):
    enc, p = a
    o = [subprocess.run(["nice", b, "-p", "rx", "--features", "all", "-e", enc, "-o", "-", "--pattern", p],
                        capture_output=True) for b in (ref, new)]
    if o[0].stdout == o[1].stdout and o[0].returncode == o[1].returncode:
        return o[1].returncode == 0, None
    st = [{k: (re.search(rb'define RX_%s "(.*?)"' % k.encode(), r.stdout) or [0, b"-"])[1].decode() for k in ("DFA_SCAN", "REQ_WHY")}
          for r in o]
    q = p.decode("latin1") if isinstance(p, bytes) else p.encode("utf8", "surrogateescape").decode("latin1")
    return True, (enc, json.dumps(q), st[1]["DFA_SCAN"], st[0]["REQ_WHY"], st[1]["REQ_WHY"])


with cf.ThreadPoolExecutor(3) as ex:
    R = list(ex.map(one, [(e, p) for e in ("byte", "utf8") for p in pats]))
mv = [m for _, m in R if m]
print("# %d of %d compiles moved: %s" % (len(mv), sum(ok for ok, _ in R), dict(collections.Counter(m[2:] for m in mv))))
print("enc\tpattern\tscan\twhy before\twhy after")
for m in sorted(mv): print("\t".join(m))
