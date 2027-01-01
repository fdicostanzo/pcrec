#!/usr/bin/env bash
# copyrun.sh OUTDIR -- R-71's copy proof, DERIVED from R-70's r70_evidence/time/copyrun.sh (r444 TIMING-3's proof): each leg job, COPIED where boxqueue puts it ($Q/.incoming/NAME.PID for the
# add-time --dry-run, $Q/running/NAME/job for the run), run from $Q/.work, finds everything it reads.
# The only line changed in the copy is the tree literal T (to this checkout; diff printed), since the pinned T is the
# Linux dev box's. Stage 1: --smoke (paths, compiler, shas) and --dry-run (must refuse ONLY for the freeze: "not FROZEN").
# Stage 2: a freeze SIMULATED in the copy (RULE -> a scratch copy whose first line says FROZEN, the shas and NOT_BEFORE
# filled): --dry-run must print the queue's declarations. Stage 3 (Linux only, boxqueue's own box): the REAL
# `boxqueue add --no-start` of that copy into a scratch queue. Then the FROZEN token test (TIMING-10) on six first lines.
# Writes only under OUTDIR (the jobs' O, /var/tmp/pcrec-pcrec/scratch/r71time, is only tested for a times.tsv, never
# written). No clock is read (NOT_BEFORE is checked for its form only), no program is run, no figure exists. ~5 s.
set -u
S=${1:?usage: copyrun.sh OUTDIR}; mkdir -p "$S"
D=$(cd "$(dirname "$0")" && pwd); W=$(cd "$D/../../../../.." && pwd)   # this proof script is run in place, never queued
fail=0; ok() { echo "copyrun: ok   $*"; }; bad() { echo "copyrun: FAIL $*"; fail=1; }
s256() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }
for L in gcc clang; do
  case $L in gcc) J=110-main-r71time-gcc; inc=$S/q/.incoming/$J.$$ ;; clang) J=111-main-r71time-clang; inc=$S/q/running/$J/job ;; esac
  mkdir -p "$(dirname "$inc")" "$S/q/.work"
  sed "s#^T=/home/pcrec/projects/pcrec/worktrees/r71\$#T=$W#" "$D/$J.job" > "$inc"; chmod +x "$inc"
  n=$(diff "$D/$J.job" "$inc" | grep -c '^[<>]'); want=2; [ "$W" = /home/pcrec/projects/pcrec/worktrees/r71 ] && want=0   # on the Linux box at T itself the copy is verbatim
  [ "$n" = $want ] && ok "$L copy differs from the committed job in $n lines (the T line only, or none at T)" || bad "$L copy differs in $n lines"
  out=$( (cd "$S/q/.work" && PCREC_TMPDIR=$S/out "$inc" --smoke) 2>&1 ); rc=$?; echo "$out" | sed 's/^/    /'
  [ $rc = 0 ] && echo "$out" | grep -q "leg $L " && ok "$L --smoke from $inc" || bad "$L --smoke rc=$rc"
  out=$( (cd "$S/q/.work" && PCREC_TMPDIR=$S/out "$inc" --dry-run) 2>&1 ); rc=$?
  [ $rc = 1 ] && [ "$out" = "r71time: the rule is not FROZEN (its first line)" ] && ok "$L --dry-run refuses for the freeze only" || bad "$L --dry-run: rc=$rc $out"
  # stage 2: the freeze simulated in the copy
  fr=$S/frozen_rule.md; { echo "# r71time: the reading rule for R-71's hinted rotated walk (FROZEN, simulated by copyrun)"; tail -n +2 "$W/docs/dev/lanes/r71time_rule.md"; } > "$fr"
  sed -e "s#^RULE=.*#RULE=$fr#" -e "s#^RULE_SHA=PINNED-AT-FREEZE#RULE_SHA=$(s256 "$fr")#" \
      -e "s#^POP_SHA=PINNED-AT-FREEZE#POP_SHA=$(s256 "$D/pop.tsv")#" -e "s#^NOT_BEFORE=PINNED-AT-FREEZE#NOT_BEFORE=2026-12-31T21:00#" "$inc" > "$inc.f"
  chmod +x "$inc.f"; mv "$inc.f" "$inc"
  out=$( (cd "$S/q/.work" && PCREC_TMPDIR=$S/out "$inc" --dry-run) 2>&1 ); rc=$?; echo "$out" | sed 's/^/    /'
  [ $rc = 0 ] && echo "$out" | grep -q "^boxqueue: expect parts=3 lines=^(pre $L COMPLETE rows \[0-9\]+ answers-fail 0 .*|build $L COMPLETE" && echo "$out" | grep -q '^boxqueue: not-before 2026-12-31T21:00$' \
    && echo "$out" | grep -q "into /var/tmp/pcrec-pcrec/scratch/r71time/$L\$" && ok "$L --dry-run (freeze simulated) declares" || bad "$L --dry-run (freeze simulated) rc=$rc"
  # stage 3: the REAL `boxqueue add` (its own copy to .incoming, its dry-run, its declaration parser) into a SCRATCH queue
  # (PCREC_BOXQUEUE_DIR: no runner, no monitor, no inbox import), --no-start; the queued copy is then cancelled
  cp "$inc" "$S/sim-r71time-$L.job"
  if [ "$(uname -s)" != Linux ]; then echo "copyrun: SKIP $L real boxqueue add: boxqueue needs flock(1) and /proc (Linux); run this script on the Linux box"; continue; fi
  out=$(PCREC_BOXQUEUE_DIR=$S/realq PCREC_TMPDIR=$S/out bash "$W/scripts/boxqueue" add --prio 50 --owner kit --no-start "$S/sim-r71time-$L.job" 2>&1); rc=$?
  echo "$out" | sed 's/^/    /'
  [ $rc = 0 ] && echo "$out" | grep -q "^boxqueue: queued 50-kit-sim-r71time-$L " && ok "$L real boxqueue add (scratch queue) accepts it" || bad "$L real boxqueue add rc=$rc"
  PCREC_BOXQUEUE_DIR=$S/realq bash "$W/scripts/boxqueue" cancel "kit-sim-r71time-$L" >/dev/null 2>&1 || PCREC_BOXQUEUE_DIR=$S/realq bash "$W/scripts/boxqueue" cancel "50-kit-sim-r71time-$L" >/dev/null 2>&1 || true
done
# TIMING-10: the first-line FROZEN test, by the job's own function (extracted from the gcc file, not retyped)
eval "$(grep '^frozen()' "$D/110-main-r71time-gcc.job")"
t() { printf '%s\n' "$2" > "$S/line.md"; RULE=$S/line.md; if frozen; then g=yes; else g=no; fi
      [ "$g" = "$1" ] && ok "frozen=$g: $2" || bad "frozen=$g (want $1): $2"; }
t no  "# r71time: the reading rule for R-71's hinted rotated walk (DRAFT, NOT frozen; the manager freezes it after r451)"
t no  "# r71time (DRAFT, NOT FROZEN)"
t no  "# r71time UNFROZEN"
t no  "# r71time: FROZENISH"
t yes "# r71time: the reading rule for R-71's hinted rotated walk (FROZEN 2027-01-01T02:30, the manager)"
t yes "# r71time: the reading rule **FROZEN**"
echo "copyrun: $([ $fail = 0 ] && echo PASS || echo FAIL)"; exit $fail
