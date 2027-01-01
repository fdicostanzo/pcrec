#!/usr/bin/env python3
"""mkjobs.py TOOLS_SHA: writes R-69's three queue jobs beside this file from ONE text of the shared part (lane r69job), so the pins
and checks cannot drift between them. Run once per tools commit; the jobs are committed with the TOOLS_SHA they name.
  104-kit-r69build.job      NOT TIMED: builds everything the timing reads (main's ruling: all building before 20:00), the manifest
  105-kit-r69pre.job        NOT TIMED: unit P, the compile-only pre-runs, on the build's artifacts
  111-kit-r69time-gcc.job   THE TIMING (unit T): verifies the build's manifest, then only measures; not before 2027-01-02T01:30"""
import os, sys

TOOLS = sys.argv[1]
H = os.path.dirname(os.path.abspath(__file__))

PINS = r'''set -u
M=/home/pcrec/projects/pcrec
B=/var/tmp/pcrec-pcrec/scratch/r69time/build-2e68a0b40   # the BUILD job's output: the fixed path the other two read
RUN=/var/tmp/pcrec-pcrec/scratch/r69time/run-2e68a0b40   # the TIMED job's own output (times.out, verdict.txt)
CC=gcc CPU=6 J=12   # J: the build and pre jobs' parallelism, 12 cores at most (main, 2027-01-01); the timing uses one core
N_SHA=2e68a0b40c663c46a77ba02384b51b9dadfe6788      # lane/memfn-r69: the FROZEN TEXT (r69build's report commit; bytes final since 2449bb2f3)
O_SHA=c51bc6c0a27ca7f7475dbbbbcab5635d9067b8d2      # git merge-base 2e68a0b40 origin/main (2027-01-01): main without the branch
FREEZE_SHA=70acd1364f6b67567a57aa902c821b8195692682 # N_SHA + lane/memfn-r69list merged (the draw e3927fb12, the rule 025c384f8); no code moved
TOOLS_SHA=@TOOLS@ # lane/memfn-r69job: r69run.sh, r69time_prep.py, jumps69.py, c67losers.tsv
U2T_SHA=6ca3c31b9592bc85ed631db3aa9f740842a88394    # lane/u2time-x86: u2time_bundle.py (blob 782e6176f1fd), u2time_lib.py, u2time_drv.c
RULE_H=5ccb72b272c0521636a7c3188c1f783c5029cc0262d70de354b49be3c42ca4e4   # docs/dev/lanes/r69time_rule.md at FREEZE_SHA
LIST_H=93ad66e12b32d460eda4f015299bd605af34c22d070034bdfc73ff6771536445   # docs/dev/lanes/r69list_evidence/fresh69.tsv at FREEZE_SHA
PTIME_BLOB=da34d0b9bb36d1a182e53fd791a1dfb49930a327                       # tests/memfn/timing/r67time_ptime.py at FREEZE_SHA (R-67's timer)
NOT_BEFORE=2027-01-02T01:30
E=docs/dev/lanes
if command -v sha256sum >/dev/null 2>&1; then S256=(sha256sum); else S256=(shasum -a 256); fi
s256() { "${S256[@]}" | cut -d' ' -f1; }
gs() { git -C "$M" show "$1:$2"; }
checks() {   # the commits are there, the pins hold, the tools are the pinned blobs, the box has what the run needs
  local c t
  for c in $N_SHA $O_SHA $FREEZE_SHA $TOOLS_SHA $U2T_SHA; do
    git -C "$M" cat-file -e "$c^{commit}" 2>/dev/null || { echo "no commit $c in $M: git -C $M fetch origin first" >&2; return 1; }; done
  git -C "$M" merge-base --is-ancestor $O_SHA $N_SHA || { echo "O_SHA is not an ancestor of N_SHA" >&2; return 1; }
  git -C "$M" merge-base --is-ancestor $N_SHA $FREEZE_SHA || { echo "N_SHA is not an ancestor of FREEZE_SHA" >&2; return 1; }
  git -C "$M" diff --quiet $N_SHA $FREEZE_SHA -- src cli lib memfn include shared analyze Makefile || { echo "code moved between N_SHA and FREEZE_SHA" >&2; return 1; }
  [ "$(gs $FREEZE_SHA $E/r69time_rule.md | s256)" = $RULE_H ] || { echo "the rule's sha256 is not the pinned one" >&2; return 1; }
  gs $FREEZE_SHA $E/r69time_rule.md | head -1 | grep -q 'FROZEN before any pattern' || { echo "the rule's first line does not say FROZEN" >&2; return 1; }
  [ "$(gs $FREEZE_SHA $E/r69list_evidence/fresh69.tsv | s256)" = $LIST_H ] || { echo "fresh69.tsv's sha256 is not the pinned one" >&2; return 1; }
  [ "$(git -C "$M" rev-parse $FREEZE_SHA:tests/memfn/timing/r67time_ptime.py)" = $PTIME_BLOB ] || { echo "r67time_ptime.py's blob differs" >&2; return 1; }
  [ "$(git -C "$M" rev-parse $U2T_SHA:tests/memfn/timing/u2time_bundle.py | cut -c1-12)" = 782e6176f1fd ] || { echo "u2time_bundle.py's blob is not 782e6176f1fd" >&2; return 1; }
  for t in $CC clang objdump python3 make git; do command -v $t >/dev/null 2>&1 || { echo "no $t on this box" >&2; return 1; }; done
  if [ "$(uname -s)" = Linux ]; then
    command -v taskset >/dev/null 2>&1 || { echo "no taskset" >&2; return 1; }
    $CC --version | head -1 | grep -q ' 15\.2' || { echo "gcc is not 15.2: $($CC --version | head -1)" >&2; return 1; }
  fi
  return 0
}
verify() {   # main's ruling: the build's artifacts, each against the build's manifest; LOUD on the first missing or different file
  local n h nso nrow bad
  [ -f "$B/build.done" ] || { echo "VERIFY FAILED: no $B/build.done (104-kit-r69build has not finished)"; return 1; }
  read -r _ n _ h _ nso _ nrow _ < "$B/build.done"
  [ "$(s256 < "$B/artifacts.sha256")" = "$h" ] || { echo "VERIFY FAILED: $B/artifacts.sha256 is not the one build.done names ($h)"; return 1; }
  [ "$(wc -l < "$B/artifacts.sha256" | tr -d ' ')" = "$n" ] || { echo "VERIFY FAILED: artifacts.sha256 does not hold $n lines"; return 1; }
  grep -q " N=$N_SHA O=$O_SHA\$" "$B/build.done" || { echo "VERIFY FAILED: build.done names other commits: $(cat "$B/build.done")"; return 1; }
  [ "$nso" = $((nrow * 12)) ] && [ "$(grep -c '  so/.*\.so$' "$B/artifacts.sha256")" = "$nso" ] || { echo "VERIFY FAILED: the objects are not 3 arms x 4 placements x $nrow rows"; return 1; }
  bad=$(cd "$B" && "${S256[@]}" -c artifacts.sha256 2>&1 | grep -v -e ': OK$' -e 'WARNING' | head -3 | tr '\n' ';')
  [ -z "$bad" ] || { echo "VERIFY FAILED: $bad"; return 1; }
  [ "$(s256 < "$B/in/r69time_rule.md")" = $RULE_H ] && [ "$(s256 < "$B/in/fresh69.tsv")" = $LIST_H ] || { echo "VERIFY FAILED: the rule or the list in $B/in is not the pinned one"; return 1; }
  [ "$(gs $FREEZE_SHA $E/r69list_evidence/verdict69.py | s256)" = "$(s256 < "$B/in/verdict69.py")" ] || { echo "VERIFY FAILED: $B/in/verdict69.py is not the frozen reader"; return 1; }
  [ "$(gs $TOOLS_SHA $E/r69job_evidence/r69run.sh | s256)" = "$(s256 < "$B/tools/r69run.sh")" ] || { echo "VERIFY FAILED: $B/tools/r69run.sh is not TOOLS_SHA's"; return 1; }
  echo "r69 verify COMPLETE files $n objects $nso rows $nrow artifacts.sha256 $h"
}
'''

BUILD = r'''#!/usr/bin/env bash
# 104-kit-r69build: NOT TIMED. R-69 (walk_bound.md rev 3 §12, units P and T; docs/dev/lanes/r69time_rule.md, FROZEN): builds EVERYTHING
# the timing reads, by main's ruling (2027-01-01, BINDING): all building in a separate non-timing job that main runs on Linux BEFORE
# 20:00; the timed job (111-kit-r69time-gcc) then only measures, reading these artifacts from the fixed path B below and checking
# each against the manifest this job writes. Lane r69job wrote it; derived from R-67's tests/memfn/timing/r67time_job.sh (its steps,
# in r69run.sh, unchanged except texts69 for texts3) in R-71's literal shape (r444 TIMING-3: boxqueue runs a COPY, so NOTHING comes
# from $0's place or the environment; every pin is a literal, every input is read from git at its pin and checked).
# Steps (r69run.sh): inputs; build: O twice (O, O2: the null), O's -DPCREC_CAND_TRACE build (the made texts' COVERSET) and N, each
#   `make all` in a BORROWED copy (D230, scripts/borrowtree) into B/b*, plus u2time's driver; bundle (the C of O, O2, N for the 190
#   rows, texts69's natural texts checked against texts69.sha256, the made texts); census (the rule's "Before the timing": FINDING
#   lines to main, the list never changes); so (each arm x 4 placements, gcc -O2 -shared); manifest: B/artifacts.sha256 over
#   every file the timing reads, and B/build.done naming its sha256 and counts (the LAST step: no build.done, no timing).
#   --dry-run  the queue's declarations, after every check   --ready  0 (compile work only; the box lock keeps it out of a window)
# est 600 s (R-67's same steps, 332 s with its timing), cap 3600 s. A second build takes a new B (the manifest step refuses).
'''

PRE = r'''#!/usr/bin/env bash
# 105-kit-r69pre: NOT TIMED. R-69 unit P (walk_bound.md rev 3 §12): the compile-only pre-runs (no time is read), on the artifacts of
# 104-kit-r69build (verified against its manifest first); main runs it before 20:00 with the build. Lane r69job wrote it. Why a job of
# its own and not the timing job's first stages: it is heavy compile work (about 15,000 compiles, -j 12 at most by main's ruling) that must end before the
# quiet window, and the rule sends its findings to main BEFORE the run; main's ruling also keeps the timed job to measuring only.
#   objcheck (§4.2, r69build's objcheck_cmd.sh): the 606 (u2time_pop.tsv) and the draw, legs gcc and clang, -O2 and -O3: NEW default
#            == NEW deny == BASE (clang), NEW deny text == BASE (abi digits normalised), the arms' -E text, gcc where not covered.
#   stoppath (§4.3, r69build's stoppath.py, a LISTING): the draw's c rows holding WL (N's timed text) and the 606's WL rows
#            (--emit-main), gcc -O2 and -O3.   jumps (§4.4, jumps69.py, a LISTING): the draw's WL rows and covchoice's C67 walk
#            units holding WL (c67losers.tsv: 118 units, 31 marked losers), gcc -O2.
# The two listings block nothing (R-3 item 1). The build's census findings (B/findings.txt) or a failed object check make this job
# RED after every part ran: a finding to main BEFORE the run (the rule); the timed job does not wait on it (main rules). Output B/pre/.
#   --dry-run  the declarations, after every check   --ready  no load check (main: it needs no quiet box); 75 only while
#              B/build.done is missing (an artifact, not a job key: main orders the jobs by NAME, 104 before 105)
# est 1500 s, cap 3600 s.
'''

TIME = r'''#!/usr/bin/env bash
# 111-kit-r69time-gcc: TIMING, R-69 unit T (walk_bound.md rev 3 §12) by docs/dev/lanes/r69time_rule.md (FROZEN; it DECIDES: gcc 15.2
# -O2 on the Linux dev box). The kit's one loop with its stop-path bound (N) against today's loop (O, main at the branch's merge
# base) and O built again (O2, the null); the 190 rows of fresh69.tsv; 4 code placements (16-byte steps), 16 rounds (4 a
# placement), the first arm rotating, one process at a time on core 6 (taskset); MIN_NS 300000; reader verdict69.py. All are the
# rule's and R-67's; none is an option here. Lane r69job wrote it.
# IT ONLY MEASURES (main's ruling, 2027-01-01, BINDING): every program it runs was built by 104-kit-r69build into B; it first checks
#   B/build.done, B/artifacts.sha256 and the sha256 of every file that lists (verify), and FAILS LOUDLY on any missing or different
#   file, before a cycle is read. It builds and compiles nothing; it writes only under RUN.
# D7: the 137,856-byte log text takes about 1.9 times (262144/137856) the passes of a 262,144-byte text for the same counted time:
#   the driver repeats a text until MIN_NS, so nothing here changes for it.
# Wall: verify ~10 s; timing 190 x 3 x 16 = 9,120 programs, about 5 min (R-67's night: 332 s with its builds); est 420 s, cap 3600 s.
# --ready: the box ONLY (main's ruling: no job key; the queue runs one job at a time, in NAME order, under the box lock): load under 1
#   and `scripts/loadshame --present` clean, else 75.  --dry-run: the declarations (not-before 2027-01-02T01:30), after the checks.
# OUTCOMES (the rule): the job's LAST LINE is verdict69's `VERDICT c=HOLDS|FAILS|VOID` (or `VERDICT FAILS both ..`, `VERDICT VOID ..`);
#   all end 0. c HOLDS -> unit R; c FAILS -> no row (§8), never re-run; VOID -> the same timing again, unchanged, from the SAME build
#   (move RUN aside first: --dry-run refuses a RUN that holds a verdict). A failed verify or a broken step ends 1.
'''

BUILD_TAIL = r'''inputs() {   # every file the runs read, from git at its pin, into B/in and B/tools; re-checked on disk
  local f
  mkdir -p "$B/in" "$B/tools" || return 1
  gs $FREEZE_SHA $E/r69time_rule.md > "$B/in/r69time_rule.md" || return 1
  for f in fresh69.tsv verdict69.py texts69.py texts69.sha256; do gs $FREEZE_SHA $E/r69list_evidence/$f > "$B/in/$f" || return 1; done
  gs $FREEZE_SHA tests/memfn/timing/u2time_pop.tsv > "$B/in/u2time_pop.tsv" || return 1
  gs $TOOLS_SHA $E/r69job_evidence/c67losers.tsv > "$B/in/c67losers.tsv" || return 1
  gs $FREEZE_SHA tests/memfn/timing/r67time_ptime.py > "$B/tools/r67time_ptime.py" || return 1
  for f in objcheck_cmd.sh objcheck69.py stoppath.py; do gs $FREEZE_SHA $E/r69build_evidence/$f > "$B/tools/$f" || return 1; done
  for f in r69run.sh r69time_prep.py jumps69.py; do gs $TOOLS_SHA $E/r69job_evidence/$f > "$B/tools/$f" || return 1; done
  for f in u2time_bundle.py u2time_lib.py u2time_drv.c; do gs $U2T_SHA tests/memfn/timing/$f > "$B/tools/$f" || return 1; done
  [ "$(s256 < "$B/in/r69time_rule.md")" = $RULE_H ] || { echo "STOP: the rule's sha256 differs on disk"; return 1; }
  [ "$(s256 < "$B/in/fresh69.tsv")" = $LIST_H ] || { echo "STOP: fresh69.tsv's sha256 differs on disk"; return 1; }
  [ "$(wc -l < "$B/in/fresh69.tsv" | tr -d ' ')" = 190 ] || { echo "STOP: fresh69.tsv does not hold 190 rows"; return 1; }
  echo "r69 inputs COMPLETE rule $RULE_H list $LIST_H freeze $FREEZE_SHA tools $TOOLS_SHA"
}
case "${1:-}" in
  --dry-run)
    checks || exit 1
    [ -e "$B/build.done" ] && { echo "$B holds a finished build already (a new build takes a new B)" >&2; exit 1; }
    d=$(mktemp -d "${TMPDIR:-/var/tmp/pcrec-$(id -un)}/r69build-dry.XXXXXX") || exit 1
    gs $TOOLS_SHA $E/r69job_evidence/r69run.sh > "$d/r69run.sh"; bash -n "$d/r69run.sh" || exit 1
    echo "would borrow and build O ($O_SHA; twice, and its trace build) and N ($N_SHA) into $B, then bundle 190 rows, census,"
    echo "  3 arms x 4 placements of every row with $CC -O2, and the manifest $B/artifacts.sha256 + $B/build.done; no time is read"
    echo "boxqueue: cap 3600"; echo "boxqueue: patience none"; echo "boxqueue: est 600"
    echo "boxqueue: expect parts=6 lines=^r69 (inputs|build|bundle|census|so|manifest) COMPLETE "
    exit 0 ;;
  --ready) exit 0 ;;
  '') ;;
  *) echo "usage: $0 [--dry-run|--ready]" >&2; exit 2 ;;
esac
checks || exit 1
mkdir -p "$B" || exit 1
inputs || exit 1
for s in build bundle census so manifest; do bash "$B/tools/r69run.sh" $s "$M" "$B" $N_SHA $O_SHA $CC $J $CPU || exit 1; done
'''

PRE_TAIL = r'''case "${1:-}" in
  --dry-run)
    checks || exit 1
    [ -e "$B/pre/listings.txt" ] && { echo "$B/pre holds a unit P result already" >&2; exit 1; }
    echo "would verify $B (104-kit-r69build's manifest), then objcheck (606 + 190; gcc, clang; -O2, -O3), the stop-path listing"
    echo "  (-O2, -O3) and the jump listing (-O2) into $B/pre; compile only, no time is read"
    echo "boxqueue: cap 3600"; echo "boxqueue: patience none"; echo "boxqueue: est 1500"
    echo "boxqueue: expect parts=3 lines=^r69 (verify|pre) COMPLETE |^r69pre VERDICT "
    exit 0 ;;
  --ready) [ -f "$B/build.done" ] && exit 0; echo "waiting for $B/build.done (104-kit-r69build)"; exit 75 ;;
  '') ;;
  *) echo "usage: $0 [--dry-run|--ready]" >&2; exit 2 ;;
esac
checks || exit 1
verify || exit 1
bash "$B/tools/r69run.sh" pre "$M" "$B" $N_SHA $O_SHA $CC $J $CPU; prc=$?
nf=$(wc -l < "$B/findings.txt" | tr -d ' ')
echo "r69pre VERDICT census-findings $nf objcheck-rc $prc ($( [ "$nf" = 0 ] && [ "$prc" = 0 ] && echo clean || echo 'FINDINGS to main before the run'))"
[ "$nf" = 0 ] && [ "$prc" = 0 ]
'''

TIME_TAIL = r'''case "${1:-}" in
  --dry-run)
    checks || exit 1
    [ -e "$RUN/verdict.txt" ] && { echo "$RUN/verdict.txt is there already (a VOID re-run: move RUN aside first)" >&2; exit 1; }
    d=$(mktemp -d "${TMPDIR:-/var/tmp/pcrec-$(id -un)}/r69time-dry.XXXXXX") || exit 1
    gs $FREEZE_SHA $E/r69list_evidence/verdict69.py > "$d/verdict69.py"; python3 -I -B "$d/verdict69.py" --selftest > "$d/selftest.txt" || { cat "$d/selftest.txt" >&2; exit 1; }
    echo "would verify $B against its manifest, then time 190 rows x 3 arms (O N O2) x 16 rounds (4 placements) on core $CPU"
    echo "  (MIN_NS 300000) into $RUN and read them with verdict69.py ($(grep '^verdict selftest' "$d/selftest.txt"), $(grep '^D8 selftest' "$d/selftest.txt"))"
    echo "  build there now: $( [ -f "$B/build.done" ] && cat "$B/build.done" || echo 'NOT YET (104-kit-r69build)')"
    echo "boxqueue: not-before $NOT_BEFORE"
    echo "boxqueue: cap 3600"; echo "boxqueue: patience none"; echo "boxqueue: est 420"; echo "boxqueue: idle-ok"
    echo "boxqueue: expect verdict=1 lines=^VERDICT "
    exit 0 ;;
  --ready)
    l=$(cut -d. -f1 /proc/loadavg 2>/dev/null || echo 0); [ "$l" -lt 1 ] || { echo "box not quiet: load $l"; exit 75; }
    "$M/scripts/loadshame" --present >/dev/null 2>&1 || { echo "box not quiet (loadshame --present names a loader)"; exit 75; }
    exit 0 ;;
  '') ;;
  *) echo "usage: $0 [--dry-run|--ready]" >&2; exit 2 ;;
esac
checks || exit 1
verify || exit 1
mkdir -p "$RUN" || exit 1
bash "$B/tools/r69run.sh" time "$M" "$B" $N_SHA $O_SHA $CC $J $CPU "$RUN" || exit 1
bash "$B/tools/r69run.sh" verdict "$M" "$B" $N_SHA $O_SHA $CC $J $CPU "$RUN"
'''

pins = PINS.replace('@TOOLS@', TOOLS)
for name, head, tail in (('104-kit-r69build', BUILD, BUILD_TAIL), ('105-kit-r69pre', PRE, PRE_TAIL), ('111-kit-r69time-gcc', TIME, TIME_TAIL)):
    p = os.path.join(H, name + '.job')
    open(p, 'w').write(head + pins + tail)
    os.chmod(p, 0o755)
    print('wrote', p)
