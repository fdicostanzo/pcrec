#!/usr/bin/env python3
"""tests/lookaround/lb_count_check.py -- K168: `rx_VALID_LB` against libpcre2's
PCRE2_INFO_MAXLOOKBEHIND over a generated family (match_api.md §9.4¶2). Opt-in
(about a minute at PROCS=3).

    [PROCS=3] python3 tests/lookaround/lb_count_check.py [PCREC [OUT.tsv]]

pcrec counts every lookbehind as written; libpcre2 skips one in a DEFINE body
inside another lookbehind (U26, a PCRE2 bug). So pcrec's LB is never BELOW
libpcre2's, and each pattern where they differ is of that class BY A RULE ON
THE PATTERN (`u26_class`), never by a list, and pcrec's figure equals
libpcre2's own for the same pattern with `(?(DEFINE)` written `(?=|` (the same
text, counted and never skipped): a larger count alone is not enough. A fixed
libpcre2 release turns `u26` into `agree` and moves the pin.

THE FAMILY: an inner assertion (INNER) in a holder (HOLD: a named group, a
`{0}`, a lookahead, a nested DEFINE), itself in a DEFINE body or written
plainly, in a shell (SHELL: at the top, in a lookahead, in a lookbehind,
nested twice), with an optional call of the named group (CALL), before or
after. Populations are pinned exactly (K35); exit 1 on any other difference
or a moved pin.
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
PIN = "total=47180 agree=43063 refused=0 u26=4117 bad=0"


def family():
    """The patterns, each once, in a fixed order."""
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
                                yield p


def u26_class(pat):
    """Is some lookbehind written in a DEFINE body that is part of another
    lookbehind's text, with no lookahead between that DEFINE and it?"""
    stack = []
    for m in re.finditer(r"\\.|\[\^?\]?(?:\\.|[^\]\\])*\]|\(\?\(DEFINE\)"
                         r"|\(\?<[=!]|\(\?[=!]|\(|\)", pat):
        t = m.group()
        if t == ")":
            stack.pop()
            continue
        if not t.startswith("("):
            continue
        kind = ("define" if t == "(?(DEFINE)" else
                "behind" if t.startswith("(?<") and len(t) == 4 else
                "ahead" if len(t) == 3 else "other")
        if kind == "behind":
            for i, k in enumerate(stack):
                if k != "define":
                    continue
                outer = [o for o in stack[:i] if o in ("behind", "ahead")]
                if outer and outer[-1] == "behind":
                    return True
        stack.append(kind)
    return False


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
        mine = list(ex.map(lambda p: pcrec_lb(pcrec, p), rows))
    count = collections.Counter(total=len(rows))
    out = open(sys.argv[2], "w") if len(sys.argv) > 2 else None
    for pat, lb in zip(rows, mine):
        ref = pcre2_lb(pat)
        if lb == ref:
            k = "agree" if ref is not None else "refused"
        elif (isinstance(lb, int) and ref is not None and lb > ref
              and u26_class(pat)
              and lb == pcre2_lb(pat.replace("(?(DEFINE)", "(?=|"))):
            k = "u26"
        else:
            k = "bad"
            if count["bad"] < 20:
                print("LB\t%s\tpcrec %s, libpcre2 %s" % (pat, lb, ref))
        count[k] += 1
        if out:
            out.write("%s\t%s\t%s\t%s\n" % (k, ref, lb, pat))
    got = " ".join("%s=%d" % (k, count[k])
                   for k in ("total", "agree", "refused", "u26", "bad"))
    print("lb_count_check: " + got)
    if got != PIN:
        print("lb_count_check: MOVED, pinned " + PIN)
        sys.exit(1)


if __name__ == "__main__":
    main()
