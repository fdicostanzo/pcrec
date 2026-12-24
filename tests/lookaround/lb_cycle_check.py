#!/usr/bin/env python3
"""tests/lookaround/lb_cycle_check.py -- K143: call cycles through lookbehinds
held in lookaheads, over a generated family, against libpcre2: the accept or
refuse verdict AND the refusal's pattern offset. Opt-in (seconds); the corpus
pins the witnesses (tests/lookaround/d27/vlb2_refuse.rxt, `perr N`).

    [PROCS=3] python3 tests/lookaround/lb_cycle_check.py [PCREC]

Two or three groups (T2, T3), each holding one assertion form (HOLD: a
lookbehind written plainly, or in a lookahead, a nested lookahead, another
lookbehind, a DEFINE), whose lookbehinds call each other or themselves (C2,
C3). Populations are pinned exactly (K35); exit 1 on any difference.
"""
import collections
import itertools
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "docs", "design", "eng_brep_measurements", "probes"))
import pcre2_ctypes as P  # noqa: E402

HOLD = ["(?<=@)", "(?=(?<=@))", "(?!(?<=@))", "(?=x|(?<=@))", "(?=(?=(?<=@)))",
        "(?=a(?<!@))", "(?<=b(?=(?<=@)))", "(?=@)", "(?=(?<=b(?<=@)))",
        "(?=(?(DEFINE)(?<=@)))", "(?=(?<=b|@))", "(?>(?=(?<=@)))"]
T2 = ["(%s)(a%s)", "(%s)(a%s)x", "(a%s|b)(%s)", "(%s(a%s))", "(a%s)?(b%s){2}",
      "(?(DEFINE)(%s)(a%s))x(?1)", "%s(a)(a%s)"]
C2 = [("(?2)", "(?1)"), ("(?1)", "(?2)"), ("(?2)", "a"), ("(?2)", "(?2)"),
      ("(?R)", "(?1)"), ("\\2", "(?1)"), ("(?2)", "\\1")]
T3 = ["(%s)(a%s)(b%s)", "(%s(a%s))(b%s)"]
C3 = [("(?2)", "(?3)", "(?1)"), ("(?3)", "(?1)", "(?2)"), ("(?2)", "(?3)", "a")]
PIN = "total=10128 accept=3542 refuse=6586 bad=0"


def family():
    """The patterns, each once, in a fixed order."""
    rows = {}
    for shells, holds, calls in ((T2, HOLD, C2), (T3, HOLD[:8], C3)):
        for t in shells:
            for h in itertools.product(holds, repeat=len(calls[0])):
                for c in calls:
                    rows[t % tuple(a.replace("@", b) for a, b in zip(h, c))] = 1
    return list(rows)


def pcre2_verdict(pat):
    """None on an accept, else the refusal's offset."""
    try:
        P.compile(pat)
        return None
    except P.Pcre2Error as e:
        return int(re.search(r"offset (\d+)", str(e)).group(1))


def pcrec_verdict(pcrec, pat):
    """None on an accept, else the refusal's offset; a crash is a string."""
    r = subprocess.run([pcrec, "--features", "all", "-p", "rx", "-o", "-",
                        "--pattern", pat], capture_output=True, timeout=120)
    if r.returncode == 0:
        return None
    m = re.search(rb"\(pattern offset (\d+)\)", r.stderr)
    return int(m.group(1)) if r.returncode == 1 and m else "rc %d" % r.returncode


def main():
    pcrec = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "pcrec")
    pats = family()
    with ThreadPoolExecutor(int(os.environ.get("PROCS", "3"))) as ex:
        mine = list(ex.map(lambda p: pcrec_verdict(pcrec, p), pats))
    count = collections.Counter(total=len(pats))
    for pat, got in zip(pats, mine):
        want = pcre2_verdict(pat)
        k = "bad" if got != want else "accept" if want is None else "refuse"
        count[k] += 1
        if k == "bad" and count["bad"] <= 20:
            print("%s\tpcrec %s, libpcre2 %s (None: accepts)" % (pat, got, want))
    line = " ".join("%s=%d" % (k, count[k]) for k in ("total", "accept", "refuse", "bad"))
    print("lb_cycle_check: " + line)
    if line != PIN:
        print("lb_cycle_check: MOVED, pinned " + PIN)
        sys.exit(1)


if __name__ == "__main__":
    main()
