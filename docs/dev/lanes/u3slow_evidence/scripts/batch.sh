#!/bin/bash
# All slower cells, twin vs lever (and levnr for end-lb-c-z large), perf stat counters.
# Output: perf/batch.tsv. Answers (counts/first/match) diffed twin vs lever per cell.
set -u
S=/var/tmp/pcrec-pcrec/scratch/u3slow
B=/home/pcrec/projects/pcrec-bench/bench
L=$B/lookflip
LS=$(ls $L/subjects/*.bin); LT=$(ls $L/throughput/*.bin)
SS=$(ls $B/syntax/subjects/*.bin); ST=$(ls $B/syntax/throughput/*.bin)
UT=$(ls $B/utf8/throughput/*.bin)
# cell|form|mode|iters|flag|subjects-var|arms
ROWS=(
"reach-dense plain search 20000 - LS twin,lever"
"reach-dense plain findall 3 - LT twin,lever"
"grow-nlb-x300 plain search 20000 - LS twin,lever"
"grow-nlb-x300 plain findall 1 - LT twin,lever"
"grow-lb-a300 plain search 20000 - LS twin,lever"
"grow-lb-a300 plain findall 3 - LT twin,lever"
"grow-lb-alnum36 plain search 20000 - LS twin,lever"
"grow-lb-alnum36 plain findall 20 - LT twin,lever"
"grow-lb-ab64 plain search 20000 - LS twin,lever"
"grow-lb-ab64 plain findall 3 - LT twin,lever"
"end-lb-c-z plain findall 20 - LT twin,lever,levnr"
"end-lb-c-z plain search 20000 - LS twin,lever,levnr"
"layered-k4 plain findall 2 - LT twin,lever"
"lka-neg whole match 20000 - SS twin,lever"
"lka-neg plain findall 5 - ST twin,lever"
"lka-pos plain findall 5 - ST twin,lever"
"lka-pos whole match 20000 - SS twin,lever"
"lka-nonatomic whole match 20000 - SS twin,lever"
"lka-nonatomic plain findall 5 - ST twin,lever"
"lkb-neg plain findall 5 - ST twin,lever"
"lkb-neg whole match 20000 - SS twin,lever"
"asr-lb-neg plain findall 20 --utf8 UT twin,lever"
"asr-lb-varwidth plain findall 20 --utf8 UT twin,lever"
)
out=$S/perf/batch.tsv
: > $out
for r in "${ROWS[@]}"; do
  read -r cell form mode iters flag sv arms <<<"$r"
  [ "$flag" = - ] && flag=""
  subs=${!sv}
  for arm in ${arms//,/ }; do
    line=$(bash $S/run_cell.sh ${arm}_${cell}_$form $mode $iters $flag $subs)
    printf '%s\t%s\n' "$sv" "$line" >> $out
  done
  ref=$S/perf/twin_${cell}_$form.$mode.$iters.txt
  for arm in ${arms//,/ }; do
    f=$S/perf/${arm}_${cell}_$form.$mode.$iters.txt
    cmp -s <(grep -v sink $ref) <(grep -v sink $f) || echo "ANSWER DIFF $cell $form $mode $arm" >> $out
  done
done
echo BATCH_DONE >> $out
