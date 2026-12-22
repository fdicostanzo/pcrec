#!/usr/bin/env bash
# time.sh WALK MDIR OUTDIR [LAUNCHES] [CORE] -- wall time of the frozen point set (RULE.md): every point as two arms
# in one process, LAUNCHES separate launches, launch order reversed on every second one. One process, one core.
set -u; WALK=$1 M=$2 OUT=$3 L=${4:-5} CORE=${5:-6}; mkdir -p "$OUT"
list() {
  awk -F'\t' 'NR>1 && $2!="row" && $3!="FAILED"{print $1,$2,$4,$5,$6}' "$M/machines.tsv" | while read -r n f s c cells; do
    if [ "$cells" -le 65535 ]; then t=P16 a=P16A; elif [ "$s" -le 32000 ]; then t=I16 a=P32A; else t=P32 a=P32A; fi
    forms="$t:asis,$t:trained,$t:firstvisit,$a:asis,I32:asis,P32:asis,P32A:asis,P32A:trained"
    [ "$t" = P16 ] && forms="$forms,I16:asis"      # the form change at 65,535 cells on one machine; also every I16 baseline
    [ "$cells" -le 255 ] && forms="$forms,P8:asis"; [ "$s" -le 255 ] && forms="$forms,I8:asis"
    [ "$f" = words ] && forms="$forms,COMB:asis"
    case $f in json|pwW|logW|logS) forms="$forms,RD16:asis,RD32:asis";; esac
    case $n in json[5-8]|words1200|words3000|pwS3_30|nth12|nth13) forms="$forms,$t:shuffled,$t:structure";; esac
    for k in hot typical adversarial; do echo "$WALK time $M/$n.dfa $M/$f.$k.test.sub $M/$f.typical.train.sub $forms"; done; done
  for K in 64 128 256 512 1024 2048 4096 8192 16384 32768 65536 131072; do for F in P32A P32; do echo "$WALK syn time $K $K $F"; done; done
  for K in 128 4096; do for N in 512 2048 8192 32768 131072; do [ "$N" -gt "$K" ] && echo "$WALK syn time $K $N P32A"; done; done
  for K in 512 2048 8192 32768; do echo "$WALK syn time $K 131072 P32A"; done
  for k in 1 2 3 4 5 6 7 8; do r=""; for i in $(seq "$k"); do r="$r $M/row$i.dfa"; done
    for s in hot typical adversarial; do echo "$WALK lock time $k$r $M/json.$s.test.sub"; done; done; }
list > "$OUT/points.txt"; bad=0
for i in $(seq "$L"); do
  if [ $((i % 2)) = 0 ]; then tac "$OUT/points.txt"; else cat "$OUT/points.txt"; fi > "$OUT/order.$i"
  { while read -r cmd; do taskset -c "$CORE" timeout 120 $cmd < /dev/null || { echo "FAILED $cmd" >&2; bad=1; }; done < "$OUT/order.$i"; } > "$OUT/time.$i.tsv" 2>> "$OUT/err"
  echo "launch $i: $(grep -c ^TIME "$OUT/time.$i.tsv") rows $(date +%T)"
done
[ "$bad" = 0 ] && [ ! -s "$OUT/err" ] && echo "TIMING DONE launches=$L"
