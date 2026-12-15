#!/usr/bin/env python3
"""tests/codegen/group_offsets_check.py -- [ENG-TDFA] U3: the C `group_offsets`
fact (src/facts/groups.c, listed by `--emit-facts`) against the COMMITTED
manifest the fact's model produced (docs/design/dfa_engine/fixcap_design.md
sections 2.3, 4.5; docs/design/dfa_engine/dfa_captures/).

THE ORACLE SHARES NO SOURCE WITH THE C WALK: the manifest is the output of
`fixcap_fact.py`, a model over the capspike parser's AST, oracle-checked
against libpcre2 (0 mismatches at its commit), plus its hand table. A
disagreement is resolved by NAMING it here (NAMED below, each with why the
C value is the one the design's text gives), never by regenerating the
manifest from the C fact (learnings section 3).

ARMS, each compiled at its own options, `--features all`:
  census   fixcap_census_out.tsv: every walked or hand row (admit/decline),
           at the row's own encoding and flags (`-e utf8`, `-i`).
  gate     fixcap_gatearm_out.tsv: the census's option-bearing rows re-walked
           at the identity gate's options (byte, no flags); its `unread`
           rows (no model verdict at byte) are counted and skipped.
  selftest fixcap_selftest.tsv: the design's worked examples, canonical.
  witness  fixcap_witness.tsv: one per `tracked` reason; the group must list
           `tracked(<reason>)`, never the row's `naive` value.
Each arm's population is COUNTED and held to the row count of its file
(minus its counted skips), so an arm that silently stops reading rows fails
(K35).

Exit 0 and `group-offsets: OK ...` lines, or 1 with one `FAIL:` line per
disagreement. Usage: group_offsets_check.py PCREC [ROOT] [-j N]
"""
import csv
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

csv.field_size_limit(1 << 24)

# Disagreements NAMED (fixcap_design.md 4.5: "each disagreement is named").
# key: (arm, pattern_esc, enc, flags) -> (manifest value, C value, why).
# A named row must disagree EXACTLY as recorded; any other value fails.
_OCT = ("THE MANIFEST'S HAND ROW IS WRONG: PCRE2 reads `\\\\NN` as a back"
        "reference only when NN groups PRECEDE it, so a leading `\\10`/`\\12`"
        " is the octal byte 0x08/0x0A. libpcre2 10.46 (tests/lib/p2probe.c) at"
        " byte: `^\\10(a)..(j)$` on 08 'abcdefghij' gives g1 1..2 ... g10"
        " 10..11, exactly the C fact's S-fixed offsets; no group is read.")


def _oct(n):
    gs = [chr(ord("a") + i) for i in range(n)]
    tail = "".join("(%s)" % g for g in gs)
    out = {}
    for pe in ("^\\\\%d%s$" % (n, tail), "\\\\%d%s" % (n, tail)):
        e = ",".join("E-%d..E-%d" % (n - i, n - i - 1) for i in range(n - 1)) + ",var:read"
        c = ",".join("S+%d..S+%d" % (i + 1, i + 2) for i in range(n))
        out[("census", pe, "", "")] = (e, c, _OCT)
    return out


NAMED = {}
NAMED.update(_oct(10))
NAMED.update(_oct(12))
del NAMED[("census", "\\\\12(a)(b)(c)(d)(e)(f)(g)(h)(i)(j)(k)(l)", "", "")]

# Rows pcrec REFUSES, named: the manifest's model has no refusal tier.
# key: (arm, pattern_esc) -> why. Each must still be refused.
_BYTE_NAME = ("a non-ASCII group name at BYTE: libpcre2 refuses it too (names"
              " are ASCII word characters without PCRE2_UTF); the gate arm's"
              " model walked it anyway")
REFUSED = {
    ("gate", "(?<_\\xc3\\xa9>a)(?&_\\xc3\\xa9)"): _BYTE_NAME,
    ("gate", "(?<a\\xd9\\xa3>a)"): _BYTE_NAME,
    ("gate", "(?J)(?<\\xc3\\xa9>a)|(?<\\xc3\\xa9>b)"): _BYTE_NAME,
    ("gate", "(?<" + "\\xc3\\xa9" * 64 + ">a)"): _BYTE_NAME,
    ("witness", "a(*ACCEPT)(b)"): ("the `verb` reason has no producer in pcrec:"
                                   " (*ACCEPT) requires module 'verbs' (design 2.1)"),
}


def dec(s):
    return s.encode("latin-1").decode("unicode_escape").encode("latin-1")


def c_to_manifest(cell):
    """`g1=S+3..S+6;g2=dead;g3=tracked(width)` -> the manifest's spelling
    `S+3..S+6,dead,var:width`; `none` -> ''."""
    if cell == "none":
        return ""
    out = []
    for item in cell.split(";"):
        v = item.split("=", 1)[1]
        if v.startswith("tracked(") and v.endswith(")"):
            v = "var:" + v[len("tracked("):-1]
        out.append(v)
    return ",".join(out)


def listing(pcrec, pat, enc, flags):
    a = [pcrec, "--features", "all", "--emit-facts"]
    if "i" in flags:
        a.append("-i")
    if enc in ("utf8", "utf-8"):
        a += ["-e", "utf8"]
    a += ["--pattern", pat]
    r = subprocess.run(a, capture_output=True, timeout=120)
    if r.returncode != 0:
        return None, r.stderr.decode("utf8", "replace").strip().split("\n")[0]
    for line in r.stdout.decode("utf8", "replace").split("\n"):
        f = line.split("\t")
        if len(f) >= 7 and f[1] == "group_offsets":
            return f[6], ""
    return None, "no group_offsets row"


def rows(path):
    with open(path, newline="") as fh:
        lines = [l for l in fh if not l.startswith("#")]
    return list(csv.DictReader(lines, delimiter="\t", quoting=csv.QUOTE_NONE))


def main():
    args = [a for a in sys.argv[1:]]
    jobs = 8
    if "-j" in args:
        i = args.index("-j")
        jobs = int(args[i + 1])
        del args[i:i + 2]
    pcrec = args[0]
    root = args[1] if len(args) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    d = os.path.join(root, "docs/design/dfa_engine/dfa_captures")
    fails = []
    work = []   # (arm, key, pattern, enc, flags, expect, kind)

    census = rows(os.path.join(d, "fixcap_census_out.tsv"))
    n_census = 0
    for r in census:
        if r["verdict"] not in ("admit", "decline"):
            continue
        n_census += 1
        work.append(("census", r["pattern_esc"], r["enc"], r["flags"], r["groups"], "eq"))
    gate = rows(os.path.join(d, "fixcap_gatearm_out.tsv"))
    n_gate = n_unread = 0
    for r in gate:
        if r["verdict"] == "unread":
            n_unread += 1
            continue
        n_gate += 1
        work.append(("gate", r["pattern_esc"], "", "", r["groups"], "eq"))
    self_rows = rows(os.path.join(d, "fixcap_selftest.tsv"))
    for r in self_rows:
        work.append(("selftest", r["pattern_esc"], r["enc"], r["flags"], r["expect"], "eq"))
    wit = rows(os.path.join(d, "fixcap_witness.tsv"))
    for r in wit:
        work.append(("witness", r["pattern_esc"], r["enc"], r["flags"],
                     "var:" + r["reason"] + "|" + r["naive"], "reason"))

    if not (n_census and n_gate and self_rows and wit):
        print("FAIL: group-offsets: an arm is EMPTY (census %d gate %d selftest %d witness %d)"
              % (n_census, n_gate, len(self_rows), len(wit)))
        return 1

    def one(w):
        arm, pe, enc, fl, expect, kind = w
        got, err = listing(pcrec, dec(pe), enc, fl)
        return w, got, err

    counts = {}
    named = 0
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        for w, got, err in ex.map(one, work):
            arm, pe, enc, fl, expect, kind = w
            counts[arm] = counts.get(arm, 0) + 1
            if got is None:
                if (arm, pe) in REFUSED:
                    named += 1
                    continue
                fails.append("FAIL: group-offsets %s: %s [enc=%s flags=%s] did not list: %s"
                             % (arm, pe, enc, fl, err))
                continue
            if (arm, pe) in REFUSED:
                fails.append("FAIL: group-offsets %s: %s is named REFUSED but listed %s" % (arm, pe, got))
                continue
            m = c_to_manifest(got)
            if kind == "eq":
                if m != expect:
                    if NAMED.get((arm, pe, enc, fl), (None, None))[:2] == (expect, m):
                        named += 1
                        continue
                    fails.append("FAIL: group-offsets %s: %s [enc=%s flags=%s] manifest %s, C %s"
                                 % (arm, pe, enc, fl, expect, got))
            else:
                want, naive = expect.split("|", 1)
                if want not in m.split(",") or m == naive:
                    fails.append("FAIL: group-offsets witness: %s lists %s, want a group %s (naive %s)"
                                 % (pe, got, want, naive))
    want_counts = {"census": n_census, "gate": n_gate, "selftest": len(self_rows), "witness": len(wit)}
    for arm, n in want_counts.items():
        if counts.get(arm, 0) != n:
            fails.append("FAIL: group-offsets %s: compared %d rows of %d" % (arm, counts.get(arm, 0), n))
    for f in fails:
        print(f)
    print("group-offsets: census %d, gate %d (unread %d skipped), selftest %d, witness %d; named %d; failures %d"
          % (n_census, n_gate, n_unread, len(self_rows), len(wit), named, len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
