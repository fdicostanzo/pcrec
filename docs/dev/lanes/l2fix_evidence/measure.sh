#!/usr/bin/env bash
# measure.sh LISTFILE OUT: per mover (tab: id, pattern, flags, sample_hex, decoy_hex, filler): compile with main
# and tip (-p rx + fa.c, gcc -O2), check both find-all counts agree, perf stat -e instructions:u -r 5 on cpu 7.
set -u
S=/var/tmp/pcrec-pcrec/scratch/l2fix; R=$S/rs; MAIN=$S/main/build/pcrec TIP=$1; LIST=$2; OUT=$3
: > $OUT
while IFS=$'\t' read -r id pat fl sample decoy fill; do
  [ -z "$id" ] && continue; [ "$fl" = - ] && fl=; case $id in \#*) continue;; esac
  d=$R/m/$id; mkdir -p $d; python3 -I $R/mksubj.py $d/subj "$sample" "$decoy" "$fill"
  for side in main tip; do b=$MAIN; [ $side = tip ] && b=$TIP
    $b -p rx --features all $fl -o $d/$side.c --pattern "$pat" || { echo "$id compile $side failed"; continue 2; }
    gcc -O2 -o $d/$side $d/$side.c $R/fa.c || { echo "$id gcc $side failed"; continue 2; }
  done
  st_m=$(grep -E '^#define RX_(DFA_PREFILTER|VM_RESEED) ' $d/main.c | awk '{print $3}' | tr '\n' ' ')
  st_t=$(grep -E '^#define RX_(DFA_PREFILTER|VM_RESEED) ' $d/tip.c | awk '{print $3}' | tr '\n' ' ')
  for subj in absent rare common decoy; do
    cm=$(taskset -c 7 $d/main $d/subj/$subj); ct=$(taskset -c 7 $d/tip $d/subj/$subj)
    im=$(perf stat -x, -e instructions:u -r 5 taskset -c 7 $d/main $d/subj/$subj 2>&1 >/dev/null | awk -F, '/instructions/{print $1}')
    it=$(perf stat -x, -e instructions:u -r 5 taskset -c 7 $d/tip $d/subj/$subj 2>&1 >/dev/null | awk -F, '/instructions/{print $1}')
    ag=AGREE; [ "$cm" = "$ct" ] || ag="DIFF($cm|$ct)"
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%.4f\t%s\n' "$id" "$pat" "$fl" "$subj" "$st_m" "$st_t" "$im" "$it" "$(echo "$it / $im" | bc -l)" "$ag count=$cm" >> $OUT
  done
done < $LIST
echo "== measure COMPLETE $(wc -l < $OUT) cells"
