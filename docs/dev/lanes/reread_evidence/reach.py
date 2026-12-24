#!/usr/bin/env python3
"""reach.py PCREC [--jobs J] -- compile only: how many patterns HAVE each re-reading shape, by what their artifacts say.
  carry   a scan that can read on without end past an accept, or past its start where it is asked again (price.py's needs)
  every   an attempt scan that tries every position (start_max is the subject's end)
  filter  `<prefix>_match` answered by a whole search (RX_DFA_MATCH "search-filter"), and not anchored to one attempt"""
import collections, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import census
src = open(HERE + "/price.py").read()
ns = {"census": census, "re": re}
exec(src[src.index("def needs("):src.index("def one(a)")], ns)


def one(a):
    p, tag = a
    d = tempfile.mkdtemp(prefix="reread.reach.")
    r = subprocess.run(["timeout", "20", sys.argv[1], "-p", "rx", "--features", "all", "-fno-comments", "-o", d + "/r.c", "--pattern", p.encode("latin1")], capture_output=True)
    if r.returncode: return tag, "refused", None, False, False
    c = open(d + "/r.c", encoding="latin1").read()
    st = dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"', c))
    m = re.search(r"const size_t start_max = (\w+)", c)
    form = st.get("ENGINE", "") + "/" + st.get("DFA_SCAN", "no scan") + ("+vm" if st.get("ENGINE") == "vm" and "DFA_SCAN" in st else "")
    return tag, form, ns["needs"](c), bool(m and m[1] == "subject_length"), st.get("DFA_MATCH") == "search-filter" and not (m and m[1] != "subject_length")


if __name__ == "__main__":
    av = sys.argv
    jobs = int(av[av.index("--jobs") + 1]) if "--jobs" in av else 3
    t = collections.defaultdict(collections.Counter)
    with ThreadPoolExecutor(jobs) as ex:
        for tag, form, need, every, filt in ex.map(one, census.population(None)):
            k = t[(tag, form)]; k["all"] += 1; k["carry"] += need is True; k["not told"] += need is None and form != "refused"; k["every"] += every; k["filter"] += filt
    n = 0
    print("%-8s %-22s %6s %6s %8s %6s %6s" % ("set", "form", "all", "carry", "not told", "every", "filter"))
    for k in sorted(t):
        print("%-8s %-22s %6d %6d %8d %6d %6d" % (*k, *(t[k][x] for x in ("all", "carry", "not told", "every", "filter")))); n += t[k]["all"] if k[1] != "refused" else 0
    print("reach: %s (%d patterns compiled)" % ("OK" if n else "FAIL", n))
    sys.exit(0 if n else 1)
