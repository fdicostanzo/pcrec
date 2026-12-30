#!/usr/bin/env bash
# 300-kit-r67time: R-67's NIGHT TIMING by docs/dev/lanes/r67time_rule.md (FROZEN, main's commit c36d60faf, sha256 f6b062c1...): the
# kit's one-loop byte walk (N) against today's loop (O) and O again (O2, the null), gcc 15.2 -O2, the 190 patterns of
# r67list_evidence/fresh3.tsv, 4 code placements (16-byte steps), 16 rounds (4 a placement), the first arm rotating, ONE core.
# The placements, rounds and the list are the rule's: none is an option here. Owner kit (lane r67u1). TIMING: a quiet-gated window.
# EXPECTED WALL ~20 min (est 1200 s; cap 3600 s). Measured on the Mac smoke (2 rows, M1): 96 programs timed in 3.1 s = 0.032 s a program,
#   x 9,120 programs (190 rows x 3 arms x 16 rounds) = ~5 min of timing (the rule's page says about 9); plus ~12 min of builds (4 make
#   trees, 190 rows x 4 pcrec compiles, the made texts, 2,280 placement objects at -j16, the census's ~1,140 objects).
# BUILD STEPS (its own detached worktrees $WTR/r67time-O at O_SHA and $WTR/r67time-N at N_SHA; removed by nobody: scripts/wtprune):
#   1. git show of the rule, the list, verdict3.py, texts3.py, texts3.sha256 at $RULE_SHA, sha256 / blob checked; the tools by blob
#      (u2time_bundle.py 782e6176f1fd, u2time_lib.py, u2time_drv.c: lane/u2time-x86 6ca3c31b9). A mismatch STOPS the job.
#   2. make BUILD_DIR=$OUT/bO, $OUT/bO2 (O built again), $OUT/tO (O with -DPCREC_CAND_TRACE: COVERSET for the made texts), $OUT/bN
#   3. r67time_prep.py bundle: C of every row for O, O2, N; O's `--memfn=no-walk-vector` text; natural texts (texts3.py, hashes
#      checked); made texts (u2time_bundle.py made() on O's no-walk-vector walk); each arm x 4 placements built -O2 into $OUT/so
#   4. r67time_prep.py census: the rule's "Before the timing". A row that fails is a FINDING for main, listed in $OUT/findings.txt
#      and above the verdict; it does not stop the run and the list does not change.
#   5. r67time_ptime.py (loopwhy's ptime.py, adapted; provenance in its header), taskset to core $CPU on Linux -> times.out
#   6. verdict3.py (--selftest first)                                                                      -> verdict.txt
# R-8 (main, 2026-12-30): (1) the job prints and records the commit it times and the sha256 of every generated text it times
#   (manifest.txt, its hash on the `R67TIME TIMES` line, in the log and verdict.txt): a later fix that moves a timed text VOIDs
#   the verdict; (3) not before 01:00 (`boxqueue: not-before`): R-16 (2026-12-30): a FIXED instant, `--not-before YYYY-MM-DDTHH:MM`
#   or R67T_NOT_BEFORE, REQUIRED by --dry-run, never computed from the clock (the old "next 01:00" slid to the next night when
#   the dry run came after midnight); `--nb-ready` says whether it has passed (selftest: r67time_nb_selftest.sh); and the rule's
#   equal-matches check is inside the run (verdict3.py: different matches between arms is `VERDICT FAILS both`).
# OUTPUT: $PCREC_TMPDIR/scratch/r67time/run-<N_SHA9>/ : manifest.txt, findings.txt, times.out, verdict.txt, logs. The job's LAST LINE is
#   verdict3's: `VERDICT c=HOLDS|FAILS|VOID` (or `VERDICT FAILS both ..`, `VERDICT VOID ..`); all end 0 (verdicts, not failures);
#   a broken step ends 1. VOID is not FAILS (the rule): VOID repeats the run unchanged.
# SET BEFORE THE RUN: N_SHA below = the kit branch's hand-back tip (lane/memfn-r67). O_SHA = its merge base with main, pinned.
# ENV (the Mac smoke and nothing else): R67T_REPO (repo root; default the Linux box's), R67T_CC (default gcc), R67T_ROWS (comma list of
#   ids of the list to time; unset = all 190), R67T_OUT (run dir), R67T_WTR (worktree root), R67T_CPU (default 6), R67T_J,
#   R67T_CYCLES_FROM_NS=1 (the Mac has no counters: ns a byte stands in the cycles column; refused on Linux).
set -u
N_SHA=40810e1a3f84ad238750540baf6e0ff2a05d038a   # lane/memfn-r67 after R-12 (r67loop1; was fefe435e8, hand-back 1): the last commit that moves a timed byte
O_SHA=a8c7020f0297febfa14ddb05998ed4dd76b8b560   # git merge-base lane/memfn-r67 origin/main (2026-12-30); today main itself
RULE_SHA=c36d60fafa92a56b2b6304539d86b31ceba95fb1 # origin/lane/r67list: the rule + list + verdict3 + texts3
TOOLS_SHA=6ca3c31b9592bc85ed631db3aa9f740842a88394 # origin/lane/u2time-x86: u2time_bundle.py (blob 782e6176f1fd), lib, drv
RULE_H=f6b062c1d6dfe6f5e006dfb887ee365fa240c50d7ea9ddd3ba28054a4eb431ab
LIST_H=55bfaab902cab0f95e6ba2d3843081f02abbe6f44b2234ef417f168ce2228a67
PTIME_BLOB=265a55fce70b525431dd1069561ee0eb4d8dd364   # origin/main loopwhy_evidence/ptime.py (r67time_ptime.py's parent; checked, not run)
M=${R67T_REPO:-/home/pcrec/projects/pcrec}
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"; export PCREC_TMPDIR
OUT=${R67T_OUT:-${PCREC_TMPDIR}/scratch/r67time/run-${N_SHA:0:9}}; export TMPDIR=$OUT/tmp
WTR=${R67T_WTR:-$M/worktrees}; CC=${R67T_CC:-gcc}; CPU=${R67T_CPU:-6}; J=${R67T_J:-16}
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
EST=1200 CAP=3600
E=docs/dev/lanes/r67list_evidence
gh() { git -C "$M" show "$RULE_SHA:$1"; }
blob() { git -C "$M" rev-parse "$TOOLS_SHA:tests/memfn/timing/$1"; }
NB=${R67T_NOT_BEFORE:-}; _a=("$@"); for ((_i=0; _i<${#_a[@]}; _i++)); do [ "${_a[_i]}" = --not-before ] && NB=${_a[_i+1]:-}; done
nb_ok() { [[ "$1" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}$ ]]; }
nb_need() { nb_ok "$NB" || { echo "r67time_job: --not-before YYYY-MM-DDTHH:MM (or R67T_NOT_BEFORE) is required, a fixed instant; got '${NB}'" >&2; exit 2; }; }
case "${1:-}" in
  --nb-ready) nb_need; [[ ! "$NB" > "$(date '+%Y-%m-%dT%H:%M')" ]] && { echo "ready: $NB has passed"; exit 0; }; echo "not yet: $NB"; exit 1 ;;
  --nb-line) nb_need; echo "boxqueue: not-before $NB"; exit 0 ;;
  --dry-run)
    nb_need
    for c in $RULE_SHA $TOOLS_SHA $N_SHA $O_SHA; do git -C "$M" cat-file -e "$c^{commit}" 2>/dev/null || { echo "no commit $c in $M: git -C $M fetch origin first" >&2; exit 1; }; done
    git -C "$M" merge-base --is-ancestor "$O_SHA" "$N_SHA" || { echo "O_SHA is not an ancestor of N_SHA" >&2; exit 1; }
    git -C "$M" cat-file -e "$PTIME_BLOB^{blob}" 2>/dev/null || { echo "no ptime.py blob $PTIME_BLOB: fetch origin main" >&2; exit 1; }
    for t in $CC clang objdump python3 make git; do command -v $t >/dev/null 2>&1 || { echo "no $t on this box" >&2; exit 1; }; done
    if [ "$(uname -s)" = Linux ]; then
      command -v taskset >/dev/null 2>&1 || { echo "no taskset" >&2; exit 1; }
      $CC --version | head -1 | grep -q ' 15\.2' || { echo "gcc is not 15.2: $($CC --version | head -1)" >&2; exit 1; }
    fi
    [ "$(blob u2time_bundle.py | cut -c1-12)" = 782e6176f1fd ] || { echo "u2time_bundle.py blob is not 782e6176f1fd" >&2; exit 1; }
    [ "$(gh docs/dev/lanes/r67time_rule.md | shasum -a 256 | cut -d' ' -f1)" = $RULE_H ] || { echo "rule sha256 differs" >&2; exit 1; }
    [ "$(gh $E/fresh3.tsv | shasum -a 256 | cut -d' ' -f1)" = $LIST_H ] || { echo "list sha256 differs" >&2; exit 1; }
    for f in verdict3.py texts3.py texts3.sha256; do gh $E/$f >/dev/null || { echo "no $E/$f at $RULE_SHA" >&2; exit 1; }; done
    [ -e "$OUT/verdict.txt" ] && { echo "$OUT/verdict.txt is there already" >&2; exit 1; }
    for w in O:$O_SHA N:$N_SHA; do d=$WTR/r67time-${w%%:*}
      if [ -e "$d" ] && [ "$(git -C "$d" rev-parse HEAD 2>/dev/null)" != "$(git -C "$M" rev-parse "${w#*:}")" ]; then echo "$d exists at another commit: scripts/wtprune it first" >&2; exit 1; fi; done
    mkdir -p "${PCREC_TMPDIR}/scratch" && d=$(mktemp -d "${PCREC_TMPDIR}/scratch/r67time-dry.XXXXXX") || exit 1
    gh $E/verdict3.py > "$d/verdict3.py"; python3 -I -B "$d/verdict3.py" --selftest > "$d/selftest.txt" || { cat "$d/selftest.txt" >&2; exit 1; }
    bash -n "$HERE/r67time_job.sh" || exit 1
    echo "would make worktrees $WTR/r67time-O at $O_SHA and $WTR/r67time-N at $N_SHA (detached), build O, O2, trace-O, N, then in $OUT:"
    echo "  bundle 190 rows (R67T_ROWS cuts it); census; ptime: 4 placements x 16 rounds x 3 arms (O N O2) on core $CPU; verdict3; selftest: $(tail -1 "$d/selftest.txt"); merge base now: $(git -C "$M" merge-base "$N_SHA" origin/main 2>/dev/null | cut -c1-9)"
    echo "boxqueue: not-before $NB"   # R-8 (3), R-16: a fixed instant
    echo "boxqueue: cap $CAP"; echo "boxqueue: patience none"; echo "boxqueue: est $EST"; echo "boxqueue: idle-ok"
    echo "boxqueue: expect verdict=1 lines=^VERDICT "
    exit 0 ;;
  --ready) l=$(cut -d. -f1 /proc/loadavg 2>/dev/null || echo 0); if [ "$l" -ge 2 ]; then echo "box not quiet: load $l"; exit 75; fi
    if [ ! -x "$M/scripts/loadshame" ] || "$M/scripts/loadshame" --present >/dev/null 2>&1; then exit 0; fi; echo "box not quiet (loadshame --present names a loader)"; exit 75 ;;
esac
mkdir -p "$OUT" "$TMPDIR" || exit 1
step() { echo "== r67time step $1 $(date +%H:%M:%S)"; }
step inputs
mkdir -p "$OUT/in" "$OUT/tools" || exit 1
gh docs/dev/lanes/r67time_rule.md > "$OUT/in/r67time_rule.md" || exit 1
for f in fresh3.tsv verdict3.py texts3.py texts3.sha256; do gh $E/$f > "$OUT/in/$f" || exit 1; done
[ "$(shasum -a 256 < "$OUT/in/r67time_rule.md" | cut -d' ' -f1)" = $RULE_H ] || { echo "STOP: rule sha256 differs"; exit 1; }
[ "$(shasum -a 256 < "$OUT/in/fresh3.tsv" | cut -d' ' -f1)" = $LIST_H ] || { echo "STOP: list sha256 differs"; exit 1; }
for f in u2time_bundle.py u2time_lib.py u2time_drv.c; do git -C "$M" cat-file blob "$(blob $f)" > "$OUT/tools/$f" || exit 1; done
[ "$(blob u2time_bundle.py | cut -c1-12)" = 782e6176f1fd ] || { echo "STOP: u2time_bundle.py blob differs"; exit 1; }
if [ -n "${R67T_ROWS:-}" ]; then awk -F'\t' -v r=",$R67T_ROWS," 'index(r, "," $1 ",")' "$OUT/in/fresh3.tsv" > "$OUT/list.tsv"; else cp "$OUT/in/fresh3.tsv" "$OUT/list.tsv"; fi
NR_=$(wc -l < "$OUT/list.tsv" | tr -d ' '); echo "rows to time: $NR_ of 190"; [ "$NR_" -ge 1 ] || exit 1
step worktrees
for w in O:$O_SHA N:$N_SHA; do d=$WTR/r67time-${w%%:*}
  if [ ! -e "$d" ]; then git -C "$M" worktree add -q --detach "$d" "${w#*:}" || exit 1; fi
  [ "$(git -C "$d" rev-parse HEAD)" = "$(git -C "$M" rev-parse "${w#*:}")" ] || { echo "$d is not at ${w#*:}"; exit 1; }; done
WO=$WTR/r67time-O; WN=$WTR/r67time-N
step build
mk() { make -s -C "$1" -j"$J" CC="$CC" BUILD_DIR="$2" ${3:+CFLAGS="$3"} all > "$OUT/build-$(basename "$2").log" 2>&1 || { tail -20 "$OUT/build-$(basename "$2").log"; exit 1; }; }
mk "$WO" "$OUT/bO"; mk "$WO" "$OUT/bO2"; mk "$WO" "$OUT/tO" "-O2 -g -DPCREC_CAND_TRACE"; mk "$WN" "$OUT/bN"
DRV=$OUT/drv; PERF=; [ "$(uname -s)" = Linux ] && PERF=-DLM_PERF
$CC -O2 -w $PERF -o "$DRV" "$OUT/tools/u2time_drv.c" -ldl || exit 1
export OUT LIST="$OUT/list.tsv" TOOLS="$OUT/tools" IN="$OUT/in" REPO="$M" CC J PO="$OUT/bO/pcrec" PO2="$OUT/bO2/pcrec" PN="$OUT/bN/pcrec" PTRACE="$OUT/tO/pcrec"
step bundle
python3 -I -B "$HERE/r67time_prep.py" bundle > "$OUT/bundle.log" 2>&1 || { tail -20 "$OUT/bundle.log"; exit 1; }; tail -3 "$OUT/bundle.log"
step manifest   # R-8 (1): the commit timed and the sha256 of every generated text timed, one manifest file, hashed
{ echo "N_SHA $(git -C "$WN" rev-parse HEAD)"; echo "O_SHA $(git -C "$WO" rev-parse HEAD)"
  (cd "$OUT/c" && find O O2 N -name '*.[ch]' | LC_ALL=C sort | xargs shasum -a 256); } > "$OUT/manifest.txt" || exit 1
echo "R67TIME TIMES N=$(git -C "$WN" rev-parse HEAD) O=$(git -C "$WO" rev-parse HEAD) texts=$(($(wc -l < "$OUT/manifest.txt") - 2)) manifest-sha256=$(shasum -a 256 < "$OUT/manifest.txt" | cut -d' ' -f1)" | tee "$OUT/manifest.line"
step placements
mkdir -p "$OUT/so"
mkso() { # ID ARM: the arm's text x 4 placements (16-byte steps; functions sit on 16-byte lines)
  for z in 0 16 32 48; do
    { printf '__asm__(".text\\n.p2align 6\\n.skip %d,0x90\\n");\n' $z; cat "$OUT/c/$2/$1.c"; } > "$OUT/so/$1.$2.$z.c"
    $CC -O2 -w -shared -fPIC -I "$OUT/c/$2" -o "$OUT/so/$1.$2.$z.so" "$OUT/so/$1.$2.$z.c" || { echo "build failed $1 $2 $z"; return 1; }
  done; }
export -f mkso; export CC OUT
cut -f1 "$OUT/texts.tsv" | while read -r i; do for a in O O2 N; do echo "$i $a"; done; done | xargs -P "$J" -L1 bash -c 'mkso $0 $1' || exit 1
step census
python3 -I -B "$HERE/r67time_prep.py" census > "$OUT/census.log" 2>&1 || { tail -20 "$OUT/census.log"; exit 1; }
grep '^FINDING' "$OUT/census.log" "$OUT/bundle.log" | sed 's/^[^:]*://' > "$OUT/findings.txt"; tail -1 "$OUT/census.log"; echo "findings: $(wc -l < "$OUT/findings.txt" | tr -d ' ') lines in $OUT/findings.txt"
step timing
python3 -I -B "$HERE/r67time_ptime.py" x "$OUT/so" "$OUT/bundle" "$OUT/texts.tsv" "$DRV" "$CPU" 300000 --check || exit 1
python3 -I -B "$HERE/r67time_ptime.py" "$OUT/times.out" "$OUT/so" "$OUT/bundle" "$OUT/texts.tsv" "$DRV" "$CPU" 300000 > "$OUT/ptime.log" 2>&1 || { tail -5 "$OUT/ptime.log"; exit 1; }; tail -1 "$OUT/ptime.log"
step verdict
python3 -I -B "$OUT/in/verdict3.py" --selftest || exit 1
{ cat "$OUT/manifest.line"; echo "census findings (to main; none changes the list): $(wc -l < "$OUT/findings.txt" | tr -d ' ')"; cat "$OUT/findings.txt"
  python3 -I -B "$OUT/in/verdict3.py" "$OUT/times.out" "$OUT/list.tsv"; } > "$OUT/verdict.txt" || exit 1
tail -n 1 "$OUT/verdict.txt"   # the outcome, the job's last line
