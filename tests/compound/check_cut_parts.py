#!/usr/bin/env python3
"""tests/compound/check_cut_parts.py -- [K263] a possessive or atomic item
whose body can never match, alone and inside other constructs: every compile
is answered (no internal error), and every artifact answers as libpcre2 does
from every start, groups included.

  check_cut_parts.py PCREC WORKDIR [--jobs N] [--every K] [--list-refused]

THE DEFECT IT GUARDS: the split compound's part `q` is the pattern with its
floor anchors killed (src/opt/derive.c). A cut the whole pattern loses as a
proved no-op must be lost by `q` as well, or `q` needs an engine its pattern
does not, which is an internal error.

THE POPULATION is the product BODIES x CUTS x CONTEXTS in both encodings,
under four option sets; `--every K` keeps every K-th pattern, and ALWAYS. A body can
never match anywhere (an anchor after a byte, `\\b` between word bytes,
`(?!)`, contradictory looks), only past the floor (`^c`), or in one branch.
Identical artifacts of a pattern are built and run once.

Expectations are libpcre2's, asked live by cut_parts.c. A pattern libpcre2
refuses is skipped; a refusal by pcrec that is no internal error is allowed
only under --engine=dfa (the VM or captures are needed) or as a "requires module"/lookbehind capability
refusal that the default option set gives too. Floors (K35), per kept
pattern: artifacts that ship a compound while the pattern spells a cut, and
cells that match. `--list-refused` prints the patterns refused with an
internal error, `encoding<TAB>pattern` one a line, and runs nothing: against
a compiler that has the defect it is the source of the .rxt rows
(tests/assertions/never_item.gen.py)."""
import concurrent.futures as cf
import collections
import hashlib
import itertools
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CC = os.environ.get("CC", "gcc")

BODIES = [r"c\G", r"c^", r"c\A", r"c^d", r"^c", r"\Gc", r"c^|\Gb", r"^a|^b",
          r"c\G|d", r"c(?!)", r"c\bd", r"c(?<=d)", r"c(?<!c)", r"c(?=d)b",
          r"(?:c\G){2}", r"\xe9^"]
CUTS = ["(?:%s)?+", "(?:%s)*+", "(?:%s){0,2}+", "(?:%s)++", "(?:%s){2}+",
        "(?>(?:%s)?)", "(?>(?:%s)*)", "(?>(?:%s)??)", "(?>%s)",
        "(?>(?>(?:%s)?))", "(?:(?:%s)?+)?+", "(%s)?+", "(?>(%s)?)", "(?:%s)?"]
CONTEXTS = ["%s", "a%s", "%sa", "^a|%s", "%s|a$", "(%s)a", "(?:a%s)+",
            "(?=%s)a", "(?!a%sb)a", "(?<=a)%sb", "(a%s)(?1)", "(?:a%s|b)*$",
            "a*%s$", "(?(DEFINE)(?<g>%s))a(?&g)"]
# in every sample: K263's five spellings; a body pruned to never, under `++`
# and under an atomic group; and a capture inside the cut, which only the
# --no-captures arm sees refused (with captures such a pattern takes the VM)
ALWAYS = [r"(?:c\G)?+", r"(?:c^)?+", r"(?:c\G)*+", r"a(?:c^)?+", r"(?>(?:c\G)?)",
          r"(?:c^|\Gb)++", r"(?>(?:c^|\Gb)+)", r"(c\G)?+", r"(?>(c\G)?)"]
OPTIONS = [[], ["--engine=dfa"], ["--engine=vm"], ["--no-captures"]]


def population():
    for ctx, cut, body in itertools.product(CONTEXTS, CUTS, BODIES):
        yield ctx.replace("%s", cut.replace("%s", body))


def subjects(utf):
    alpha = [b"a", b"b", b"c", b"d", "\u00e9".encode() if utf else b"\xe9"]
    out = [b""]
    for n in (1, 2, 3):
        out += [b"".join(t) for t in itertools.product(alpha, repeat=n)]
    rnd = random.Random(263)
    out += [b"".join(rnd.choice(alpha) for _ in range(rnd.randint(4, 9)))
            for _ in range(60)]
    return b"".join(s.hex().encode() + b"\n" for s in out)


SUBJECTS = {u: subjects(u) for u in (False, True)}


def compile_one(pcrec, pat, utf, opts, out):
    cmd = [pcrec, "-p", "rx", "--features", "all", "-o", out]
    cmd += (["-e", "utf8"] if utf else []) + opts + ["--pattern", pat]
    r = subprocess.run(cmd, capture_output=True, timeout=60)
    return r.returncode, r.stderr.decode("utf-8", "replace").strip()


def run_pattern(job):
    pcrec, wd, idx, pat, utf, only_list = job
    res = {"fail": [], "refused": 0, "arts": 0, "compound": 0, "cells": 0,
           "matches": 0, "internal": False, "skip": False}
    where = "%s [%s" % (pat, "utf8" if utf else "byte")
    seen, base_err = set(), None
    for k, opts in enumerate(OPTIONS):
        d = os.path.join(wd, "p%d_%d_%d" % (idx, utf, k))
        os.makedirs(d, exist_ok=True)
        art = os.path.join(d, "rx.c")
        rc, err = compile_one(pcrec, pat, utf, opts, art)
        tag = "%s %s]" % (where, " ".join(opts) or "default")
        if k == 0:
            base_err = err if rc else None
        if rc:
            if "internal error" in err or rc < 0:
                res["internal"] = True
                res["fail"].append("%s: rc %d %s" % (tag, rc, err[:200]))
            elif opts == ["--engine=dfa"] or \
                    (base_err and ("requires module" in err or "lookbehind" in err)):
                res["refused"] += 1
            else:
                res["fail"].append("%s: refused: %s" % (tag, err[:200]))
            continue
        if only_list:
            continue
        text = open(art, "rb").read()
        h = hashlib.sha256(text).digest()
        if h in seen:
            continue
        seen.add(h)
        exe = os.path.join(d, "t")
        b = subprocess.run([CC, "-O0", "-w", "-std=gnu11", "-DUTF=%d" % utf, "-I", d,
                            "-o", exe, os.path.join(HERE, "cut_parts.c")] +
                           os.environ.get("PCRE2_CFLAGS", "").split() +
                           (os.environ.get("PCRE2_LIBS") or "-lpcre2-8").split(),
                           capture_output=True, timeout=120)
        if b.returncode:
            res["fail"].append("%s: build: %s" % (tag, b.stderr.decode()[:300]))
            continue
        o = subprocess.run([exe, pat.encode().hex()], input=SUBJECTS[utf],
                           capture_output=True, timeout=60)
        if o.returncode == 2:
            res["skip"] = True
            return res
        os.truncate(exe, 0)     # about 1 MB each, thousands of them
        line = o.stdout.decode().strip()
        kv = dict(x.split("=", 1) for x in line.split(" FIRST:")[0].split())
        if o.returncode or kv.get("diff") != "0":
            res["fail"].append("%s: rc %d %s" % (tag, o.returncode, line[:400]))
            continue
        res["arts"] += 1
        res["compound"] += b'_COMPOUND "split"' in text and ("(?>" in pat or "+" in pat)
        res["cells"] += int(kv["cells"])
        res["matches"] += int(kv["matches"])
    return res


def main():
    pcrec, wd = sys.argv[1:3]
    def opt(name, default):
        return int(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default
    every, only_list = opt("--every", 1), "--list-refused" in sys.argv
    pats = list(dict.fromkeys(ALWAYS + list(population())[::every]))
    jobs = [(pcrec, wd, i, p, u, only_list) for i, p in enumerate(pats)
            for u in (False, True)]
    tot, fails, skipped = collections.Counter(), [], 0
    with cf.ThreadPoolExecutor(opt("--jobs", 4)) as ex:
        for job, r in zip(jobs, ex.map(run_pattern, jobs)):
            if only_list:
                if r["internal"]:
                    print("%s\t%s" % ("utf8" if job[4] else "byte", job[3]))
                continue
            skipped += r["skip"]
            fails += r["fail"]
            tot.update({k: r[k] for k in ("refused", "arts", "compound", "cells", "matches")})
    if only_list:
        return 0
    n = len(jobs) - skipped
    for f in fails[:30]:
        print("FAIL: check_cut_parts: " + f)
    if tot["compound"] * 20 < n:
        fails.append("floor")
        print("FAIL: check_cut_parts: %d compounds with a cut spelled over %d patterns, "
              "below 1 in 20 (K35)" % (tot["compound"], n))
    if tot["matches"] < 50 * n:
        fails.append("floor")
        print("FAIL: check_cut_parts: %d matching cells over %d patterns (K35)"
              % (tot["matches"], n))
    print("%s: check_cut_parts: %d patterns (%d skipped, libpcre2 refuses), %d artifacts "
          "(%d compounds with a cut spelled), %d refusals, %d cells, %d matches; %d failures"
          % ("FAIL" if fails else "PASS", n, skipped, tot["arts"], tot["compound"],
             tot["refused"], tot["cells"], tot["matches"], len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
