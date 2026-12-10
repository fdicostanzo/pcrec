#!/bin/bash
# Build the patched lever variants (patch.py) and measure them beside lever and twin.
set -u
S=/var/tmp/pcrec-pcrec/scratch/u3slow
B=/home/pcrec/projects/pcrec-bench/bench
L=$B/lookflip
mkdir -p $S/xart
LS=$(ls $L/subjects/*.bin); LT=$(ls $L/throughput/*.bin)
ST=$(ls $B/syntax/throughput/*.bin); UT=$(ls $B/utf8/throughput/*.bin)
mk() { # cell variant opts...
  local c=$1 v=$2; shift 2
  python3 -I $S/patch.py $S/art/lever_${c}_plain.c $S/xart/${v}_${c}_plain.c "$@" >&2
  cp $S/art/lever_${c}_plain.h $S/xart/${v}_${c}_plain.h
  sed -i "s/#include \"lever_${c}_plain.h\"/#include \"${v}_${c}_plain.h\"/" $S/xart/${v}_${c}_plain.c
}
mk reach-dense sync --sync
for c in grow-nlb-x300 grow-lb-a300 grow-lb-alnum36 grow-lb-ab64; do mk $c sync --sync; done
for c in grow-nlb-x300 grow-lb-a300 grow-lb-alnum36; do mk $c both --sync --rehand; done
for c in grow-lb-alnum36 asr-lb-varwidth asr-lb-neg lkb-neg; do mk $c rehand --rehand; done
out=$S/perf/exp.tsv; : > $out
run() { # variant cell mode iters subjects...
  local v=$1 c=$2 m=$3 i=$4; shift 4
  ARTDIR=$S/xart bash $S/run_cell.sh ${v}_${c}_plain $m $i "$@" >> $out
  cmp -s <(grep -v sink $S/perf/twin_${c}_plain.$m.$i.txt) <(grep -v sink $S/perf/${v}_${c}_plain.$m.$i.txt) || echo "ANSWER DIFF $v $c $m" >> $out
}
run sync reach-dense search 20000 $LS; run sync reach-dense findall 3 $LT
for c in grow-nlb-x300 grow-lb-a300 grow-lb-alnum36 grow-lb-ab64; do
  it=3; [ $c = grow-nlb-x300 ] && it=1; [ $c = grow-lb-alnum36 ] && it=20
  run sync $c search 20000 $LS; run sync $c findall $it $LT
done
for c in grow-nlb-x300 grow-lb-a300 grow-lb-alnum36; do
  it=3; [ $c = grow-nlb-x300 ] && it=1; [ $c = grow-lb-alnum36 ] && it=20
  run both $c search 20000 $LS; run both $c findall $it $LT
done
run rehand grow-lb-alnum36 findall 20 $LT
run rehand asr-lb-varwidth findall 20 --utf8 $UT
run rehand asr-lb-neg findall 20 --utf8 $UT
run rehand lkb-neg findall 5 $ST
echo EXP_DONE >> $out
