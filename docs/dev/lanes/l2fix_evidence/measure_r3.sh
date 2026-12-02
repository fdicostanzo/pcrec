#!/usr/bin/env bash
# measure2.sh EVIDENCE MAIN BASE TIP LIST OUT: l2fix's measure.sh method (fa.c find-all, gcc -O2, perf stat
# -e instructions:u -r 5, taskset -c 7) over 3 configs {default, -fno-req-handoff, -fno-req-run}, each compiled
# with main, base (l2fix tip c0a86ab50) and tip (l2fix2) under the SAME flag; ratios tip/main and tip/base.
set -u
E=$1 MAIN=$2 BASE=$3 TIP=$4 LIST=$5 OUT=$6; R=$(dirname "$OUT")
printf 'id\tpattern\tconfig\tsubject\tmain_stamps\ttip_stamps\tmain_instr\tbase_instr\ttip_instr\ttip/main\ttip/base\tanswers\n' > $OUT
while IFS=$'\t' read -r id pat fl sample decoy fill; do
  [ -z "$id" ] && continue; case $id in \#*) continue;; esac
  d=$R/m/$id; mkdir -p $d; python3 -I $E/mksubj.py $d/subj "$sample" "$decoy" "$fill"
  for cfg in default -fno-req-handoff -fno-req-run; do
    f=; [ $cfg != default ] && f=$cfg
    for side in main base tip; do case $side in main) b=$MAIN;; base) b=$BASE;; tip) b=$TIP;; esac
      $b -p rx --features all $f -o $d/$side$cfg.c --pattern "$pat" || { echo "$id $cfg compile $side failed"; continue 3; }
      gcc -O2 -o $d/$side$cfg $d/$side$cfg.c $E/fa.c || { echo "$id gcc $side failed"; continue 3; }
    done
    st() { grep -E '^#define RX_(DFA_PREFILTER|VM_RESEED) ' $1 | awk '{print $3}' | tr '\n' ' '; }
    sm=$(st $d/main$cfg.c); stt=$(st $d/tip$cfg.c)
    for subj in absent rare common decoy; do
      ans=""; declare -A I
      for side in main base tip; do
        c=$(taskset -c 7 $d/$side$cfg $d/subj/$subj); ans="$ans|$c"
        I[$side]=$(perf stat -x, -e instructions:u -r 5 taskset -c 7 $d/$side$cfg $d/subj/$subj 2>&1 >/dev/null | awk -F, '/instructions/{print $1}')
      done
      a=${ans#|}; ag=AGREE; [ "$(echo "$a" | tr '|' '\n' | sort -u | wc -l)" = 1 ] || ag="DIFF($a)"
      printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%.4f\t%.4f\t%s\n' "$id" "$pat" "$cfg" "$subj" "$sm" "$stt" "${I[main]}" "${I[base]}" "${I[tip]}" \
        "$(echo "${I[tip]} / ${I[main]}" | bc -l)" "$(echo "${I[tip]} / ${I[base]}" | bc -l)" "$ag count=${a%%|*}" >> $OUT
    done
  done
done < $LIST
echo "== measure2 COMPLETE $(($(wc -l < $OUT) - 1)) cells"
