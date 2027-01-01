#!/usr/bin/env python3
"""mkjobsb.py BSHA N_SHA NOT_BEFORE BUILDNAME TIMENAME: writes the two queue jobs of R-69 VERSION 2 (both classes, ONE rule; lane r69bt)
beside this file, from ONE text of the shared part. It is r69zero's mkjobsz.py (ZSHA 4cf7165ee) with ONLY these changes:
  - the pins: BSHA (lane/memfn-r69bt: the rule r69btime_rule.md, the list timed69b.tsv, verdict69b.py, r69brun.sh), N_SHA (lane
    r69b's FROZEN tip: the one open parameter of the text under test), NOT_BEFORE (main's ruling), the two job names (main's);
    ZSHA stays r69zero's commit, and the texts (texts69z.py, texts69z.sha256), the prep (r69ztime_prep.py) and the driver
    (r69z_drv.c) are read from it UNCHANGED; O_SHA stays c51bc6c0a27c (checked: an ancestor of N_SHA);
  - B and RUN under scratch/r69btime/, named by N_SHA's first 9 hex digits;
  - checks(): BSHA's and ZSHA's files by their pins; "N_SHA is an ancestor of ZSHA" and "code moved between N_SHA and ZSHA" are
    gone (the rule's commit is not on r69b's branch); the dry run prints `git diff --stat O_SHA N_SHA` over the code instead;
  - the inputs: timed69b.tsv, verdict69b.py, r69brun.sh from BSHA;
  - est: the timed job's from the row count (the first population's 420 s for 190 rows, plus 60 s), the build job's from 106's
    600 s for 133 rows scaled by the FRESH rows (the pieces listing) plus the builds.
Run once per (BSHA, N_SHA); the jobs are committed in the next commit and name both."""
import hashlib, os, subprocess, sys

H0 = os.path.dirname(os.path.abspath(__file__))
rp = lambda x: subprocess.run(['git', '-C', H0, 'rev-parse', x + '^{commit}'], capture_output=True, text=True, check=True).stdout.strip()
BSHA, N_SHA = rp(sys.argv[1]), rp(sys.argv[2])
NOT_BEFORE, BNAME, TNAME = sys.argv[3:6]
ZSHA = rp('4cf7165ee')
import datetime; datetime.datetime.strptime(NOT_BEFORE, '%Y-%m-%dT%H:%M')   # strict local ISO-8601, as boxqueue reads it
H = os.path.dirname(os.path.abspath(__file__))
E = 'docs/dev/lanes'


def show(p, c=None):
    return subprocess.run(['git', '-C', H, 'show', (c or BSHA) + ':' + p], capture_output=True, check=True).stdout


RULE_H = hashlib.sha256(show(E + '/r69btime_rule.md')).hexdigest()
LISTB = show(E + '/r69bt_evidence/timed69b.tsv')
LIST_H = hashlib.sha256(LISTB).hexdigest()
NROW = sum(1 for l in LISTB.split(b'\n') if l.strip())
NFRESH = sum(1 for l in LISTB.split(b'\n') if l.strip() and l.split(b'\t')[13] == b'fresh')
PTIME = subprocess.run(['git', '-C', H, 'rev-parse', BSHA + ':tests/memfn/timing/r67time_ptime.py'], capture_output=True, text=True, check=True).stdout.strip()
assert PTIME == 'da34d0b9bb36d1a182e53fd791a1dfb49930a327', PTIME   # R-67's timer, the first population's blob
EST = round(420 * NROW / 190) + 60   # the first population's est: 420 s for 190 rows; + 60 s for short's longer file
BEST = round(600 * NFRESH / 133) + 120 + round(60 * (NROW - NFRESH) / 133)   # 106's 600 s for 133 rows (pieces on fresh rows only)

PINS = r'''set -u
M=/home/pcrec/projects/pcrec
B=/var/tmp/pcrec-pcrec/scratch/r69btime/build-@N9@   # the BUILD job's output: the fixed path the timed job reads
RUN=/var/tmp/pcrec-pcrec/scratch/r69btime/run-@N9@   # the TIMED job's own output (times.out, verdict.txt)
CC=gcc CPU=6 J=12   # J: the build job's parallelism, 12 cores at most (main, 2027-01-01); the timing uses one core
N_SHA=@N_SHA@      # lane/memfn-r69b: the FROZEN TEXT of R-69 v2 (P2: the #else walk where WT is (1))
O_SHA=c51bc6c0a27ca7f7475dbbbbcab5635d9067b8d2      # main without the kit's branch (both earlier populations' O; checked: an ancestor of N_SHA)
ZSHA=@ZSHA@ # lane/memfn-r69zero: the texts (texts69z.py, texts69z.sha256), the prep and the driver, read UNCHANGED
BSHA=@BSHA@ # lane/memfn-r69bt: the rule, the list and the reader of R-69 v2, one commit
U2T_SHA=6ca3c31b9592bc85ed631db3aa9f740842a88394    # lane/u2time-x86: u2time_bundle.py (blob 782e6176f1fd), u2time_lib.py
RULE_H=@RULE_H@   # docs/dev/lanes/r69btime_rule.md at BSHA
LIST_H=@LIST_H@   # docs/dev/lanes/r69bt_evidence/timed69b.tsv at BSHA
NROW=@NROW@                                                              # its rows (fresh and seen)
PTIME_BLOB=da34d0b9bb36d1a182e53fd791a1dfb49930a327                       # tests/memfn/timing/r67time_ptime.py at BSHA (R-67's timer)
NOT_BEFORE=@NOT_BEFORE@
E=docs/dev/lanes Z=docs/dev/lanes/r69zero_evidence BE=docs/dev/lanes/r69bt_evidence
if command -v sha256sum >/dev/null 2>&1; then S256=(sha256sum); else S256=(shasum -a 256); fi
s256() { "${S256[@]}" | cut -d' ' -f1; }
gs() { git -C "$M" show "$1:$2"; }
checks() {   # the commits are there, the pins hold, the tools are the pinned blobs, the box has what the run needs
  local c t
  for c in $N_SHA $O_SHA $ZSHA $BSHA $U2T_SHA; do
    git -C "$M" cat-file -e "$c^{commit}" 2>/dev/null || { echo "no commit $c in $M: git -C $M fetch origin first" >&2; return 1; }; done
  git -C "$M" merge-base --is-ancestor $O_SHA $N_SHA || { echo "O_SHA is not an ancestor of N_SHA" >&2; return 1; }
  [ "$(gs $BSHA $E/r69btime_rule.md | s256)" = $RULE_H ] || { echo "the rule's sha256 is not the pinned one" >&2; return 1; }
  gs $BSHA $E/r69btime_rule.md | head -1 | grep -q 'FROZEN before any pattern' || { echo "the rule's first line does not say FROZEN" >&2; return 1; }
  [ "$(gs $BSHA $BE/timed69b.tsv | s256)" = $LIST_H ] || { echo "timed69b.tsv's sha256 is not the pinned one" >&2; return 1; }
  [ "$(git -C "$M" rev-parse $BSHA:tests/memfn/timing/r67time_ptime.py)" = $PTIME_BLOB ] || { echo "r67time_ptime.py's blob differs" >&2; return 1; }
  [ "$(gs $ZSHA $Z/texts69z.sha256 | s256)" = "$(gs $BSHA $Z/texts69z.sha256 | s256)" ] || { echo "texts69z.sha256 differs between ZSHA and BSHA" >&2; return 1; }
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
  [ -f "$B/build.done" ] || { echo "VERIFY FAILED: no $B/build.done (@BNAME@ has not finished)"; return 1; }
  read -r _ n _ h _ nso _ nrow _ < "$B/build.done"
  [ "$(s256 < "$B/artifacts.sha256")" = "$h" ] || { echo "VERIFY FAILED: $B/artifacts.sha256 is not the one build.done names ($h)"; return 1; }
  [ "$(wc -l < "$B/artifacts.sha256" | tr -d ' ')" = "$n" ] || { echo "VERIFY FAILED: artifacts.sha256 does not hold $n lines"; return 1; }
  grep -q " N=$N_SHA O=$O_SHA\$" "$B/build.done" || { echo "VERIFY FAILED: build.done names other commits: $(cat "$B/build.done")"; return 1; }
  [ "$nrow" = $NROW ] || { echo "VERIFY FAILED: the build holds $nrow rows, not $NROW"; return 1; }
  [ "$nso" = $((nrow * 12)) ] && [ "$(grep -c '  so/.*\.so$' "$B/artifacts.sha256")" = "$nso" ] || { echo "VERIFY FAILED: the objects are not 3 arms x 4 placements x $nrow rows"; return 1; }
  bad=$(cd "$B" && "${S256[@]}" -c artifacts.sha256 2>&1 | grep -v -e ': OK$' -e 'WARNING' | head -3 | tr '\n' ';')
  [ -z "$bad" ] || { echo "VERIFY FAILED: $bad"; return 1; }
  [ "$(s256 < "$B/in/r69btime_rule.md")" = $RULE_H ] && [ "$(s256 < "$B/in/timed69b.tsv")" = $LIST_H ] || { echo "VERIFY FAILED: the rule or the list in $B/in is not the pinned one"; return 1; }
  [ "$(gs $BSHA $BE/verdict69b.py | s256)" = "$(s256 < "$B/in/verdict69b.py")" ] || { echo "VERIFY FAILED: $B/in/verdict69b.py is not BSHA's reader"; return 1; }
  [ "$(gs $BSHA $BE/r69brun.sh | s256)" = "$(s256 < "$B/tools/r69brun.sh")" ] || { echo "VERIFY FAILED: $B/tools/r69brun.sh is not BSHA's"; return 1; }
  [ "$(gs $ZSHA $Z/r69z_drv.c | s256)" = "$(s256 < "$B/tools/r69z_drv.c")" ] || { echo "VERIFY FAILED: $B/tools/r69z_drv.c is not ZSHA's"; return 1; }
  echo "r69b verify COMPLETE files $n objects $nso rows $nrow artifacts.sha256 $h"
}
'''

BUILD = r'''#!/usr/bin/env bash
# @BNAME@: NOT TIMED. R-69 VERSION 2 (both site classes, ONE rule: docs/dev/lanes/r69btime_rule.md, FROZEN before any cycle): builds
# EVERYTHING the timing reads (all building in a separate non-timing job), into the fixed path B below, and writes the manifest the
# timed job (@TNAME@) checks every file against. Lane r69bt wrote it with mkjobsb.py, in r69zero's 106-kit-r69zbuild shape (boxqueue
# runs a COPY, so NOTHING comes from $0's place or the environment; every pin is a literal, every input is read from git at its pin).
# Steps (r69brun.sh = r69zrun.sh, the diff in its header): inputs; build: O twice (O, O2: the null), O's -DPCREC_CAND_TRACE build
#   and N, each `make all` in a BORROWED copy (D230) into B/b*, plus the driver r69z_drv.c; bundle (the C of O, O2, N for every row
#   of timed69b.tsv, fresh and seen; texts69z's texts checked; the made texts); census (FINDING lines to main, the list never
#   changes); so (each arm x 4 placements, gcc -O2 -shared); pieces (a LISTING with no cycles, the FRESH rows only); manifest.
#   --dry-run  the queue's declarations, after every check   --ready  0 (no load check: compile work only)
# At most 12 cores (J). est @BEST@ s, cap 3000 s (about twice est; main's latest start is 18:45 less the cap). A second build takes a new B (the manifest step refuses).
'''

TIME = r'''#!/usr/bin/env bash
# @TNAME@: TIMING of R-69 VERSION 2 by docs/dev/lanes/r69btime_rule.md (FROZEN before any cycle; gcc 15.2 -O2 on the Linux dev box
# decides). N (lane r69b's P2 text) against O (main without the kit's branch) and O2 (O built again, the null); the rows of
# timed69b.tsv (the fresh rows JUDGED by class, the seen rows PRINTED); 4 code placements (16-byte steps), 16 rounds (4 a placement),
# the first arm rotating, one process at a time on core 6 (taskset); MIN_NS 300000; reader verdict69b.py. Lane r69bt wrote it with
# mkjobsb.py, in r69zero's 113 shape.
# IT ONLY MEASURES: every program it runs was built by @BNAME@ into B; it first checks B/build.done, B/artifacts.sha256 and the
#   sha256 of every file that lists (verify), and FAILS LOUDLY on any missing or different file, before a cycle is read.
# --ready: the box ONLY (no job key): load under 1 and `scripts/loadshame --present` clean, else 75.
# --dry-run: the declarations (not-before @NOT_BEFORE@), after the checks.
# OUTCOMES (the rule): the job's LAST LINES are verdict69b's `VERDICT c.wd=..`, `VERDICT c.z=..` (each decides its own class,
#   R-2) and last `VERDICT c=HOLDS|FAILS|VOID (wd=.. z=..)` (or `VERDICT FAILS both ..`,
#   `VERDICT VOID ..`); all end 0. FAILS -> back to main, never re-run; VOID -> the same timing again, unchanged, from the SAME build
#   (move RUN aside first: --dry-run refuses a RUN that holds a verdict). A failed verify or a broken step ends 1.
'''

BUILD_TAIL = r'''inputs() {   # every file the runs read, from git at its pin, into B/in and B/tools; re-checked on disk
  local f
  mkdir -p "$B/in" "$B/tools" || return 1
  gs $BSHA $E/r69btime_rule.md > "$B/in/r69btime_rule.md" || return 1
  for f in timed69b.tsv verdict69b.py; do gs $BSHA $BE/$f > "$B/in/$f" || return 1; done
  for f in texts69z.py texts69z.sha256; do gs $ZSHA $Z/$f > "$B/in/$f" || return 1; done
  gs $BSHA tests/memfn/timing/r67time_ptime.py > "$B/tools/r67time_ptime.py" || return 1
  for f in r69brun.sh place69b.py; do gs $BSHA $BE/$f > "$B/tools/$f" || return 1; done
  for f in r69ztime_prep.py r69z_drv.c; do gs $ZSHA $Z/$f > "$B/tools/$f" || return 1; done
  for f in u2time_bundle.py u2time_lib.py; do gs $U2T_SHA tests/memfn/timing/$f > "$B/tools/$f" || return 1; done
  [ "$(s256 < "$B/in/r69btime_rule.md")" = $RULE_H ] || { echo "STOP: the rule's sha256 differs on disk"; return 1; }
  [ "$(s256 < "$B/in/timed69b.tsv")" = $LIST_H ] || { echo "STOP: timed69b.tsv's sha256 differs on disk"; return 1; }
  [ "$(wc -l < "$B/in/timed69b.tsv" | tr -d ' ')" = $NROW ] || { echo "STOP: timed69b.tsv does not hold $NROW rows"; return 1; }
  echo "r69 inputs COMPLETE rule $RULE_H list $LIST_H bsha $BSHA zsha $ZSHA"
}
case "${1:-}" in
  --dry-run)
    checks || exit 1
    [ -e "$B/build.done" ] && { echo "$B holds a finished build already (a new build takes a new B)" >&2; exit 1; }
    d=$(mktemp -d "${TMPDIR:-/var/tmp/pcrec-$(id -un)}/r69bbuild-dry.XXXXXX") || exit 1
    gs $BSHA $BE/r69brun.sh > "$d/r69brun.sh"; bash -n "$d/r69brun.sh" || exit 1
    echo "the code between O and N:"; git -C "$M" diff --stat $O_SHA $N_SHA -- src cli lib memfn include shared analyze Makefile | tail -5
    echo "would borrow and build O ($O_SHA; twice, and its trace build) and N ($N_SHA) into $B, then bundle $NROW rows, census,"
    echo "  3 arms x 4 placements of every row with $CC -O2, the pieces listing (misses only), and the manifest $B/artifacts.sha256 + $B/build.done; no time is read"
    echo "boxqueue: cap 3000"; echo "boxqueue: patience none"; echo "boxqueue: est @BEST@"
    echo "boxqueue: expect parts=8 lines=^r69 (inputs|build|bundle|census|so|place|pieces|manifest) COMPLETE "
    exit 0 ;;
  --ready) exit 0 ;;
  '') ;;
  *) echo "usage: $0 [--dry-run|--ready]" >&2; exit 2 ;;
esac
checks || exit 1
mkdir -p "$B" || exit 1
inputs || exit 1
for s in build bundle census so place pieces manifest; do bash "$B/tools/r69brun.sh" $s "$M" "$B" $N_SHA $O_SHA $CC $J $CPU || exit 1; done
'''

TIME_TAIL = r'''case "${1:-}" in
  --dry-run)
    checks || exit 1
    [ -e "$RUN/verdict.txt" ] && { echo "$RUN/verdict.txt is there already (a VOID re-run: move RUN aside first)" >&2; exit 1; }
    d=$(mktemp -d "${TMPDIR:-/var/tmp/pcrec-$(id -un)}/r69btime-dry.XXXXXX") || exit 1
    gs $BSHA $BE/verdict69b.py > "$d/verdict69b.py"; python3 -I -B "$d/verdict69b.py" --selftest > "$d/selftest.txt" || { cat "$d/selftest.txt" >&2; exit 1; }
    echo "would verify $B against its manifest, then time $NROW rows x 3 arms (O N O2) x 16 rounds (4 placements) on core $CPU"
    echo "  (MIN_NS 300000) into $RUN and read them with verdict69b.py ($(grep '^verdict selftest' "$d/selftest.txt"), $(grep '^D8 selftest' "$d/selftest.txt"))"
    echo "  build there now: $( [ -f "$B/build.done" ] && cat "$B/build.done" || echo 'NOT YET (@BNAME@)')"
    echo "boxqueue: not-before $NOT_BEFORE"
    echo "boxqueue: cap 3600"; echo "boxqueue: patience none"; echo "boxqueue: est @EST@"; echo "boxqueue: idle-ok"
    echo "boxqueue: expect verdict=1 lines=^VERDICT (c=|FAILS both|VOID )"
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
bash "$B/tools/r69brun.sh" time "$M" "$B" $N_SHA $O_SHA $CC $J $CPU "$RUN" || exit 1
bash "$B/tools/r69brun.sh" verdict "$M" "$B" $N_SHA $O_SHA $CC $J $CPU "$RUN"
'''

pins = (PINS.replace('@ZSHA@', ZSHA).replace('@BSHA@', BSHA).replace('@RULE_H@', RULE_H).replace('@LIST_H@', LIST_H)
        .replace('@NROW@', str(NROW)).replace('@N_SHA@', N_SHA).replace('@N9@', N_SHA[:9]).replace('@NOT_BEFORE@', NOT_BEFORE))
sub = lambda t: (t.replace('@BNAME@', BNAME).replace('@TNAME@', TNAME).replace('@NOT_BEFORE@', NOT_BEFORE)
                 .replace('@EST@', str(EST)).replace('@BEST@', str(BEST)))
for name, head, tail in ((BNAME, BUILD, BUILD_TAIL), (TNAME, TIME, TIME_TAIL)):
    p = os.path.join(H, name + '.job')
    t = sub(head) + sub(pins) + sub(tail)
    import re
    assert not re.search(r'@[A-Z_0-9]+@', t), re.findall(r'.*@[A-Z_0-9]+@.*', t)[:3]
    open(p, 'w').write(t)
    os.chmod(p, 0o755)
    print('wrote', p)
print('BSHA', BSHA, 'N_SHA', N_SHA, 'ZSHA', ZSHA, 'RULE_H', RULE_H, 'LIST_H', LIST_H, 'NROW', NROW, 'fresh', NFRESH, 'est', EST, 'build est', BEST)
