#!/bin/bash
# b8_cells.sh TREE OUT -- U3 3d-B BUILD PLAN B-8 (lane u3bb): the six FASTER
# cell-regimes the handoff row moves with no figure, measured at the built tip
# with u3slow's counter harness (docs/dev/lanes/u3slow_evidence/scripts:
# drv.c, run_cell.sh's perf stat line): twin-relative cycles, pinned core
# (CORE, default 5), nice 19, under scripts/watchdog. Arms: twin (build/pcrec),
# lever (build/pcrec-harness --harness=product; -fno-rev-end for end-lb-c-z),
# and BASE, the same lever at main edac5b629 (BASE_HARNESS), so the move is
# read on one box in one window. Answers: every arm's output diffed against
# the twin (an ANSWER DIFF line is RED). `scripts/loadshame --present` is
# recorded first (the box is shared). Output: OUT/b8.tsv, OUT/loadshame.txt.
# Lane u3bbfix (review r208 CONTRACT-2 ruling) adds the seventh cell,
# `(?<=ab)a*` (the scan-edge mover class: an unbounded head on a primed
# `handoff` machine; x1.63 instructions at c935b3e90, BASE's after the fix).
set -u
TREE=$1; OUT=$2
BASE_HARNESS=${BASE_HARNESS:-/var/tmp/pcrec-pcrec/scratch/u3bb/base-harness}
U=$TREE/docs/dev/lanes/u3slow_evidence/scripts
B=/home/pcrec/projects/pcrec-bench/bench
mkdir -p "$OUT/art" "$OUT/bin" "$OUT/perf"
"$TREE/scripts/loadshame" --present > "$OUT/loadshame.txt" 2>&1; echo "loadshame rc=$?" >> "$OUT/loadshame.txt"
LS=$(ls $B/lookflip/subjects/*.bin); LT=$(ls $B/lookflip/throughput/*.bin)
SS=$(ls $B/syntax/subjects/*.bin); US=$(ls $B/utf8/subjects/*.bin)
# cell|pattern|compile flags|mode|iters|run flag|subjects
ROWS=(
$'grow-lb-ab64\t(?<=ab{64})b*\t-\tsearch\t20000\t-\tLS'
$'end-lb-c-z\t(?<=ab)c*\\z\t-fno-rev-end\tsearch\t20000\t-\tLS'
$'asr-lb-varwidth\t(?<=a|é)x\t-e utf8\tsearch\t20000\t--utf8\tUS'
$'asr-lb-neg\t(?<!日)本\t-e utf8\tsearch\t20000\t--utf8\tUS'
$'lkb-neg\t(?<!item )done\t-\tsearch\t20000\t-\tSS'
$'grow-lb-a300\t(?<=a{300})c+\t-\tfindall\t3\t-\tLT'
$'edge-lb-ab-astar\t(?<=ab)a*\t-\tfindall\t3\t-\tLT'
)
out=$OUT/b8.tsv
printf 'cell\tarm\tmode\titers\tinstructions\tcycles\tbranch_misses\tnext\trc\n' > "$out"
for r in "${ROWS[@]}"; do
  IFS=$'\t' read -r cell pat cf mode iters rf sv <<<"$r"
  [ "$cf" = - ] && cf=""; [ "$rf" = - ] && rf=""
  subs=${!sv}
  for arm in twin lever base; do
    case $arm in
      twin)  cmd=("$TREE/build/pcrec") ;;
      lever) cmd=("$TREE/build/pcrec-harness" --harness=product) ;;
      base)  cmd=("$BASE_HARNESS" --harness=product) ;;
    esac
    a=$OUT/art/${arm}_$cell
    # shellcheck disable=SC2086
    "${cmd[@]}" -p rx -fcomments --warn-emit-bytes=1 --features all $cf -o $a.c --pattern "$pat" 2>$a.err ||
      { printf '%s\t%s\tCOMPILE-FAIL\n' "$cell" "$arm" >> "$out"; continue; }
    next=$(grep -o 'define RX_DFA_PREFILTER "[^"]*"' $a.c | cut -d'"' -f2)
    [ -n "$next" ] || next=$(grep -o 'define RX_ENGINE "[^"]*"' $a.c | cut -d'"' -f2)
    bin=$OUT/bin/${arm}_$cell
    gcc -O2 -w -include $a.h -o $bin $U/drv.c $a.c 2>$a.gcc || { printf '%s\t%s\tBUILD-FAIL\n' "$cell" "$arm" >> "$out"; continue; }
    p=$OUT/perf/${arm}_$cell
    "$TREE/scripts/watchdog" -S b8-$arm-$cell -s 600 -m 2g -- \
      taskset -c ${CORE:-5} nice -n 19 perf stat -x, -e instructions:u,cycles:u,branch-misses:u \
      -o $p.perf $bin $mode $iters $rf $subs > $p.txt 2>&1
    rc=$?
    v() { grep ",$1" $p.perf | head -1 | cut -d, -f1; }
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$cell" "$arm" "$mode" "$iters" "$(v instructions)" "$(v cycles)" "$(v branch-misses)" "$next" "$rc" >> "$out"
  done
  for arm in lever base; do
    cmp -s <(grep -v sink $OUT/perf/twin_$cell.txt) <(grep -v sink $OUT/perf/${arm}_$cell.txt) ||
      printf 'ANSWER DIFF\t%s\t%s\n' "$cell" "$arm" >> "$out"
  done
done
echo B8_DONE >> "$out"
