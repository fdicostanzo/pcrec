#!/usr/bin/env bash
# 300-kit-u2time: R-64 U2's x86 TIMING by docs/dev/lanes/u2time_rule.md (docs/design/memfn/walk_vector.md §7.1): OLD (the walk
# inline, --memfn=no-walk-vector) against NEW (the wrapped walk, the default) and OLD2 (OLD again, the null), gcc 15.2 and clang
# at -O2 and -O3, pinned to core 6, every censused machine-code mover. Owner kit (lane u2time). TIMING: a quiet-gated window.
# EXPECTED WALL ~60 min (est 3600 s; cap 10800 s, over the 1-hour soft limit ON PURPOSE: one window, one null per cell, and
#   the rule's 35 rounds, open choice 1). Scale: loopmend, 7,140 programs of ~0.11 s = 13 min (290-loopmend-timing); the Mac
#   plumbing run here, 126 programs in 16.7 s (0.13 s). Programs = movers x 3 x 35: at the Mac census's share (gcc 99 of 606
#   per level, clang 12) that is 222 movers = 23,310 programs = ~45 min; if x86 gcc moves twice the Mac's, ~85 min. Plus
#   builds ~10 min (two pcrec builds, ~1,250 pcrec compiles, ~7,300 C compiles at -j16 for the census).
# BUILD STEPS (in its own worktree $M/worktrees/u2time-job at $SHA, detached; removed by nobody: scripts/wtprune takes it):
#   1. make -s -j16 all                                                      (build/pcrec, gcc 15.2)
#   2. make -s -j16 BUILD_DIR=$OUT/trace CFLAGS="-O2 -g -DPCREC_CAND_TRACE" all   (the trace build: COVERSET, for the texts)
#   3. u2time_bundle.py: OLD/NEW C for every row (u2time_pop.tsv + pcrec-bench's patterns, read-only), loopmend's texts
#   4. u2time_census.py gcc clang (OLD2=1): the TIMED objects, OLD vs NEW objdump, the vectorized column  -> census.tsv
#   5. u2time_run.sh (ROUNDS=35 PERF=1 CPU=6)                               -> timing/result.tsv (raw)
#   6. u2time_ana.py                                                         -> verdict.txt (last line VERDICT ...), slower.tsv
# OUTPUT: $PCREC_TMPDIR/scratch/u2time/run-<sha7>/ (default /var/tmp/pcrec-pcrec): census.tsv, timing/result.tsv, verdict.txt,
#   slower.tsv, job logs. The job's last line is verdict.txt's last line: `VERDICT LAND|HOLD|VOID ... | slower cells N: PATH`.
#   HOLD and VOID still end 0 (they are verdicts, not failures); a broken step ends 1.
# The rule must be FROZEN at $SHA: `--dry-run` refuses a DRAFT rule (`--dry-run --draft-ok` is the lane's own test only).
# U2T_REPO overrides the repository root for that test (default the Linux dev box's /home/pcrec/projects/pcrec).
set -u
SHA=d2f59a3392747cfab58f197e6988537262f39fa6   # the commit timed: the U2 code (2ec23723d's src) + these tools; the FREEZE commit re-pins it
M=${U2T_REPO:-/home/pcrec/projects/pcrec}
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"; export PCREC_TMPDIR
OUT=$PCREC_TMPDIR/scratch/u2time/run-${SHA:0:9}; export TMPDIR=$OUT/tmp
WT=$M/worktrees/u2time-job; TD=tests/memfn/timing; ROUNDS=35; CPU=6
EST=3600 CAP=10800
gsh() { git -C "$M" show "$SHA:$1"; }
case "${1:-}" in
  --dry-run)
    git -C "$M" cat-file -e "$SHA^{commit}" 2>/dev/null || { echo "no commit $SHA in $M: git -C $M fetch origin lane/memfn-r64u2 first" >&2; exit 1; }
    for t in gcc clang objdump size python3 make; do command -v $t >/dev/null 2>&1 || { echo "no $t on this box" >&2; exit 1; }; done
    if [ "$(uname -s)" = Linux ]; then
      command -v taskset >/dev/null 2>&1 || { echo "no taskset" >&2; exit 1; }
      gcc --version | head -1 | grep -q ' 15\.2' || { echo "gcc is not 15.2: $(gcc --version | head -1)" >&2; exit 1; }
    fi
    st=$(gsh docs/dev/lanes/u2time_rule.md 2>/dev/null | sed -n 's/^STATUS: \([A-Z]*\).*/\1/p' | head -1)
    [ -n "$st" ] || { echo "no rule file at $SHA" >&2; exit 1; }
    if [ "$st" != FROZEN ] && [ "${2:-}" != --draft-ok ]; then echo "the rule at $SHA is $st, not FROZEN: re-pin SHA to the freeze commit" >&2; exit 1; fi
    [ -e "$OUT/verdict.txt" ] && { echo "$OUT/verdict.txt is there already" >&2; exit 1; }
    if [ -e "$WT" ] && [ "$(git -C "$WT" rev-parse HEAD 2>/dev/null)" != "$(git -C "$M" rev-parse "$SHA")" ]; then
      echo "$WT exists at another commit: scripts/wtprune it first" >&2; exit 1; fi
    d=$(mktemp -d "${PCREC_TMPDIR}/scratch/u2time-dry.XXXXXX" 2>/dev/null) || { mkdir -p "$PCREC_TMPDIR/scratch" && d=$(mktemp -d "$PCREC_TMPDIR/scratch/u2time-dry.XXXXXX"); } || exit 1
    for f in u2time_lib.py u2time_ana.py u2time_pop.tsv u2time_run.sh u2time_drv.c u2time_bundle.py u2time_census.py; do gsh $TD/$f > "$d/$f" || { echo "no $TD/$f at $SHA" >&2; exit 1; }; done
    bash -n "$d/u2time_run.sh" || exit 1
    python3 -I -B "$d/u2time_ana.py" --selftest > "$d/selftest.txt" || { cat "$d/selftest.txt" >&2; exit 1; }
    n=$(($(wc -l < "$d/u2time_pop.tsv") - 1))
    bench=$(ls "$(dirname "$M")"/pcrec-bench/bench/*/patterns/*.rx 2>/dev/null | wc -l | tr -d ' ')
    echo "would make worktree $WT at $SHA (detached), build pcrec and the trace build, then in $OUT:"
    echo "  bundle: $n population rows + $bench pcrec-bench patterns; census gcc clang at -O2 -O3 (OLD2=1);"
    echo "  time every code mover, ROUNDS=$ROUNDS PERF=1 CPU=$CPU; ana -> verdict.txt; rule $st; ana selftest: $(tail -1 "$d/selftest.txt")"
    echo "boxqueue: cap $CAP"; echo "boxqueue: patience none"; echo "boxqueue: est $EST"; echo "boxqueue: idle-ok"
    echo "boxqueue: expect verdict=1 lines=^VERDICT (LAND|HOLD|VOID) "
    exit 0 ;;
  --ready) l=$(cut -d. -f1 /proc/loadavg); if [ "$l" -ge 2 ]; then echo "box not quiet: load $l"; exit 75; fi
    if "$M/scripts/loadshame" --present >/dev/null 2>&1; then exit 0; fi; echo "box not quiet (loadshame --present names a loader)"; exit 75 ;;
esac
mkdir -p "$OUT" "$TMPDIR" || exit 1
step() { echo "== u2time step $1 $(date +%H:%M:%S)"; }
step worktree
if [ ! -e "$WT" ]; then git -C "$M" worktree add --detach "$WT" "$SHA" || exit 1; fi
[ "$(git -C "$WT" rev-parse HEAD)" = "$(git -C "$M" rev-parse "$SHA")" ] || { echo "$WT is not at $SHA"; exit 1; }
step build;  make -s -C "$WT" -j16 all > "$OUT/build.log" 2>&1 || { tail -20 "$OUT/build.log"; exit 1; }
step trace;  make -s -C "$WT" -j16 BUILD_DIR="$OUT/trace" CFLAGS="-O2 -g -DPCREC_CAND_TRACE" all > "$OUT/trace.log" 2>&1 || { tail -20 "$OUT/trace.log"; exit 1; }
step bundle; PCREC="$WT/build/pcrec" TRACE="$OUT/trace/pcrec" CC=gcc J=16 python3 -I -B "$WT/$TD/u2time_bundle.py" "$WT/$TD/u2time_pop.tsv" "$OUT/bundle" || exit 1
step census; J=16 OLD2=1 python3 -I -B "$WT/$TD/u2time_census.py" "$OUT/bundle" "$OUT/census.tsv" gcc clang || exit 1
step timing; ROUNDS=$ROUNDS PERF=1 CPU=$CPU bash "$WT/$TD/u2time_run.sh" "$OUT/bundle" "$OUT/census.tsv" "$OUT/timing" || exit 1
step ana;    python3 -I -B "$WT/$TD/u2time_ana.py" "$OUT/bundle/rows.tsv" "$OUT/census.tsv" "$OUT/timing/result.tsv" $ROUNDS "$OUT/slower.tsv" > "$OUT/verdict.txt" || exit 1
tail -n 1 "$OUT/verdict.txt"   # the outcome, the job's last line
