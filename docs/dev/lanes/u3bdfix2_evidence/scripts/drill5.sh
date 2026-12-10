#!/bin/bash
# drill5.sh OUTDIR SET... : row5.sh over SET.tsv (this dir first, else u3bdplan_evidence/scripts/), 4-way parallel, CTL=1
P=$(dirname "$(readlink -f "$0")"); E=$(readlink -f "$P/../../u3bdplan_evidence/scripts"); out=$1; shift; mkdir -p $out
export CTL=1 N=${N:-3000}
for set in "$@"; do
  : > $out/$set.out
  while IFS=$'\t' read -r tag pat toks; do printf '%s\0%s\0%s\0' "$tag" "$pat" "$toks"; done < $( [ -f $P/$set.tsv ] && echo $P/$set.tsv || echo $E/$set.tsv ) |
    xargs -0 -n3 -P4 bash -c 'r=$('"$P"'/row5.sh "$1" "$2" "$3"); echo "$r" >> '"$out/$set"'.out' _
  echo "DONE $set $(wc -l < $out/$set.out)" >> $out/progress
done
echo DRILL-COMPLETE >> $out/progress
