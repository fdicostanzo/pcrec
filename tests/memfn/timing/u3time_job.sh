#!/usr/bin/env bash
# 300-kit-u3time: R-64 U3's TIMING by docs/dev/lanes/u3time_rule.md (docs/design/memfn/walk_vector.md rev 4.1 §7.2): KEEP or
# DELETE for each CANDIDATE walk level row. ON (-fmemfn-simd=T) against THE YARDSTICK (-fmemfn-simd=T with the walk's levels
# denied, today's loop as T ships it: review r424 MEASURE-2, ruled R-7), with OFF (no SIMD) and FUNC (the function and no
# level body) REPORTED, never judged, and Y2 (the yardstick again, the null), gcc 15.2 and clang at -O2 and -O3, pinned to
# core 6, every censused machine-code mover. Owner kit (lane r64u3; review fixes lane r64u3fix). TIMING: a quiet-gated window.
# EXPECTED WALL, ONE target per window (rule open choice 8, R-6 item 8) at U3T_PER=3: programs = movers x 5 arms x 35 rounds
#   x 4 cells (gcc, clang x -O2, -O3); this driver times 14 texts, ~0.18 s a program (u2time's Mac plumbing scaled). r424's
#   census of the PER=3 population: x86-64-v3 renders a walk token for 203 rows (~142k programs, ~7.1 h at the top), x86-64
#   for 158 (~111k, ~5.5 h); pcrec-bench rows (reported, never judged: MEASURE-6) come on top and are counted on the box only.
#   EST 25200 s and CAP 36000 s are this arithmetic, NOT a measurement: they are RE-DERIVED on the Linux box at the job's first
#   run (R-7 MEASURE-6), with the bench walk-token count. --dry-run prints this run's own figure from its rows.
#   Plus builds ~15 min (two pcrec builds, ~1,500 pcrec compiles, ~5 x 4 x 200 C compiles at -j16 for the census).
# BUILD STEPS (in its own worktree $M/worktrees/u3time-job at $SHA, detached; removed by nobody: scripts/wtprune takes it):
#   1. make -s -j16 all                                                            (build/pcrec)
#   2. make -s -j16 BUILD_DIR=$OUT/trace CFLAGS="-O2 -g -DPCREC_CAND_TRACE" all    (the trace build: COVERSET, for the texts)
#   3. u3time_bundle.py: OFF / Y-at-T / ON-at-T / FUNC C for the first U3T_PER rows of each (class, shape) of u3time_pop.tsv
#      and all 9 `named` rows, plus pcrec-bench's patterns (read-only); the texts, with per-text counts
#   4. u3time_census.py gcc clang: the TIMED objects, Y vs ON (the movers) and OFF vs Y objdump, the vectorized and size columns
#   5. u3time_run.sh (ROUNDS=35 PERF=1 CPU=6)                                      -> timing/result.tsv (raw); a BAD program is
#      listed and the job goes on to ana, which reads the run as incomplete (VOID, its reason printed: r424 MEASURE-5)
#   6. u3time_ana.py (U3T_Q16, printed)                                           -> verdict.txt (last line VERDICT ...), slower.tsv
# OUTPUT: ${U3T_OUT:-$PCREC_TMPDIR/scratch/u3time}/run-<sha9>-<targets>/ (default /var/tmp/pcrec-pcrec): census.tsv,
#   timing/result.tsv, verdict.txt, slower.tsv, job logs. The job's last line is verdict.txt's: `VERDICT w32=.. w16=.. q16=.. |
#   slower cells N: PATH`. KEEP, DELETE, VOID and NONE still end 0 (they are verdicts, not failures); a broken step ends 1; the
#   boxqueue expect line admits no NONE (a verdict box with no judged mover is a population nobody counted, K35: a red job). The
#   row verdict over the two x86 windows is `u3time_ana.py --conjoin` of their verdict.txt files (the rule's table).
# The rule must be FROZEN at $SHA: `--dry-run` refuses a DRAFT rule (`--dry-run --draft-ok` is the lane's own test only).
# U3T_REPO overrides the repository root (default the Linux dev box's /home/pcrec/projects/pcrec); U3T_TARGETS the targets
# (default "x86-64-v3"; "x86-64" the other window; "armv8-a" with U3T_BOX=mac, the Mac's q16 cells: gcc-16 and clang, no
# taskset, no counters); U3T_PER the rows per (class, shape) (default 3, rule open choice 8); U3T_Q16 judge|report (default
# report: open choice 4, R-3; r424 MEASURE-8); U3T_OUT the output root.
# --smoke (r424 PROCESS, R-7): the job's STANDING SELFTEST, end to end on THIS checkout (no worktree, no SHA, no rule gate):
#   2 rows (U3T_SMOKE_IDS, default "u0001 u0391") -> bundle -> census (-O2) -> run (5 rounds, short samples) -> ana, at the
#   box's own target (the Mac: armv8-a, gcc-16 and clang, U3T_Q16=judge so the judged path runs; Linux: x86-64-v3), and on the
#   Mac also the x86 bundle and census under `clang -target x86_64-apple-macos` (no run: Rosetta times nothing the rule reads).
#   Its figures mean nothing. PASS iff every step ends 0, every census cell holds a mover, and the VERDICT line judges its row
#   (not `-`, not NONE). tests/memfn/timing/run_u3time_smoke.sh runs it bounded.
set -u
SHA=617f9f6295fa9c7dd9d46a3f7c624fb72b4695e1   # the commit timed: U3's kit code + these tools; the FREEZE commit re-pins it
M=${U3T_REPO:-/home/pcrec/projects/pcrec}
BOX=${U3T_BOX:-x86}; PER=${U3T_PER:-3}; Q16=${U3T_Q16:-report}
SMOKE=0; [ "${1:-}" = --smoke ] && { SMOKE=1; [ "$(uname -s)" = Darwin ] && BOX=mac; }
if [ "$BOX" = mac ]; then TGS=${U3T_TARGETS:-armv8-a}; CCS="gcc-16 clang"; J=8; else TGS=${U3T_TARGETS:-x86-64-v3}; CCS="gcc clang"; J=16; fi
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"; export PCREC_TMPDIR
WT=$M/worktrees/u3time-job; TD=tests/memfn/timing; ROUNDS=35; CPU=6
OUT=${U3T_OUT:-${PCREC_TMPDIR}/scratch/u3time}/run-${SHA:0:9}-$(echo $TGS | tr ' ' '+')
EST=25200 CAP=36000
gsh() { git -C "$M" show "$SHA:$1"; }
case "${1:-}" in
  --dry-run)
    git -C "$M" cat-file -e "$SHA^{commit}" 2>/dev/null || { echo "no commit $SHA in $M: git -C $M fetch origin lane/memfn-r64u3 first" >&2; exit 1; }
    for t in $CCS objdump size python3 make; do command -v $t >/dev/null 2>&1 || { echo "no $t on this box" >&2; exit 1; }; done
    case "$Q16" in judge|report) ;; *) echo "U3T_Q16 is judge or report, not $Q16" >&2; exit 1 ;; esac
    if [ "$BOX" != mac ]; then
      [ "$(uname -s)" = Linux ] || { echo "U3T_BOX=$BOX needs the Linux x86 box (U3T_BOX=mac for the Mac's cells)" >&2; exit 1; }
      command -v taskset >/dev/null 2>&1 || { echo "no taskset" >&2; exit 1; }
      gcc --version | head -1 | grep -q ' 15\.2' || { echo "gcc is not 15.2: $(gcc --version | head -1)" >&2; exit 1; }
    fi
    st=$(gsh docs/dev/lanes/u3time_rule.md 2>/dev/null | sed -n 's/^STATUS: \([A-Z]*\).*/\1/p' | head -1)
    [ -n "$st" ] || { echo "no rule file at $SHA" >&2; exit 1; }
    if [ "$st" != FROZEN ] && [ "${2:-}" != --draft-ok ]; then echo "the rule at $SHA is $st, not FROZEN: re-pin SHA to the freeze commit" >&2; exit 1; fi
    [ -e "$OUT/verdict.txt" ] && { echo "$OUT/verdict.txt is there already" >&2; exit 1; }
    if [ -e "$WT" ] && [ "$(git -C "$WT" rev-parse HEAD 2>/dev/null)" != "$(git -C "$M" rev-parse "$SHA")" ]; then
      echo "$WT exists at another commit: scripts/wtprune it first" >&2; exit 1; fi
    dr=${U3T_OUT:-${PCREC_TMPDIR}/scratch/u3time}; mkdir -p "$dr" && d=$(mktemp -d "$dr/dry.XXXXXX") || exit 1
    for f in u2time_lib.py u2p_census.py u3time_pop.tsv u3time_bundle.py u3time_census.py u3time_run.sh u3time_drv.c u3time_ana.py; do
      gsh $TD/$f > "$d/$f" || { echo "no $TD/$f at $SHA" >&2; exit 1; }; done
    bash -n "$d/u3time_run.sh" || exit 1
    python3 -I -B "$d/u3time_ana.py" --selftest > "$d/selftest.txt" || { cat "$d/selftest.txt" >&2; exit 1; }
    n=$(awk -F'\t' -v k="$PER" 'NR>1 {c[$10" "$11]++; if ($10 == "named" || c[$10" "$11] <= k) n++} END {print n+0}' "$d/u3time_pop.tsv")
    bench=$(ls "$(dirname "$M")"/pcrec-bench/bench/*/patterns/*.rx 2>/dev/null | wc -l | tr -d ' ')
    nt=$(echo $TGS | wc -w | tr -d ' ')
    echo "would make worktree $WT at $SHA (detached), build pcrec and the trace build, then in $OUT:"
    echo "  bundle: $n population rows (U3T_PER=$PER) + $bench pcrec-bench patterns (reported) at targets $TGS; census $CCS at -O2 -O3;"
    echo "  time every code mover, ROUNDS=$ROUNDS$( [ "$BOX" = mac ] || echo " PERF=1 CPU=$CPU"); ana (U3T_Q16=$Q16) -> verdict.txt; rule $st; ana selftest: $(tail -1 "$d/selftest.txt")"
    echo "  at most $n x $nt targets x 4 cells x 5 arms x $ROUNDS = $((n * nt * 4 * 5 * ROUNDS)) programs (~$((n * nt * 4 * 5 * ROUNDS * 18 / 100 / 60)) min at 0.18 s; bench rows extra)"
    echo "boxqueue: cap $CAP"; echo "boxqueue: patience none"; echo "boxqueue: est $EST"; echo "boxqueue: idle-ok"
    echo "boxqueue: expect verdict=1 lines=^VERDICT w32=(KEEP|DELETE|VOID|-) w16=(KEEP|DELETE|VOID|-) q16=(KEEP|DELETE|VOID|-)"
    exit 0 ;;
  --ready) [ "$BOX" = mac ] && exit 0
    l=$(cut -d. -f1 /proc/loadavg); if [ "$l" -ge 2 ]; then echo "box not quiet: load $l"; exit 75; fi
    if "$M/scripts/loadshame" --present >/dev/null 2>&1; then exit 0; fi; echo "box not quiet (loadshame --present names a loader)"; exit 75 ;;
esac
step() { echo "== u3time step $1 $(date +%H:%M:%S)"; }
CC1=${CCS%% *}
if [ "$SMOKE" = 1 ]; then
  WT="$(cd "$(dirname "$0")/../../.." && pwd)"; ROUNDS=${U3T_SMOKE_ROUNDS:-5}; Q16=${U3T_Q16:-judge}
  OUT=$(mkdir -p "${U3T_OUT:-${PCREC_TMPDIR}/scratch/u3time-smoke}" && mktemp -d "${U3T_OUT:-${PCREC_TMPDIR}/scratch/u3time-smoke}/smoke.XXXXXX") || exit 1
  export TMPDIR=$OUT/tmp; mkdir -p "$TMPDIR" || exit 1
  echo "u3time smoke: tree $WT, out $OUT, box $BOX, targets $TGS, compilers $CCS, rounds $ROUNDS, U3T_Q16=$Q16"
  step build; make -s -C "$WT" -j$J CC=$CC1 all > "$OUT/build.log" 2>&1 || { tail -20 "$OUT/build.log"; exit 1; }
  step trace; make -s -C "$WT" -j$J CC=$CC1 BUILD_DIR="$OUT/trace" CFLAGS="-O2 -g -DPCREC_CAND_TRACE" all > "$OUT/trace.log" 2>&1 || { tail -20 "$OUT/trace.log"; exit 1; }
  step pop; awk -F'\t' -v ids=" ${U3T_SMOKE_IDS:-u0001 u0391} " 'NR==1 || index(ids, " "$1" ")' "$WT/$TD/u3time_pop.tsv" > "$OUT/pop.tsv"
  [ "$(($(wc -l < "$OUT/pop.tsv") - 1))" -eq "$(echo ${U3T_SMOKE_IDS:-u0001 u0391} | wc -w)" ] || { echo "u3time smoke: a smoke id is not in the population"; exit 1; }
  step bundle; PCREC="$WT/build/pcrec" TRACE="$OUT/trace/pcrec" CC=$CC1 TARGETS="$TGS" J=$J python3 -I -B "$WT/$TD/u3time_bundle.py" "$OUT/pop.tsv" "$OUT/bundle" --no-bench || exit 1
  step census; LEVELS=2 J=$J python3 -I -B "$WT/$TD/u3time_census.py" "$OUT/bundle" "$OUT/census.tsv" $CCS | tee "$OUT/census.log"; [ "${PIPESTATUS[0]}" -eq 0 ] || exit 1
  if grep -E '^u3time_census .* code_moved 0 ' "$OUT/census.log"; then echo "u3time smoke: a census cell holds no mover"; exit 1; fi
  step timing; U3T_GCC=$CC1 ROUNDS=$ROUNDS REPS=1 MIN_NS=200000 bash "$WT/$TD/u3time_run.sh" "$OUT/bundle" "$OUT/census.tsv" "$OUT/timing" | tail -3; rrc=${PIPESTATUS[0]}
  step ana; U3T_Q16=$Q16 python3 -I -B "$WT/$TD/u3time_ana.py" "$OUT/census.tsv" "$OUT/timing/result.tsv" $ROUNDS "$OUT/slower.tsv" "$OUT/bundle/texts.tsv" > "$OUT/verdict.txt" || { cat "$OUT/verdict.txt"; exit 1; }
  xs=""
  if [ "$BOX" = mac ]; then
    step x86-bundle; PCREC="$WT/build/pcrec" TARGETS="x86-64 x86-64-v3" J=$J python3 -I -B "$WT/$TD/u3time_bundle.py" "$OUT/pop.tsv" "$OUT/x86" --no-texts --no-bench || exit 1
    step x86-census; LEVELS=2 J=$J python3 -I -B "$WT/$TD/u3time_census.py" "$OUT/x86" "$OUT/x86-census.tsv" "clang -target x86_64-apple-macos" | tee "$OUT/x86-census.log"; [ "${PIPESTATUS[0]}" -eq 0 ] || exit 1
    if grep -E '^u3time_census .* code_moved 0 ' "$OUT/x86-census.log"; then echo "u3time smoke: an x86 census cell holds no mover"; exit 1; fi
    xs=" + x86 bundle and census (clang -target x86_64-apple-macos)"
  fi
  v=$(tail -n 1 "$OUT/verdict.txt"); lv=$(case "$TGS" in armv8-a) echo q16 ;; x86-64) echo w16 ;; *) echo w32 ;; esac)
  if [ "$rrc" -ne 0 ] || ! echo "$v" | grep -qE "^VERDICT .* $lv=(KEEP|DELETE|VOID)( |\$)"; then
    echo "u3time smoke: FAIL (run rc $rrc; $lv not judged)"; echo "$v"; exit 1; fi
  echo "u3time smoke: PASS bundle -> census -> run -> ana$xs (figures mean nothing: $ROUNDS rounds, 1 sample)"
  echo "$v"
  exit 0
fi
mkdir -p "$OUT" || exit 1; export TMPDIR=$OUT/tmp; mkdir -p "$TMPDIR" || exit 1
step worktree
if [ ! -e "$WT" ]; then git -C "$M" worktree add --detach "$WT" "$SHA" || exit 1; fi
[ "$(git -C "$WT" rev-parse HEAD)" = "$(git -C "$M" rev-parse "$SHA")" ] || { echo "$WT is not at $SHA"; exit 1; }
step build;  make -s -C "$WT" -j$J CC=$CC1 all > "$OUT/build.log" 2>&1 || { tail -20 "$OUT/build.log"; exit 1; }
step trace;  make -s -C "$WT" -j$J CC=$CC1 BUILD_DIR="$OUT/trace" CFLAGS="-O2 -g -DPCREC_CAND_TRACE" all > "$OUT/trace.log" 2>&1 || { tail -20 "$OUT/trace.log"; exit 1; }
step pop;    awk -F'\t' -v k="$PER" 'NR==1 {print; next} {c[$10" "$11]++; if ($10 == "named" || c[$10" "$11] <= k) print}' "$WT/$TD/u3time_pop.tsv" > "$OUT/pop.tsv" || exit 1
step bundle; PCREC="$WT/build/pcrec" TRACE="$OUT/trace/pcrec" CC=$CC1 TARGETS="$TGS" J=$J python3 -I -B "$WT/$TD/u3time_bundle.py" "$OUT/pop.tsv" "$OUT/bundle" || exit 1
step census; J=$J python3 -I -B "$WT/$TD/u3time_census.py" "$OUT/bundle" "$OUT/census.tsv" $CCS || exit 1
step timing; if [ "$BOX" = mac ]; then U3T_GCC=gcc-16 ROUNDS=$ROUNDS bash "$WT/$TD/u3time_run.sh" "$OUT/bundle" "$OUT/census.tsv" "$OUT/timing"
             else ROUNDS=$ROUNDS PERF=1 CPU=$CPU bash "$WT/$TD/u3time_run.sh" "$OUT/bundle" "$OUT/census.tsv" "$OUT/timing"; fi
             echo "u3time_run rc $? (a BAD program is ana's: an incomplete run reads VOID)"
step ana;    U3T_Q16=$Q16 python3 -I -B "$WT/$TD/u3time_ana.py" "$OUT/census.tsv" "$OUT/timing/result.tsv" $ROUNDS "$OUT/slower.tsv" "$OUT/bundle/texts.tsv" > "$OUT/verdict.txt" || exit 1
tail -n 1 "$OUT/verdict.txt"   # the outcome, the job's last line
