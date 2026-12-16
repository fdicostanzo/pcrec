#!/usr/bin/env bash
# tests/codegen/card_plt_self.sh — the PLT SELF-CALL CARD ([CHECKERS] U3 step
# 3d-C, docs/design/checkers/checkers.md "THE CHECK"; opt-in like
# tests/code/card_inline.sh: run at 3d-C's landing and in step 4's landing
# set, never by `make test` or CI).
#
# THE QUESTION IT ANSWERS: does any call inside an artifact reach one of the
# artifact's OWN exported symbols through the PLT? Under gcc's default
# semantic interposition a call to an exported name in a `-fPIC -shared`
# object goes through the PLT and is neither inlined nor bound directly; the
# one twin rule (src/gen/entries.c, `pcrec_entry_twinned`) writes every entry
# another emitted function calls as a static twin, so the census must read 0.
#
# THE CENSUS IS OF THE BUILT OBJECT, never of the emitter's text: each cell is
# compiled `$CC -O2 -fPIC -shared`, and an EDGE is a `call`/`jmp` in
# `objdump -d` whose target is `<sym@plt>` with `sym` a symbol the same
# object defines (`nm -D --defined-only`). Population: the corpus's distinct
# (pattern, options) blocks (tests/startset/startset_lib.py) x {default,
# `-fno-long-lookaround-dfa` (the twin; the lever arm until U3 step 4c)} x
# {byte, `-e utf8`}, all under
# `--features all`; a refused compile is counted, not failed.
#
# THE NAMED FLOOR (K35, [MECH-REACH]): one witness per form the design names
# (filter, anchored, `rev-end` tie, compound, VM default rung, VM FORWARD
# rung, utf8), each of which must compile, build, carry its twin (the
# positive control that it reaches the rule) and read 0 edges. Before 3d-C
# the forms read DFA 7/8/5, tie +1, VM 4/7 (r199 entryCD): the card FAILS
# there (failing direction recorded in docs/dev/lanes/u3bc_report.md).
# A cell pcrec compiled that the C compiler then refused (`build-failed`) FAILS
# the card, named by id [r204 CHECK-2]; the `product` witness runs a
# checker-product artifact's own text (the default since U3 step 4). `--emit-main` is OUTSIDE the population
# on purpose [r204 EMITTED-1]: its `main` calls `<prefix>_search` by the
# exported name (entries.c: a program entry, never linked `-shared`, so the
# one PLT edge it would show is not a self-call that matters).
#
# Usage: card_plt_self.sh [--every N] [--jobs J] [--witnesses-only]
# Env: PCREC (build/pcrec), PCREC_HARNESS (build/pcrec-harness), CC (gcc).
# Exit 0 = every cell and witness reads 0 edges and every floor holds.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
export PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
export PCREC_HARNESS="${PCREC_HARNESS:-$(dirname "${PCREC:-$ROOT_DIR/build/pcrec}")/pcrec-harness}"
export CC="${CC:-gcc}"
export CARD_ROOT="$ROOT_DIR"
WORK="$(mktemp -d "${TMPDIR:-/var/tmp}/card_plt_self.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT
export CARD_WORK="$WORK"
exec python3 -I - "$@" <<'PY'
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT, WORK = os.environ["CARD_ROOT"], os.environ["CARD_WORK"]
sys.path.insert(0, os.path.join(ROOT, "tests", "startset"))
from startset_lib import corpus_blocks  # noqa: E402

PCREC, HARN, CC = os.environ["PCREC"], os.environ["PCREC_HARNESS"], os.environ["CC"]
ARMS = [("default", PCREC, []), ("deny", PCREC, ["-fno-long-lookaround-dfa"])]
ENCS = [("byte", []), ("utf8", ["-e", "utf8"])]
# name, extra args, pattern, a twin the artifact must define (the reach)
WITNESSES = [
    ("filter",    [],           b"abc",               "rx__match"),
    ("anchored",  [],           b"^abc",              "rx__match"),
    ("revend-tie", [],          b"(?:\\s+|x\\s*?)$",  "rx__match"),
    ("compound",  [],           b"^\\s+|\\s+$",       "rx__search"),
    ("vm-default", [],          b"a(b|c)+d",          "rx__search"),
    ("vm-forward", [],          b"a(?C14)b",          "rx__search_in"),
    ("utf8",      ["-e", "utf8"], b"abc",             "rx__match"),
    ("product",   [],           b"(?<=ab)c",          "rx__search"),
]
EDGE = re.compile(r"\b(?:call|jmp)\s+[0-9a-f]+ <([A-Za-z0-9_]+)@plt>")


def run(argv, timeout=120):
    return subprocess.run(argv, capture_output=True, timeout=timeout)


def cell(tag, binary, args, pat):
    """(status, edges, text): status ok | refused | build-failed."""
    c, so = os.path.join(WORK, tag + ".c"), os.path.join(WORK, tag + ".so")
    try:
        r = run([binary, "-p", "rx", "--features", "all"] + args + ["-o", c, "--pattern", pat])
        if r.returncode:
            return "refused", [], b""
        if run([CC, "-O2", "-fPIC", "-shared", "-w", "-o", so, c]).returncode:
            return "build-failed", [], b""   # pcrec accepted it, the compiler did not
        own = set(run(["nm", "-D", "--defined-only", so]).stdout.decode().split())
        dis = run(["objdump", "-d", so]).stdout.decode()
        edges = [m.group(1) for m in EDGE.finditer(dis) if m.group(1) in own]
        return "ok", edges, open(c, "rb").read()
    except subprocess.TimeoutExpired:
        return "timeout", [], b""
    finally:
        for f in (c, so):
            if os.path.exists(f):
                os.unlink(f)


def main(argv):
    every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 1
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 8
    fails = 0
    # the named floor
    for name, args, pat, twin in WITNESSES:
        binary = PCREC
        st, edges, text = cell("w-" + name, binary, args, pat.decode())
        reach = re.search(rb"\b%s\(" % twin.encode(), text) is not None
        good = st == "ok" and not edges and reach
        fails += not good
        print("%s: witness %-10s %-22s %s, %d edge(s)%s, twin %s %s" % (
            "PASS" if good else "FAIL", name, pat.decode(), st, len(edges),
            (" " + ",".join(sorted(set(edges)))) if edges else "", twin,
            "present" if reach else "ABSENT"))
    if "--witnesses-only" in argv:
        print("card_plt_self: %s (witnesses only)" % ("PASS" if not fails else "FAIL"))
        return 1 if fails else 0
    blocks, _ = corpus_blocks(PCREC, ROOT)
    cases = []
    for i, b in enumerate(blocks[::every]):
        for an, binary, aargs in ARMS:
            for en, eargs in ENCS:
                cases.append(("c%d-%s-%s" % (i, an, en), binary,
                              list(b["args"]) + aargs + eargs,
                              b["pattern"].decode("latin-1"), b["id"]))
    tally = {}
    offenders = []
    broken = []
    def one(k):
        tag, binary, args, pat, bid = k
        return k, cell(tag, binary, args, pat)
    with ThreadPoolExecutor(jobs) as ex:
        for k, (st, edges, _) in ex.map(one, cases):
            tally[st] = tally.get(st, 0) + 1
            if st == "build-failed":
                broken.append((k[4], k[0].split("-", 1)[1]))
            if edges:
                offenders.append((k[4], k[0].split("-", 1)[1], sorted(set(edges))))
    for bid, arm, e in offenders[:40]:
        print("FAIL: %s [%s]: PLT self-call to %s" % (bid, arm, ",".join(e)))
    # r204 CHECK-2: a cell pcrec compiled and the C compiler REFUSED is a twin
    # defect (an undeclared or duplicate `<p>__<name>`) the census cannot read
    # an edge from, so it fails the card, each named by id (a timeout is
    # tallied, not failed: the compiler's slowness is not the artifact's).
    for bid, arm in broken[:40]:
        print("FAIL: %s [%s]: compiled by pcrec, refused by %s" % (bid, arm, CC))
    ok_cells = tally.get("ok", 0)
    floor = max(1, len(cases) // 2)   # most cells compile and build (K35)
    if offenders or broken or ok_cells < floor:
        fails += 1
    print("card_plt_self: %d blocks (every %d) x %d arms: %s; %d cell(s) with a PLT "
          "self-call; floor %d built cells" % (len(blocks[::every]), every,
          len(ARMS) * len(ENCS), " ".join("%s=%d" % kv for kv in sorted(tally.items())),
          len(offenders), floor))
    print("card_plt_self: %s" % ("PASS" if not fails else "FAIL"))
    return 1 if fails else 0


sys.exit(main(sys.argv[1:]))
PY
