#!/usr/bin/env python3
"""mkjobsz.py ZSHA: writes the two queue jobs of R-69's SECOND population (the w = d = 0 class, main's R-11; lane r69zero) beside this
file, from ONE text of the shared part, in r69job's mkjobs.py pattern (its PINS/checks/verify and the three-way call, changed only
where this population differs), so the pins and checks cannot drift between the two jobs.
ZSHA = the lane/memfn-r69zero commit that holds the rule (r69ztime_rule.md), the list (fresh69z.tsv) and the tools; the rule's and
the list's sha256 and the list's row count are read from git AT ZSHA and written into the jobs as literals. Run once per ZSHA; the
jobs are committed in the next commit and name ZSHA.
  106-kit-r69zbuild.job      NOT TIMED: builds everything the timing reads, then the manifest (104's steps without unit P)
  113-kit-r69ztime-gcc.job   THE TIMING: verifies the build's manifest, then only measures; not before 2027-01-02T01:45
Differences from mkjobs.py's jobs (each is a literal below): B and RUN under scratch/r69ztime; FREEZE_SHA and TOOLS_SHA are both ZSHA
(the rule, list and tools are one commit); the inputs are texts69z, fresh69z.tsv, verdict69z.py, r69zrun.sh, r69ztime_prep.py and
r69z_drv.c; there is no 105 (no unit P: the rule, Z4); NOT_BEFORE 2027-01-02T01:45; the row count is the draw's."""
import hashlib, os, subprocess, sys

ZSHA = subprocess.run(['git', 'rev-parse', sys.argv[1] + '^{commit}'], capture_output=True, text=True, check=True).stdout.strip()
H = os.path.dirname(os.path.abspath(__file__))
E = 'docs/dev/lanes'


def show(p):
    return subprocess.run(['git', '-C', H, 'show', ZSHA + ':' + p], capture_output=True, check=True).stdout


RULE_H = hashlib.sha256(show(E + '/r69ztime_rule.md')).hexdigest()
LISTB = show(E + '/r69zero_evidence/fresh69z.tsv')
LIST_H = hashlib.sha256(LISTB).hexdigest()
NROW = sum(1 for l in LISTB.split(b'\n') if l.strip())
PTIME = subprocess.run(['git', '-C', H, 'rev-parse', ZSHA + ':tests/memfn/timing/r67time_ptime.py'], capture_output=True, text=True, check=True).stdout.strip()
assert PTIME == 'da34d0b9bb36d1a182e53fd791a1dfb49930a327', PTIME   # R-67's timer, the first population's blob
EST = round(420 * NROW / 190) + 60   # the first population's est: 420 s for 190 rows; + 60 s for short's longer file

PINS = r'''set -u
M=/home/pcrec/projects/pcrec
B=/var/tmp/pcrec-pcrec/scratch/r69ztime/build-2e68a0b40   # the BUILD job's output: the fixed path the timed job reads
RUN=/var/tmp/pcrec-pcrec/scratch/r69ztime/run-2e68a0b40   # the TIMED job's own output (times.out, verdict.txt)
CC=gcc CPU=6 J=12   # J: the build job's parallelism, 12 cores at most (main, 2027-01-01); the timing uses one core
N_SHA=2e68a0b40c663c46a77ba02384b51b9dadfe6788      # lane/memfn-r69: the FROZEN TEXT (the first population's N)
O_SHA=c51bc6c0a27ca7f7475dbbbbcab5635d9067b8d2      # git merge-base 2e68a0b40 origin/main: main without the branch (the first population's O)
ZSHA=@ZSHA@ # lane/memfn-r69zero: the rule, the list and the tools of this population, one commit
U2T_SHA=6ca3c31b9592bc85ed631db3aa9f740842a88394    # lane/u2time-x86: u2time_bundle.py (blob 782e6176f1fd), u2time_lib.py
RULE_H=@RULE_H@   # docs/dev/lanes/r69ztime_rule.md at ZSHA
LIST_H=@LIST_H@   # docs/dev/lanes/r69zero_evidence/fresh69z.tsv at ZSHA
NROW=@NROW@                                                              # its rows (the draw's count)
PTIME_BLOB=da34d0b9bb36d1a182e53fd791a1dfb49930a327                       # tests/memfn/timing/r67time_ptime.py at ZSHA (R-67's timer)
NOT_BEFORE=2027-01-02T01:45
E=docs/dev/lanes Z=docs/dev/lanes/r69zero_evidence
if command -v sha256sum >/dev/null 2>&1; then S256=(sha256sum); else S256=(shasum -a 256); fi
s256() { "${S256[@]}" | cut -d' ' -f1; }
gs() { git -C "$M" show "$1:$2"; }
checks() {   # the commits are there, the pins hold, the tools are the pinned blobs, the box has what the run needs
  local c t
  for c in $N_SHA $O_SHA $ZSHA $U2T_SHA; do
    git -C "$M" cat-file -e "$c^{commit}" 2>/dev/null || { echo "no commit $c in $M: git -C $M fetch origin first" >&2; return 1; }; done
  git -C "$M" merge-base --is-ancestor $O_SHA $N_SHA || { echo "O_SHA is not an ancestor of N_SHA" >&2; return 1; }
  git -C "$M" merge-base --is-ancestor $N_SHA $ZSHA || { echo "N_SHA is not an ancestor of ZSHA" >&2; return 1; }
  git -C "$M" diff --quiet $N_SHA $ZSHA -- src cli lib memfn include shared analyze Makefile || { echo "code moved between N_SHA and ZSHA" >&2; return 1; }
  [ "$(gs $ZSHA $E/r69ztime_rule.md | s256)" = $RULE_H ] || { echo "the rule's sha256 is not the pinned one" >&2; return 1; }
  gs $ZSHA $E/r69ztime_rule.md | head -1 | grep -q 'FROZEN before any pattern' || { echo "the rule's first line does not say FROZEN" >&2; return 1; }
  [ "$(gs $ZSHA $Z/fresh69z.tsv | s256)" = $LIST_H ] || { echo "fresh69z.tsv's sha256 is not the pinned one" >&2; return 1; }
  [ "$(git -C "$M" rev-parse $ZSHA:tests/memfn/timing/r67time_ptime.py)" = $PTIME_BLOB ] || { echo "r67time_ptime.py's blob differs" >&2; return 1; }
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
  [ -f "$B/build.done" ] || { echo "VERIFY FAILED: no $B/build.done (106-kit-r69zbuild has not finished)"; return 1; }
  read -r _ n _ h _ nso _ nrow _ < "$B/build.done"
  [ "$(s256 < "$B/artifacts.sha256")" = "$h" ] || { echo "VERIFY FAILED: $B/artifacts.sha256 is not the one build.done names ($h)"; return 1; }
  [ "$(wc -l < "$B/artifacts.sha256" | tr -d ' ')" = "$n" ] || { echo "VERIFY FAILED: artifacts.sha256 does not hold $n lines"; return 1; }
  grep -q " N=$N_SHA O=$O_SHA\$" "$B/build.done" || { echo "VERIFY FAILED: build.done names other commits: $(cat "$B/build.done")"; return 1; }
  [ "$nrow" = $NROW ] || { echo "VERIFY FAILED: the build holds $nrow rows, not $NROW"; return 1; }
  [ "$nso" = $((nrow * 12)) ] && [ "$(grep -c '  so/.*\.so$' "$B/artifacts.sha256")" = "$nso" ] || { echo "VERIFY FAILED: the objects are not 3 arms x 4 placements x $nrow rows"; return 1; }
  bad=$(cd "$B" && "${S256[@]}" -c artifacts.sha256 2>&1 | grep -v -e ': OK$' -e 'WARNING' | head -3 | tr '\n' ';')
  [ -z "$bad" ] || { echo "VERIFY FAILED: $bad"; return 1; }
  [ "$(s256 < "$B/in/r69ztime_rule.md")" = $RULE_H ] && [ "$(s256 < "$B/in/fresh69z.tsv")" = $LIST_H ] || { echo "VERIFY FAILED: the rule or the list in $B/in is not the pinned one"; return 1; }
  [ "$(gs $ZSHA $Z/verdict69z.py | s256)" = "$(s256 < "$B/in/verdict69z.py")" ] || { echo "VERIFY FAILED: $B/in/verdict69z.py is not ZSHA's reader"; return 1; }
  [ "$(gs $ZSHA $Z/r69zrun.sh | s256)" = "$(s256 < "$B/tools/r69zrun.sh")" ] || { echo "VERIFY FAILED: $B/tools/r69zrun.sh is not ZSHA's"; return 1; }
  [ "$(gs $ZSHA $Z/r69z_drv.c | s256)" = "$(s256 < "$B/tools/r69z_drv.c")" ] || { echo "VERIFY FAILED: $B/tools/r69z_drv.c is not ZSHA's"; return 1; }
  echo "r69z verify COMPLETE files $n objects $nso rows $nrow artifacts.sha256 $h"
}
'''

BUILD = r'''#!/usr/bin/env bash
# 106-kit-r69zbuild: NOT TIMED. R-69's SECOND population (main's R-11: the w = d = 0 class; docs/dev/lanes/r69ztime_rule.md, FROZEN
# before any cycle): builds EVERYTHING the timing reads (main's ruling: all building in a separate non-timing job), into the fixed path
# B below, and writes the manifest the timed job (113-kit-r69ztime-gcc) checks every file against. Lane r69zero wrote it with
# mkjobsz.py, in r69job's 104-kit-r69build shape (r444 TIMING-3: boxqueue runs a COPY, so NOTHING comes from $0's place or the
# environment; every pin is a literal, every input is read from git at its pin and checked).
# Steps (r69zrun.sh = r69job's r69run.sh, the diff in its header): inputs; build: O twice (O, O2: the null), O's -DPCREC_CAND_TRACE
#   build (the made texts' COVERSET) and N, each `make all` in a BORROWED copy (D230, scripts/borrowtree) into B/b*, plus the driver
#   r69z_drv.c (short = 4,096 pieces); bundle (the C of O, O2, N for every row, texts69z's texts checked against texts69z.sha256, the
#   made texts); census (the rule's "Before the timing": FINDING lines to main, the list never changes); so (each arm x 4 placements,
#   gcc -O2 -shared); pieces (main's R-14, a LISTING with no cycles: misses a call on short at 32,768 and 65,536 pieces per row and
#   arm, B/pieces.tsv; rows more than 5 % apart are named "may be partly learnt" in B/pieces_learnt.txt, printed beside the
#   verdict; no row is dropped, no mark changes); manifest: B/artifacts.sha256 over every file the timing reads, and B/build.done
#   (the LAST step).
#   --dry-run  the queue's declarations, after every check   --ready  0 (no load check: compile work only, main's brief)
# At most 12 cores (J). est 600 s, cap 3600 s. A second build takes a new B (the manifest step refuses).
'''

TIME = r'''#!/usr/bin/env bash
# 113-kit-r69ztime-gcc: TIMING of R-69's SECOND population (main's R-11: the w = d = 0 class) by docs/dev/lanes/r69ztime_rule.md
# (FROZEN before any cycle; gcc 15.2 -O2 on the Linux dev box decides). N (the kit's one loop with its stop-path bound) against O
# (main at the branch's merge base) and O2 (O built again, the null); the rows of fresh69z.tsv; 4 code placements (16-byte steps),
# 16 rounds (4 a placement), the first arm rotating, one process at a time on core 6 (taskset); MIN_NS 300000; reader verdict69z.py.
# All are the rule's and R-67's; none is an option here. Lane r69zero wrote it with mkjobsz.py, in r69job's 111 shape.
# IT ONLY MEASURES (main's ruling): every program it runs was built by 106-kit-r69zbuild into B; it first checks B/build.done,
#   B/artifacts.sha256 and the sha256 of every file that lists (verify), and FAILS LOUDLY on any missing or different file, before a
#   cycle is read. It builds and compiles nothing; it writes only under RUN.
# --ready: the box ONLY (no job key): load under 1 and `scripts/loadshame --present` clean, else 75.
# --dry-run: the declarations (not-before 2027-01-02T01:45), after the checks.
# OUTCOMES (the rule): the job's LAST LINE is verdict69z's `VERDICT c=HOLDS|FAILS|VOID` (or `VERDICT FAILS both ..`, `VERDICT VOID ..`);
#   all end 0. R-69 lands only when this verdict AND 111's hold; c FAILS -> back to main, never re-run; VOID -> the same timing again,
#   unchanged, from the SAME build (move RUN aside first: --dry-run refuses a RUN that holds a verdict). A failed verify or a broken
#   step ends 1.
'''

BUILD_TAIL = r'''inputs() {   # every file the runs read, from git at its pin, into B/in and B/tools; re-checked on disk
  local f
  mkdir -p "$B/in" "$B/tools" || return 1
  gs $ZSHA $E/r69ztime_rule.md > "$B/in/r69ztime_rule.md" || return 1
  for f in fresh69z.tsv verdict69z.py texts69z.py texts69z.sha256; do gs $ZSHA $Z/$f > "$B/in/$f" || return 1; done
  gs $ZSHA tests/memfn/timing/r67time_ptime.py > "$B/tools/r67time_ptime.py" || return 1
  for f in r69zrun.sh r69ztime_prep.py r69z_drv.c; do gs $ZSHA $Z/$f > "$B/tools/$f" || return 1; done
  for f in u2time_bundle.py u2time_lib.py; do gs $U2T_SHA tests/memfn/timing/$f > "$B/tools/$f" || return 1; done
  [ "$(s256 < "$B/in/r69ztime_rule.md")" = $RULE_H ] || { echo "STOP: the rule's sha256 differs on disk"; return 1; }
  [ "$(s256 < "$B/in/fresh69z.tsv")" = $LIST_H ] || { echo "STOP: fresh69z.tsv's sha256 differs on disk"; return 1; }
  [ "$(wc -l < "$B/in/fresh69z.tsv" | tr -d ' ')" = $NROW ] || { echo "STOP: fresh69z.tsv does not hold $NROW rows"; return 1; }
  echo "r69 inputs COMPLETE rule $RULE_H list $LIST_H zsha $ZSHA"
}
case "${1:-}" in
  --dry-run)
    checks || exit 1
    [ -e "$B/build.done" ] && { echo "$B holds a finished build already (a new build takes a new B)" >&2; exit 1; }
    d=$(mktemp -d "${TMPDIR:-/var/tmp/pcrec-$(id -un)}/r69zbuild-dry.XXXXXX") || exit 1
    gs $ZSHA $Z/r69zrun.sh > "$d/r69zrun.sh"; bash -n "$d/r69zrun.sh" || exit 1
    echo "would borrow and build O ($O_SHA; twice, and its trace build) and N ($N_SHA) into $B, then bundle $NROW rows, census,"
    echo "  3 arms x 4 placements of every row with $CC -O2, the pieces listing (misses only), and the manifest $B/artifacts.sha256 + $B/build.done; no time is read"
    echo "boxqueue: cap 3600"; echo "boxqueue: patience none"; echo "boxqueue: est 600"
    echo "boxqueue: expect parts=7 lines=^r69 (inputs|build|bundle|census|so|pieces|manifest) COMPLETE "
    exit 0 ;;
  --ready) exit 0 ;;
  '') ;;
  *) echo "usage: $0 [--dry-run|--ready]" >&2; exit 2 ;;
esac
checks || exit 1
mkdir -p "$B" || exit 1
inputs || exit 1
for s in build bundle census so pieces manifest; do bash "$B/tools/r69zrun.sh" $s "$M" "$B" $N_SHA $O_SHA $CC $J $CPU || exit 1; done
'''

TIME_TAIL = r'''case "${1:-}" in
  --dry-run)
    checks || exit 1
    [ -e "$RUN/verdict.txt" ] && { echo "$RUN/verdict.txt is there already (a VOID re-run: move RUN aside first)" >&2; exit 1; }
    d=$(mktemp -d "${TMPDIR:-/var/tmp/pcrec-$(id -un)}/r69ztime-dry.XXXXXX") || exit 1
    gs $ZSHA $Z/verdict69z.py > "$d/verdict69z.py"; python3 -I -B "$d/verdict69z.py" --selftest > "$d/selftest.txt" || { cat "$d/selftest.txt" >&2; exit 1; }
    echo "would verify $B against its manifest, then time $NROW rows x 3 arms (O N O2) x 16 rounds (4 placements) on core $CPU"
    echo "  (MIN_NS 300000) into $RUN and read them with verdict69z.py ($(grep '^verdict selftest' "$d/selftest.txt"), $(grep '^D8 selftest' "$d/selftest.txt"))"
    echo "  build there now: $( [ -f "$B/build.done" ] && cat "$B/build.done" || echo 'NOT YET (106-kit-r69zbuild)')"
    echo "boxqueue: not-before $NOT_BEFORE"
    echo "boxqueue: cap 3600"; echo "boxqueue: patience none"; echo "boxqueue: est @EST@"; echo "boxqueue: idle-ok"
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
bash "$B/tools/r69zrun.sh" time "$M" "$B" $N_SHA $O_SHA $CC $J $CPU "$RUN" || exit 1
bash "$B/tools/r69zrun.sh" verdict "$M" "$B" $N_SHA $O_SHA $CC $J $CPU "$RUN"
'''

pins = PINS.replace('@ZSHA@', ZSHA).replace('@RULE_H@', RULE_H).replace('@LIST_H@', LIST_H).replace('@NROW@', str(NROW))
for name, head, tail in (('106-kit-r69zbuild', BUILD, BUILD_TAIL), ('113-kit-r69ztime-gcc', TIME, TIME_TAIL.replace('@EST@', str(EST)))):
    p = os.path.join(H, name + '.job')
    open(p, 'w').write(head + pins + tail)
    os.chmod(p, 0o755)
    print('wrote', p)
print('ZSHA', ZSHA, 'RULE_H', RULE_H, 'LIST_H', LIST_H, 'NROW', NROW, 'est', EST)
