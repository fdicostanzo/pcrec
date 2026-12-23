#!/usr/bin/env python3
"""shared_names_search.py SEED N [PCREC] -- opt-in search for wrong answers
where two or more references read one shared list of groups (review r308 F3).

N random patterns: 2 to 4 groups of one name, some referring to the name
themselves, then 2 or 3 repeats each followed by a reference, caseful or
caseless. Each one pcrec accepts is built and asked, on every subject over
`abAB` up to 5 characters, for the whole-match span; libpcre2 is the oracle.
Prints each pattern with a wrong answer and a count line; exit 1 on any wrong
answer or when nothing was compared. The rows of shared_names.rxt are what
its first form found on two wrong versions of the compiler (S5138, S5143);
`1 3000` takes about a minute and a half on three cores.
"""
import ctypes
import itertools
import os
import random
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "docs", "design", "eng_brep_measurements", "probes"))
import pcre2_ctypes as P  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "tests", "lib"))
import pcrec_tmproot  # noqa: F401,E402  (roots tempfile under scripts/tmpdir.sh)

JOBS = int(os.environ.get("JOBS", "3"))
BATCH = 16


def patterns(seed, n):
    r = random.Random(seed)

    def ref():
        s = r.choice(["\\k<n>", "(?P=n)", "\\k{n}"])
        return r.choice([s, "(?i:%s)" % s, "(?i:%s)" % s, "(?-i:%s)" % s,
                         "(?:%s|%s)" % (s, r.choice("abAB")), s + "?"])

    def body():
        m = r.choice("abAB")
        x = r.choice([m, m, m + "?" + r.choice("abAB"), m + r.choice("abAB"),
                      "[%s]" % r.choice(["aB", "Ab", "ab"]), m + "|" + r.choice("abAB")])
        if r.random() < .3:
            x = r.choice([x + ref(), "(?:%s|%s)" % (ref(), x), x + "(?:%s)?" % ref()])
        return x

    def rep():
        return (r.choice(["a", "A", "b", "B", "[aB]", "[Ab]", "(?i:a)", "."]) +
                r.choice(["+", "*", "+", "{1,3}", "?"]))

    seen = {}
    while len(seen) < n:
        head = ["(?<n>%s)" % body() + r.choice(["", "?", "", "{0}"])
                for _ in range(r.randint(2, 4))]
        tail = [rep() + ref() for _ in range(r.randint(2, 3))]
        if r.random() < .3:
            head.insert(r.randint(0, len(head)), tail.pop())
        p = "(?J)" + "".join(head + tail)
        if len(p) <= 140:
            seen[p] = True
    return list(seen)


def main():
    seed, n = int(sys.argv[1]), int(sys.argv[2])
    pcrec = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "build", "pcrec")
    subjects = ["".join(t) for k in range(6) for t in itertools.product("abAB", repeat=k)]
    pats = patterns(seed, n)
    with tempfile.TemporaryDirectory(prefix="shared_names.") as d:
        def emit(i):
            return subprocess.run([pcrec, "--features", "all", "-p", "q%d" % i, "-o",
                                   "%s/q%d.c" % (d, i), "--pattern", pats[i]],
                                  capture_output=True, timeout=120).returncode == 0

        def link(ids):
            so = "%s/b%d.so" % (d, ids[0])
            subprocess.run([os.environ.get("CC", "gcc"), "-w", "-O1", "-shared", "-fPIC", "-o", so] +
                           ["%s/q%d.c" % (d, i) for i in ids], check=True, timeout=600)
            return so

        with ThreadPoolExecutor(JOBS) as ex:
            ok = [i for i, good in enumerate(ex.map(emit, range(n))) if good]
            batches = [ok[k:k + BATCH] for k in range(0, len(ok), BATCH)]
            libs = list(ex.map(link, batches))
        compared = wrong = skipped = 0
        for ids, so in zip(batches, libs):
            lib = ctypes.CDLL(so)
            for i in ids:
                f = getattr(lib, "q%d_search" % i)
                f.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_void_p]
                f.restype = ctypes.c_ssize_t
                caps = (ctypes.c_ssize_t * 64)()
                rx = P.Compiled(pats[i])
                compared += 1
                for s in subjects:
                    rc = f(s.encode(), len(s), 0, caps)
                    if rc not in (0, 1):
                        skipped += 1      # a budget return, no answer
                        continue
                    want = rx.search(s, 0)
                    want = None if want is None else tuple(want[0])
                    got = (caps[0], caps[1]) if rc else None
                    if got != want:
                        wrong += 1
                        print("WRONG %s on '%s': pcrec %s, libpcre2 %s" % (pats[i], s, got, want))
                        break
        print("patterns %d, compared %d on %d subjects each, wrong %d, budget returns %d"
              % (n, compared, len(subjects), wrong, skipped))
    return 1 if wrong or not compared else 0


if __name__ == "__main__":
    sys.exit(main())
