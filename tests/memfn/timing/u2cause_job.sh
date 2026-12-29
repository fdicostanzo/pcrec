#!/usr/bin/env bash
# 300-kit-u2cause: the CAUSE of R-64 U2's x86 losses, by docs/dev/lanes/u2cause_rule.md (D233: a loss carries its cause, checked by
# changing one thing). Times OLD, NEW, OLD2 (the null) and the one-change variants NG (H1: the entry guard, a test-side rewrite of
# NEW's artifact) and OLDA/NEWA (H2: both built with -falign-loops=64 -falign-jumps=64) on the U2 run's losing cells at gcc 15.2 -O2
# and clang -O2, pinned to core 6, and objdumps every arm (gcc's x86 code, which the Mac cannot make). Owner kit (lane u2cause).
# TIMING: a quiet-gated window, the same as 300-kit-u2time.
# EXPECTED WALL ~25 min (est 1500 s; cap 3600 s). Scale: the Mac plumbing run of this job, 412 programs a round (80 rows; gcc 4 or
#   6 arms, clang 4; each on the 1 to 6 texts its cells name) at ~0.09 s = ~37 s a round at the figure's 1 ms x 5 samples; ROUNDS=25
#   is ~15.5 min; 300-kit-u2time's own scale (23,310 programs in its 49-min run, 0.11 s each) gives the same order. Builds ~8 min
#   (two pcrec builds at -j16, the bundle's 80 rows and their texts, ~420 C compiles).
# BUILD STEPS (in its own worktree $M/worktrees/u2cause-job at $SHA, detached; removed by nobody: scripts/wtprune takes it):
#   1. make -s -j16 all                                                      (build/pcrec, gcc 15.2)
#   2. make -s -j16 BUILD_DIR=$OUT/trace CFLAGS="-O2 -g -DPCREC_CAND_TRACE" all   (the trace build: COVERSET, for the made texts)
#   3. u2time_bundle.py over u2cause_pop.tsv --no-bench (its 2 bench rows are IN the population): OLD/NEW C, loopmend's texts
#   4. u2cause_build.py gcc clang: the NG text, every arm's object, its objdump (dis/), census.tsv
#   5. u2cause_run.sh (ROUNDS=25 PERF=1 CPU=6)                              -> timing/result.tsv (raw)
#   6. u2cause_ana.py                                                        -> verdict.txt (last line VERDICT ...)
# OUTPUT: $PCREC_TMPDIR/scratch/u2cause/run-<sha9>/ (default /var/tmp/pcrec-pcrec): census.tsv, dis.tgz (every arm's x86 code),
#   timing/result.tsv, verdict.txt, job logs. The job's last line is verdict.txt's: `VERDICT H1-gcc <state> ...; H1-clang <state>
#   ...; H2-gcc <state> ... | null max X% | judged N`, or `VERDICT VOID <why>`. Every VERDICT ends 0; a broken step ends 1.
# The rule must be FROZEN at $SHA: `--dry-run` refuses a DRAFT rule (`--dry-run --draft-ok` is the lane's own test only).
# U2C_REPO overrides the repository root for that test (default the Linux dev box's /home/pcrec/projects/pcrec).
set -u
SHA=92fcf367066b8ffdfc80bad844d802ab6020295e   # the commit timed: U2's code (6ca3c31b9's src) + these tools + the FROZEN rule; the FREEZE commit re-pins it
M=${U2C_REPO:-/home/pcrec/projects/pcrec}
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"; export PCREC_TMPDIR
OUT=$PCREC_TMPDIR/scratch/u2cause/run-${SHA:0:9}; export TMPDIR=$OUT/tmp
WT=$M/worktrees/u2cause-job; TD=tests/memfn/timing; ROUNDS=25; CPU=6
EST=1500 CAP=3600
TOOLS="u2time_lib.py u2time_bundle.py u2time_census.py u2time_drv.c u2cause_pop.tsv u2cause_cells.tsv u2cause_variant.py u2cause_build.py u2cause_run.sh u2cause_ana.py"
gsh() { git -C "$M" show "$SHA:$1"; }
case "${1:-}" in
  --dry-run)
    git -C "$M" cat-file -e "$SHA^{commit}" 2>/dev/null || { echo "no commit $SHA in $M: git -C $M fetch origin lane/memfn-r64u2 first" >&2; exit 1; }
    for t in gcc clang objdump size python3 make; do command -v $t >/dev/null 2>&1 || { echo "no $t on this box" >&2; exit 1; }; done
    if [ "$(uname -s)" = Linux ]; then
      command -v taskset >/dev/null 2>&1 || { echo "no taskset" >&2; exit 1; }
      gcc -dumpfullversion | grep -qx '15\.2\.0' || { echo "gcc is not 15.2.0 (the cells' gcc-15.2.0): $(gcc -dumpfullversion)" >&2; exit 1; }
      clang -dumpversion | grep -qx '21\.1\.8' || { echo "clang is not 21.1.8 (the cells' clang-21.1.8): $(clang -dumpversion)" >&2; exit 1; }
    fi
    st=$(gsh docs/dev/lanes/u2cause_rule.md 2>/dev/null | sed -n 's/^STATUS: \([A-Z]*\).*/\1/p' | head -1)
    [ -n "$st" ] || { echo "no rule file at $SHA" >&2; exit 1; }
    if [ "$st" != FROZEN ] && [ "${2:-}" != --draft-ok ]; then echo "the rule at $SHA is $st, not FROZEN: re-pin SHA to the freeze commit" >&2; exit 1; fi
    [ -e "$OUT/verdict.txt" ] && { echo "$OUT/verdict.txt is there already" >&2; exit 1; }
    if [ -e "$WT" ] && [ "$(git -C "$WT" rev-parse HEAD 2>/dev/null)" != "$(git -C "$M" rev-parse "$SHA")" ]; then
      echo "$WT exists at another commit: scripts/wtprune it first" >&2; exit 1; fi
    mkdir -p "$PCREC_TMPDIR/scratch/u2cause" || exit 1
    d=$(mktemp -d "$PCREC_TMPDIR/scratch/u2cause/dry.XXXXXX") || exit 1
    for f in $TOOLS; do gsh $TD/$f > "$d/$f" || { echo "no $TD/$f at $SHA" >&2; exit 1; }; done
    bash -n "$d/u2cause_run.sh" || exit 1
    python3 -I -B "$d/u2cause_ana.py" --selftest > "$d/selftest.txt" || { cat "$d/selftest.txt" >&2; exit 1; }
    python3 -I -B "$d/u2cause_variant.py" --selftest > "$d/vselftest.txt" || { cat "$d/vselftest.txt" >&2; exit 1; }
    n=$(($(wc -l < "$d/u2cause_pop.tsv") - 1)); c=$(($(wc -l < "$d/u2cause_cells.tsv") - 1))
    echo "would make worktree $WT at $SHA (detached), build pcrec and the trace build, then in $OUT:"
    echo "  bundle: $n population rows (no pcrec-bench read); $c cells; arms OLD NEW OLD2 NG (+ OLDA NEWA on gcc rows with a P cell); objdump every arm;"
    echo "  time ROUNDS=$ROUNDS PERF=1 CPU=$CPU; ana -> verdict.txt; rule $st; $(tail -1 "$d/selftest.txt"); $(tail -1 "$d/vselftest.txt")"
    echo "boxqueue: cap $CAP"; echo "boxqueue: patience none"; echo "boxqueue: est $EST"; echo "boxqueue: idle-ok"
    echo "boxqueue: expect verdict=1 lines=^VERDICT (VOID|H1-gcc) "
    exit 0 ;;
  --ready) l=$(cut -d. -f1 /proc/loadavg); if [ "$l" -ge 2 ]; then echo "box not quiet: load $l"; exit 75; fi
    if "$M/scripts/loadshame" --present >/dev/null 2>&1; then exit 0; fi; echo "box not quiet (loadshame --present names a loader)"; exit 75 ;;
esac
mkdir -p "$OUT" "$TMPDIR" || exit 1
step() { echo "== u2cause step $1 $(date +%H:%M:%S)"; }
step worktree
if [ ! -e "$WT" ]; then git -C "$M" worktree add --detach "$WT" "$SHA" || exit 1; fi
[ "$(git -C "$WT" rev-parse HEAD)" = "$(git -C "$M" rev-parse "$SHA")" ] || { echo "$WT is not at $SHA"; exit 1; }
step build;  make -s -C "$WT" -j16 all > "$OUT/build.log" 2>&1 || { tail -20 "$OUT/build.log"; exit 1; }
step trace;  make -s -C "$WT" -j16 BUILD_DIR="$OUT/trace" CFLAGS="-O2 -g -DPCREC_CAND_TRACE" all > "$OUT/trace.log" 2>&1 || { tail -20 "$OUT/trace.log"; exit 1; }
step bundle; PCREC="$WT/build/pcrec" TRACE="$OUT/trace/pcrec" CC=gcc J=16 python3 -I -B "$WT/$TD/u2time_bundle.py" "$WT/$TD/u2cause_pop.tsv" "$OUT/bundle" --no-bench || exit 1
step arms;   J=16 python3 -I -B "$WT/$TD/u2cause_build.py" "$OUT/bundle" "$WT/$TD/u2cause_cells.tsv" "$OUT/census.tsv" gcc clang || exit 1
tar -C "$OUT/bundle" -czf "$OUT/dis.tgz" dis || exit 1
step timing; ROUNDS=$ROUNDS PERF=1 CPU=$CPU bash "$WT/$TD/u2cause_run.sh" "$OUT/bundle" "$WT/$TD/u2cause_cells.tsv" "$OUT/census.tsv" "$OUT/timing" || exit 1
step ana;    python3 -I -B "$WT/$TD/u2cause_ana.py" "$WT/$TD/u2cause_cells.tsv" "$OUT/census.tsv" "$OUT/timing/result.tsv" $ROUNDS > "$OUT/verdict.txt" || exit 1
tail -n 1 "$OUT/verdict.txt"   # the outcome, the job's last line
