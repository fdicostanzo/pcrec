#!/usr/bin/env python3
"""tests/lookaround/lever_mover_check.py -- U3 3d-B's C-B3 and C-B4 as a
committed, re-runnable check (docs/design/checkers/checkers.md 3d-B BUILD PLAN; review
r208 CHECK-1 ruling "C-B3/C-B4 committed as checks"). Opt-in, a queue job; not
`make test` (it compiles the whole corpus twice).

WHAT IT ANSWERS. Between a REFERENCE harness binary (`--base`, the tree before
the change) and the CHANGED one (`--bin`), both at the default, where the
checker product hosts a lookaround (docs/spec/tuning.md §2.32 row 2; the
test-only lever `--harness=product` until [CHECKERS] U3 step 4c: a `--base`
older than step 4a needs that lever, so compare such a base by hand), which artifacts'
SELECTION STAMPS move? The stamps read are the ones a widened predicate can
move on its own axis (r208's lesson: a NEXT-only list missed the scan edge):
RX_ENGINE, RX_DFA_PREFILTER, RX_DFA_SCAN_EDGE, RX_VM_PREFILTER, RX_REQ_HANDOFF.
One `MOVE\\t<pattern>\\t<stamp>\\t<base>\\t<bin>` row per moved stamp; a
pattern one side refuses reads `REFUSED` for every stamp on that side.

  C-B3 (THE MOVER LIST): the set of MOVE rows EQUALS the declared list
  (`--expect`, the same row format; `#` comments). A row outside it or a
  listed row that does not occur is red. The declared list is reviewed, not
  derived by this script: each row was classified by hand against the census
  C-1 (`docs/dev/lanes/u3bdplan_evidence/out/census_movers.tsv`) and the lane
  evidence that names it.
  C-B4 (NO `vm` ARTIFACT MOVES): any MOVE row whose pattern has engine `vm`
  on either side is red, declared or not (the scope column, RS-2).

POPULATION. Every distinct `.rxt` pattern (`scripts/emit_sweep.py`'s corpus
enumeration, `--features all`, byte encoding: C-1's arm). Counted; empty is
red (K35).

CONTROLS (red on the defect). C-B3: a build with WINDOW_RESEED's fact set
emptied (plant S4489's edit) moves 30 primed movers' RX_DFA_PREFILTER from
`handoff` to `offset-set`/`run-pinned`, rows not in the list. C-B4: a build
whose hybrid is lowered from the product NFA with C-B1's assertion deleted
(S4481's plant less the assertion) moves `vm` artifacts.

OUTPUT. The MOVE rows (sorted), `UNEXPECTED`/`MISSING`/`VM-MOVE` rows, then
`== lever_mover_check DONE patterns=N moves=M unexpected=U missing=X vm=V`.
Exit 0 iff U == X == V == 0 and N > 0. `--write-expect FILE` writes the
observed rows (for the reviewer to classify, never to adopt unread).

3d-B's list: lever_movers_3db.tsv (189 rows, 161 patterns; its header
classifies them).

usage: python3 -I tests/lookaround/lever_mover_check.py --base BIN --bin BIN
           --expect FILE [--tree TREE] [--jobs N] [--write-expect FILE]
"""
import argparse
import concurrent.futures as cf
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(TREE, "scripts"))
sys.path.insert(0, os.path.join(TREE, "tests", "lib"))
import pcrec_tmproot  # noqa: E402,F401  (roots tempfile + TMPDIR under the temp root, never /tmp)
import emit_sweep  # noqa: E402  (the corpus enumeration, shared on purpose)

STAMPS = ("RX_ENGINE", "RX_DFA_PREFILTER", "RX_DFA_SCAN_EDGE", "RX_VM_PREFILTER",
          "RX_REQ_HANDOFF")
DEF = re.compile(rb'^#define (RX_[A-Z_]+) "([^"]*)"', re.M)


def stamps_of(binp, pattern, timeout):
    with tempfile.TemporaryDirectory(prefix="lever_mover.") as d:
        out = os.path.join(d, "a.c")
        argv = [binp, "-p", "rx", "--features", "all",
                "-o", out, "--pattern", pattern]
        try:
            p = subprocess.run(argv, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=timeout)
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        if p.returncode != 0:
            return None
        with open(out, "rb") as fh:
            text = fh.read()
    got = {k.decode(): v.decode() for k, v in DEF.findall(text)}
    return {s: got.get(s, "-") for s in STAMPS}


def read_rows(path):
    rows = set()
    with open(path, encoding="utf-8", errors="surrogateescape") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line and not line.startswith("#"):
                rows.add(line)
    return rows


def esc(p):
    return emit_sweep.encode_escape(p)   # the corpus enumeration yields bytes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--bin", required=True)
    ap.add_argument("--expect")
    ap.add_argument("--write-expect")
    ap.add_argument("--tree", default=TREE)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--timeout", type=float, default=60.0)
    a = ap.parse_args()
    if not a.expect and not a.write_expect:
        ap.error("--expect or --write-expect")

    pats = sorted({r[2] for r in emit_sweep.enumerate_corpus(a.bin, a.tree, a.timeout)})
    if not pats:
        print("== lever_mover_check EMPTY population (K35)", flush=True)
        return 2
    moves, vm, timeouts = set(), set(), 0
    with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        fb = {p: ex.submit(stamps_of, a.base, p, a.timeout) for p in pats}
        fn = {p: ex.submit(stamps_of, a.bin, p, a.timeout) for p in pats}
        for p in pats:
            sb, sn = fb[p].result(), fn[p].result()
            if sb == "TIMEOUT" or sn == "TIMEOUT":
                timeouts += 1
                print(f"TIMEOUT\t{esc(p)}", flush=True)
                continue
            if sb is None and sn is None:
                continue
            for s in STAMPS:
                vb = sb[s] if sb else "REFUSED"
                vn = sn[s] if sn else "REFUSED"
                if vb == vn:
                    continue
                row = f"{esc(p)}\t{s}\t{vb}\t{vn}"
                moves.add(row)
                if (sb and sb["RX_ENGINE"] == "vm") or (sn and sn["RX_ENGINE"] == "vm"):
                    vm.add(row)
    for r in sorted(moves):
        print("MOVE\t" + r)
    if a.write_expect:
        with open(a.write_expect, "w", encoding="utf-8", errors="surrogateescape") as fh:
            fh.write("# lever_mover_check.py rows: pattern, stamp, base, bin (UNREVIEWED)\n")
            for r in sorted(moves):
                fh.write(r + "\n")
    unexpected = missing = set()
    if a.expect:
        want = read_rows(a.expect)
        unexpected, missing = moves - want, want - moves
    for r in sorted(unexpected):
        print("UNEXPECTED\t" + r)
    for r in sorted(missing):
        print("MISSING\t" + r)
    for r in sorted(vm):
        print("VM-MOVE\t" + r)
    print(f"== lever_mover_check DONE patterns={len(pats)} moves={len(moves)} "
          f"unexpected={len(unexpected)} missing={len(missing)} vm={len(vm)} "
          f"timeout={timeouts}", flush=True)
    bad = unexpected or missing or vm or timeouts or not a.expect
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
