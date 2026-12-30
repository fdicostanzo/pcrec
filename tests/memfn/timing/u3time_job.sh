#!/usr/bin/env bash
# 300-kit-u3time: R-64 U3's TIMING by docs/dev/lanes/u3time_rule.md (docs/design/memfn/walk_vector.md rev 4.1 §7.2): KEEP or
# DELETE for each CANDIDATE walk level row. OFF (today's inline walk, the default) against ON (-fmemfn-simd=T), with FUNC (the
# function and no level body: reported, never judged) and OFF2 (OFF again, the null), gcc 15.2 and clang at -O2 and -O3, pinned
# to core 6, every censused machine-code mover. Owner kit (lane r64u3). TIMING: a quiet-gated window.
# EXPECTED WALL ~4 h for ONE target at U3T_PER=3 (est 14400 s; cap 21600 s, over the 1-hour soft limit ON PURPOSE: the rule's
#   35 rounds, one null per cell; rule open choice 8 splits the run into one window per target). Scale: u2time's programs are
#   ~0.13 s (Mac plumbing, 126 programs in 16.7 s); this driver times 14 texts, not 10: ~0.18 s. Programs = movers x 4 arms x 35
#   rounds x 4 cells (gcc, clang x -O2, -O3). At U3T_PER=3 the population is ~191 rows; x86-64-v3 renders a walk token for every
#   walk row (~191 movers: 107k programs = ~5.3 h at the top), x86-64 for the w16 sets only (~134: 75k = ~3.7 h). U3T_PER=6, both
#   targets in one window, is ~300k programs, ~15 h: not one window. --dry-run prints this run's own figure from its rows.
#   Plus builds ~15 min (two pcrec builds, ~1,200 pcrec compiles, ~4 x 4 x 200 C compiles at -j16 for the census).
# BUILD STEPS (in its own worktree $M/worktrees/u3time-job at $SHA, detached; removed by nobody: scripts/wtprune takes it):
#   1. make -s -j16 all                                                            (build/pcrec)
#   2. make -s -j16 BUILD_DIR=$OUT/trace CFLAGS="-O2 -g -DPCREC_CAND_TRACE" all    (the trace build: COVERSET, for the texts)
#   3. u3time_bundle.py: OFF / ON-at-T / FUNC C for the first U3T_PER rows of each (class, shape) of u3time_pop.tsv and all 9 `named` rows, plus
#      pcrec-bench's patterns (read-only); the texts
#   4. u3time_census.py gcc clang: the TIMED objects, OFF vs ON objdump, the vectorized column       -> census.tsv
#   5. u3time_run.sh (ROUNDS=35 PERF=1 CPU=6)                                      -> timing/result.tsv (raw)
#   6. u3time_ana.py                                                               -> verdict.txt (last line VERDICT ...), slower.tsv
# OUTPUT: $PCREC_TMPDIR/scratch/u3time/run-<sha9>-<targets>/ (default /var/tmp/pcrec-pcrec): census.tsv, timing/result.tsv,
#   verdict.txt, slower.tsv, job logs. The job's last line is verdict.txt's: `VERDICT w32=.. w16=.. q16=.. | slower cells N: PATH`.
#   KEEP, DELETE and VOID still end 0 (they are verdicts, not failures); a broken step ends 1.
# The rule must be FROZEN at $SHA: `--dry-run` refuses a DRAFT rule (`--dry-run --draft-ok` is the lane's own test only).
# U3T_REPO overrides the repository root (default the Linux dev box's /home/pcrec/projects/pcrec); U3T_TARGETS the targets
# (default "x86-64-v3"; "x86-64" the other window; "armv8-a" with U3T_BOX=mac, the Mac's q16 cells: gcc-16 and clang, no
# taskset, no counters); U3T_PER the rows per (class, shape) (default 3, rule open choice 8).
set -u
SHA=722dd215133cb9fca494bec9c4fe0791e1362a3f   # the commit timed: U3's kit code + these tools; the FREEZE commit re-pins it
M=${U3T_REPO:-/home/pcrec/projects/pcrec}
BOX=${U3T_BOX:-x86}; PER=${U3T_PER:-3}
if [ "$BOX" = mac ]; then TGS=${U3T_TARGETS:-armv8-a}; CCS="gcc-16 clang"; J=8; else TGS=${U3T_TARGETS:-x86-64-v3}; CCS="gcc clang"; J=16; fi
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"; export PCREC_TMPDIR
OUT=${PCREC_TMPDIR}/scratch/u3time/run-${SHA:0:9}-$(echo $TGS | tr ' ' '+'); export TMPDIR=$OUT/tmp
WT=$M/worktrees/u3time-job; TD=tests/memfn/timing; ROUNDS=35; CPU=6
EST=14400 CAP=21600
gsh() { git -C "$M" show "$SHA:$1"; }
case "${1:-}" in
  --dry-run)
    git -C "$M" cat-file -e "$SHA^{commit}" 2>/dev/null || { echo "no commit $SHA in $M: git -C $M fetch origin lane/memfn-r64u3 first" >&2; exit 1; }
    for t in $CCS objdump size python3 make; do command -v $t >/dev/null 2>&1 || { echo "no $t on this box" >&2; exit 1; }; done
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
    d=$(mktemp -d "${PCREC_TMPDIR}/scratch/u3time-dry.XXXXXX" 2>/dev/null) || { mkdir -p "${PCREC_TMPDIR}/scratch" && d=$(mktemp -d "${PCREC_TMPDIR}/scratch/u3time-dry.XXXXXX"); } || exit 1
    for f in u2time_lib.py u2p_census.py u3time_pop.tsv u3time_bundle.py u3time_census.py u3time_run.sh u3time_drv.c u3time_ana.py; do
      gsh $TD/$f > "$d/$f" || { echo "no $TD/$f at $SHA" >&2; exit 1; }; done
    bash -n "$d/u3time_run.sh" || exit 1
    python3 -I -B "$d/u3time_ana.py" --selftest > "$d/selftest.txt" || { cat "$d/selftest.txt" >&2; exit 1; }
    n=$(awk -F'\t' -v k="$PER" 'NR>1 {c[$10" "$11]++; if ($10 == "named" || c[$10" "$11] <= k) n++} END {print n+0}' "$d/u3time_pop.tsv")
    bench=$(ls "$(dirname "$M")"/pcrec-bench/bench/*/patterns/*.rx 2>/dev/null | wc -l | tr -d ' ')
    nt=$(echo $TGS | wc -w | tr -d ' ')
    echo "would make worktree $WT at $SHA (detached), build pcrec and the trace build, then in $OUT:"
    echo "  bundle: $n population rows (U3T_PER=$PER) + $bench pcrec-bench patterns at targets $TGS; census $CCS at -O2 -O3;"
    echo "  time every code mover, ROUNDS=$ROUNDS$( [ "$BOX" = mac ] || echo " PERF=1 CPU=$CPU"); ana -> verdict.txt; rule $st; ana selftest: $(tail -1 "$d/selftest.txt")"
    echo "  at most $n x $nt targets x 4 cells x 4 arms x $ROUNDS = $((n * nt * 4 * 4 * ROUNDS)) programs (~$((n * nt * 4 * 4 * ROUNDS * 18 / 100 / 60)) min at 0.18 s; bench rows extra)"
    echo "boxqueue: cap $CAP"; echo "boxqueue: patience none"; echo "boxqueue: est $EST"; echo "boxqueue: idle-ok"
    echo "boxqueue: expect verdict=1 lines=^VERDICT w32=(KEEP|DELETE|VOID|-) w16=(KEEP|DELETE|VOID|-) q16=(KEEP|DELETE|VOID|-)"
    exit 0 ;;
  --ready) [ "$BOX" = mac ] && exit 0
    l=$(cut -d. -f1 /proc/loadavg); if [ "$l" -ge 2 ]; then echo "box not quiet: load $l"; exit 75; fi
    if "$M/scripts/loadshame" --present >/dev/null 2>&1; then exit 0; fi; echo "box not quiet (loadshame --present names a loader)"; exit 75 ;;
esac
mkdir -p "$OUT" "$TMPDIR" || exit 1
step() { echo "== u3time step $1 $(date +%H:%M:%S)"; }
step worktree
if [ ! -e "$WT" ]; then git -C "$M" worktree add --detach "$WT" "$SHA" || exit 1; fi
[ "$(git -C "$WT" rev-parse HEAD)" = "$(git -C "$M" rev-parse "$SHA")" ] || { echo "$WT is not at $SHA"; exit 1; }
CC1=${CCS%% *}
step build;  make -s -C "$WT" -j$J CC=$CC1 all > "$OUT/build.log" 2>&1 || { tail -20 "$OUT/build.log"; exit 1; }
step trace;  make -s -C "$WT" -j$J CC=$CC1 BUILD_DIR="$OUT/trace" CFLAGS="-O2 -g -DPCREC_CAND_TRACE" all > "$OUT/trace.log" 2>&1 || { tail -20 "$OUT/trace.log"; exit 1; }
step pop;    awk -F'\t' -v k="$PER" 'NR==1 {print; next} {c[$10" "$11]++; if ($10 == "named" || c[$10" "$11] <= k) print}' "$WT/$TD/u3time_pop.tsv" > "$OUT/pop.tsv" || exit 1
step bundle; PCREC="$WT/build/pcrec" TRACE="$OUT/trace/pcrec" CC=$CC1 TARGETS="$TGS" J=$J python3 -I -B "$WT/$TD/u3time_bundle.py" "$OUT/pop.tsv" "$OUT/bundle" || exit 1
step census; J=$J python3 -I -B "$WT/$TD/u3time_census.py" "$OUT/bundle" "$OUT/census.tsv" $CCS || exit 1
step timing; if [ "$BOX" = mac ]; then U3T_GCC=gcc-16 ROUNDS=$ROUNDS bash "$WT/$TD/u3time_run.sh" "$OUT/bundle" "$OUT/census.tsv" "$OUT/timing" || exit 1
             else ROUNDS=$ROUNDS PERF=1 CPU=$CPU bash "$WT/$TD/u3time_run.sh" "$OUT/bundle" "$OUT/census.tsv" "$OUT/timing" || exit 1; fi
step ana;    python3 -I -B "$WT/$TD/u3time_ana.py" "$OUT/census.tsv" "$OUT/timing/result.tsv" $ROUNDS "$OUT/slower.tsv" > "$OUT/verdict.txt" || exit 1
tail -n 1 "$OUT/verdict.txt"   # the outcome, the job's last line
