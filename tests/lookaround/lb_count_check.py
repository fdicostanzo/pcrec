#!/usr/bin/env python3
"""tests/lookaround/lb_count_check.py -- K168: WHICH lookbehinds count toward
`rx_VALID_LB`, over a generated family, against libpcre2's
PCRE2_INFO_MAXLOOKBEHIND (match_api.md §9.4¶2). Opt-in (about a minute at
PROCS=3); tests/lookaround/vlb_accept.py's K168 cells are its sample in
`make test-lookaround`.

    [PROCS=3] python3 tests/lookaround/lb_count_check.py [PCREC [OUT.tsv]]

THE FAMILY: an inner assertion (INNER) in a holder (HOLD: a named group, a
`{0}`, a lookahead, a nested DEFINE), itself in a DEFINE body or written
plainly, in a shell (SHELL: at the top, in a lookahead, in a lookbehind,
nested twice), with an optional call of the named group (CALL), before or
after. THE ONE STATED DIVERGENCE is declared by the CALL that makes it
(ZERO_CALL), never by an answer: a call under `{0}` in a lookbehind is no call
of that lookbehind (the owner's ruling 2026-12-02, "zero-count-accept: width"),
so pcrec's LB may be the smaller there and never the larger. Populations are
pinned exactly (K35); exit 1 on a disagreement or a moved pin.
"""
import collections
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "docs", "design", "eng_brep_measurements", "probes"))
import pcre2_ctypes as P  # noqa: E402

INNER = ["(?<=bcd)", "(?<!bcd)", "(?<=b)", "(?<=[^b])", r"\b", r"\A", "^",
         "(?<=b|cde)", r"(?<=\b)", "(?<=(?<=bcd))", "(?=(?<=bcd))",
         "(?=(?<=b))", "(?<=(?=(?<=bcd)))", "(?m:^)"]
HOLD = ["{X}", "(?<g>{X}e)", "(?<g>{X})", "(?:{X})", "(?<g>a|{X})",
        "(?(DEFINE){X})", "(?<h>(?<g>{X}))", "(?:{X}){0}", "(?={X})", "(?>{X})"]
SHELL = ["{D}x", "(?={D})x", "(?=a{D})x", "(?<=a{D})x", "(?<={D})x",
         "(?<!a{D})x", "(?<=(?<=a{D}))x", "(?<=a(?={D}))x", "(?<=a(?<={D}))x",
         "(?<=a(?:{D}))x", "(?<=(a{D}))x", "(?<=(?>a{D}))x", "(?<=a|bc{D})x",
         "(?<=a{D}|bc)x", "(?<=a(?:{D}){0})x", "(?=(?<=a{D}))x",
         "(?(DEFINE)(?<=a{D}))x", "(?(DEFINE)(?<q>a{D}))(?<=(?&q))x",
         "(?(DEFINE)(?<q>a{D}))x(?&q)", "(?(DEFINE)(?<q>a{D}))x(?<=(?=(?&q)))",
         "(?<=a{D})x()\\1", "()(?<=\\1a{D})x", "(?(DEFINE)(?<=a{D}))(?<=ab)x"]
ZERO_CALL = "(?<=(?:(?&g)){0})"
CALL = ["", "(?&g)", "(?<=(?&g))", "(?=(?<=(?&g)))", "(?=(?&g))",
        "(?<=(?=(?&g)))", ZERO_CALL, "(?(DEFINE)(?<=(?&g)))",
        "(?<=a(?(DEFINE)(?<=(?&g))))"]
PIN = "total=47180 agree=46388 refused=0 zerocall=792 bad=0"


def family():
    """(pattern, zero_call) pairs, each pattern once."""
    seen = set()
    for shell in SHELL:
        for hold in HOLD:
            for x in INNER:
                h = hold.replace("{X}", x)
                for d in ("(?(DEFINE)" + h + ")", h):
                    b = shell.replace("{D}", d)
                    for c in CALL if "(?<g>" in hold else CALL[:1]:
                        for p in (b + c, c + b):
                            if p not in seen:
                                seen.add(p)
                                yield p, c == ZERO_CALL


def pcrec_lb(pcrec, pat):
    """`rx_VALID_LB`, None on a refusal, "CRASH" on anything else."""
    r = subprocess.run([pcrec, "--features", "all", "-p", "rx", "-o", "-",
                        "--pattern", pat], capture_output=True, timeout=120)
    if r.returncode not in (0, 1):
        return "CRASH"
    m = re.search(rb"#define rx_VALID_LB (\d+)", r.stdout)
    return int(m.group(1)) if m else (None if r.returncode else "CRASH")


def pcre2_lb(pat):
    """PCRE2_INFO_MAXLOOKBEHIND, or None on a refusal."""
    try:
        return P.compile(pat).max_lookbehind()
    except P.Pcre2Error:
        return None


def main():
    pcrec = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "pcrec")
    rows = list(family())
    with ThreadPoolExecutor(int(os.environ.get("PROCS", "3"))) as ex:
        mine = list(ex.map(lambda r: pcrec_lb(pcrec, r[0]), rows))
    count = collections.Counter(total=len(rows))
    out = open(sys.argv[2], "w") if len(sys.argv) > 2 else None
    for (pat, zero), lb in zip(rows, mine):
        ref = pcre2_lb(pat)
        if lb == ref:
            k = "agree" if ref is not None else "refused"
        elif zero and isinstance(lb, int) and ref is not None and lb < ref:
            k = "zerocall"
        else:
            k = "bad"
            if count["bad"] < 20:
                print("LB\t%s\tpcrec %s, libpcre2 %s" % (pat, lb, ref))
        count[k] += 1
        if out:
            out.write("%s\t%s\t%s\t%s\n" % (k, ref, lb, pat))
    got = " ".join("%s=%d" % (k, count[k])
                   for k in ("total", "agree", "refused", "zerocall", "bad"))
    print("lb_count_check: " + got)
    if got != PIN:
        print("lb_count_check: MOVED, pinned " + PIN)
        sys.exit(1)


if __name__ == "__main__":
    main()
